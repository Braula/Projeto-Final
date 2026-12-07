"""Orquestra as etapas: ler → validar → calcular → treinar → relatar."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import pandas as pd

from ensaio_lab import report
from ensaio_lab.io import ler_metadados, ler_serie
from ensaio_lab.model import ResultadoModelo, treinar_e_avaliar
from ensaio_lab.processing import calcular_metricas
from ensaio_lab.validation import EnsaioInvalido, validar_parametros, validar_serie

log = logging.getLogger(__name__)


class PipelineError(Exception):
    """Erro fatal: o pipeline não consegue produzir resultado nenhum."""


@dataclass
class ResumoExecucao:
    n_validos: int
    n_invalidos: int
    modelo_treinado: bool


def processar_ensaios(
    metadados: pd.DataFrame, config: dict[str, Any]
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, pd.DataFrame]]:
    """Valida e calcula as métricas de cada ensaio.

    Retorna (métricas dos válidos, erros, séries válidas por ensaio_id).
    """
    proc = config["processamento"]
    pasta_series = config["caminhos"]["series"]
    linhas, erros, series = [], [], {}

    for ensaio in metadados.itertuples(index=False):
        try:
            validar_parametros(ensaio.pressao_alimentacao_bar, ensaio.carga_kg)
            serie = ler_serie(pasta_series / ensaio.arquivo)
            validar_serie(
                serie,
                proc["curso_mm"],
                proc["limiar_inicial"],
                proc["limiar_final"],
                proc["min_amostras"],
            )
            metricas = calcular_metricas(
                serie, proc["curso_mm"], proc["limiar_inicial"], proc["limiar_final"]
            )
        except (EnsaioInvalido, FileNotFoundError, ValueError) as erro:
            log.warning("Ensaio %s inválido: %s", ensaio.ensaio_id, erro)
            erros.append({"ensaio_id": ensaio.ensaio_id, "motivo": str(erro)})
            continue

        linhas.append(
            {
                "ensaio_id": ensaio.ensaio_id,
                "pressao_alimentacao_bar": ensaio.pressao_alimentacao_bar,
                "carga_kg": ensaio.carga_kg,
                **metricas,
            }
        )
        series[ensaio.ensaio_id] = serie

    colunas_erro = ["ensaio_id", "motivo"]
    return pd.DataFrame(linhas), pd.DataFrame(erros, columns=colunas_erro), series


def executar(config: dict[str, Any]) -> ResumoExecucao:
    caminhos = config["caminhos"]
    try:
        metadados = ler_metadados(caminhos["metadados"])
    except (FileNotFoundError, ValueError) as erro:
        raise PipelineError(str(erro)) from erro

    metricas, erros, series = processar_ensaios(metadados, config)
    if metricas.empty:
        raise PipelineError("Nenhum ensaio válido; nada a analisar. Veja os avisos acima.")

    pasta = caminhos["resultados"]
    pasta_figuras = pasta / "figuras"
    pasta_figuras.mkdir(parents=True, exist_ok=True)
    report.salvar_tabelas(pasta, metricas, erros)

    resultado: ResultadoModelo | None = None
    motivo_sem_modelo = None
    minimo = config["modelo"]["min_ensaios_modelo"]
    if len(metricas) < minimo:
        motivo_sem_modelo = f"apenas {len(metricas)} ensaios válidos (mínimo {minimo})."
        log.warning("Treino pulado: %s", motivo_sem_modelo)
        # Não deixar um JSON de uma execução anterior parecer resultado desta.
        (pasta / "modelo_metricas.json").unlink(missing_ok=True)
    else:
        resultado = treinar_e_avaliar(metricas, config["modelo"])
        report.salvar_resumo_modelo(pasta, resultado.resumo)
        report.figura_previsto_vs_real(pasta_figuras / "previsto_vs_real.png", resultado)

    primeiro_id = metricas["ensaio_id"].iloc[0]
    report.figura_serie(pasta_figuras / "ensaio_exemplo.png", primeiro_id, series[primeiro_id])
    report.figura_tempo_vs_pressao(pasta_figuras / "tempo_vs_pressao.png", metricas)
    report.escrever_relatorio(pasta, metricas, erros, resultado, motivo_sem_modelo)

    return ResumoExecucao(
        n_validos=len(metricas), n_invalidos=len(erros), modelo_treinado=resultado is not None
    )
