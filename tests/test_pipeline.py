"""Testes ponta a ponta com um conjunto sintético pequeno em tmp_path."""

import json

import pandas as pd
import pytest
import yaml

from ensaio_lab.__main__ import main
from ensaio_lab.config import ConfigError, carregar_config
from ensaio_lab.pipeline import PipelineError, executar
from ensaio_lab.synthetic import DEFEITOS, gerar_conjunto

N_DEFEITOS = len(DEFEITOS)


def _gerar(config, n_ensaios=40, n_corrompidos=N_DEFEITOS):
    return gerar_conjunto(
        pasta_raw=config["caminhos"]["metadados"].parent,
        n_ensaios=n_ensaios,
        curso_mm=100.0,
        frequencia_hz=200,
        duracao_s=1.5,
        n_corrompidos=n_corrompidos,
        semente=3,
    )


def test_pipeline_gera_todas_as_saidas(config_teste):
    """Critério de aceite 3."""
    _gerar(config_teste)
    resumo = executar(config_teste)

    pasta = config_teste["caminhos"]["resultados"]
    for nome in ("metricas_ensaios.csv", "erros.csv", "modelo_metricas.json", "relatorio.md"):
        assert (pasta / nome).is_file(), nome
    for figura in ("ensaio_exemplo.png", "tempo_vs_pressao.png", "previsto_vs_real.png"):
        assert (pasta / "figuras" / figura).is_file(), figura
    assert resumo.modelo_treinado
    assert resumo.n_validos == 40 - len(DEFEITOS)


def test_ensaios_corrompidos_tem_motivo_correto(config_teste):
    """Critério de aceite 5: cada defeito sintético vira o motivo esperado."""
    _gerar(config_teste)
    executar(config_teste)
    erros = pd.read_csv(config_teste["caminhos"]["resultados"] / "erros.csv")
    motivos = dict(zip(erros["ensaio_id"], erros["motivo"], strict=True))

    esperado = {
        "E001": "coluna ausente",
        "E002": "NaN",
        "E003": "tempo não estritamente crescente",
        "E004": "pressão negativa",
        "E005": "avanço incompleto",
        "E006": "arquivo de série não encontrado",
    }
    for ensaio_id, trecho in esperado.items():
        assert trecho in motivos[ensaio_id]


def test_pipeline_reprodutivel(config_teste):
    """Critério de aceite 6: duas execuções → JSON idêntico."""
    _gerar(config_teste)
    arquivo = config_teste["caminhos"]["resultados"] / "modelo_metricas.json"
    executar(config_teste)
    primeiro = arquivo.read_text(encoding="utf-8")
    executar(config_teste)
    assert arquivo.read_text(encoding="utf-8") == primeiro
    assert json.loads(primeiro)["semente"] == 42


def test_poucos_ensaios_pula_o_treino(config_teste):
    _gerar(config_teste, n_ensaios=8, n_corrompidos=0)
    resumo = executar(config_teste)
    assert not resumo.modelo_treinado
    relatorio = (config_teste["caminhos"]["resultados"] / "relatorio.md").read_text("utf-8")
    assert "Treino não realizado" in relatorio


def test_sem_metadados_e_erro_fatal(config_teste):
    with pytest.raises(PipelineError, match="não encontrado"):
        executar(config_teste)


def test_nenhum_ensaio_valido_e_erro_fatal(config_teste):
    _gerar(config_teste, n_ensaios=len(DEFEITOS), n_corrompidos=len(DEFEITOS))
    with pytest.raises(PipelineError, match="Nenhum ensaio válido"):
        executar(config_teste)


def test_gerador_nao_sobrescreve_dados(config_teste):
    _gerar(config_teste, n_ensaios=5, n_corrompidos=0)
    with pytest.raises(FileExistsError):
        _gerar(config_teste, n_ensaios=5, n_corrompidos=0)


def test_config_inexistente(tmp_path):
    with pytest.raises(ConfigError, match="não encontrado"):
        carregar_config(tmp_path / "nao_existe.yaml")


def test_config_incompleto(tmp_path):
    arquivo = tmp_path / "config.yaml"
    arquivo.write_text(yaml.safe_dump({"caminhos": {"metadados": "x"}}), encoding="utf-8")
    with pytest.raises(ConfigError, match="caminhos.series"):
        carregar_config(arquivo)


def test_cli_retorna_erro_sem_config(tmp_path, capsys):
    codigo = main(["--config", str(tmp_path / "nao_existe.yaml"), "executar"])
    assert codigo == 1
    assert "ERRO" in capsys.readouterr().err
