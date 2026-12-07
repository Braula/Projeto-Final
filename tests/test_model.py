import numpy as np
import pandas as pd
import pytest

from ensaio_lab.model import dividir_dados, treinar_e_avaliar


def _metricas_sinteticas(n: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    pressao = rng.uniform(3, 8, n)
    carga = rng.uniform(0, 20, n)
    tempo = 0.1 + 0.05 * carga / (pressao - 1) + rng.normal(0, 0.005, n)
    return pd.DataFrame(
        {
            "ensaio_id": [f"E{i}" for i in range(n)],
            "pressao_alimentacao_bar": pressao,
            "carga_kg": carga,
            "tempo_avanco_s": tempo,
        }
    )


def test_divisao_sem_sobreposicao_e_completa():
    dados = _metricas_sinteticas(40)
    treino, val, teste = dividir_dados(dados, 0.7, 0.15, semente=1)
    ids = [set(p["ensaio_id"]) for p in (treino, val, teste)]
    assert len(treino) == 28 and len(val) == 6 and len(teste) == 6
    assert ids[0].isdisjoint(ids[1]) and ids[0].isdisjoint(ids[2]) and ids[1].isdisjoint(ids[2])
    assert set.union(*ids) == set(dados["ensaio_id"])


def test_divisao_com_poucos_dados_e_erro():
    with pytest.raises(ValueError, match="não bastam"):
        dividir_dados(_metricas_sinteticas(3), 0.7, 0.15, semente=1)


def test_modelo_supera_linha_de_base(config_teste):
    """Critério de aceite 7."""
    resultado = treinar_e_avaliar(_metricas_sinteticas(), config_teste["modelo"])
    resumo = resultado.resumo
    assert resumo["modelo_escolhido"] != "linha_de_base_media"
    assert resumo["teste"]["mae_s"] < resumo["teste_linha_de_base"]["mae_s"]
    assert len(resultado.y_teste) == len(resultado.y_previsto) == resumo["particoes"]["teste"]


def test_treino_reprodutivel(config_teste):
    """Critério de aceite 6: mesma semente, mesmo resultado."""
    dados = _metricas_sinteticas()
    a = treinar_e_avaliar(dados, config_teste["modelo"]).resumo
    b = treinar_e_avaliar(dados, config_teste["modelo"]).resumo
    assert a == b
