import numpy as np
import pytest

from ensaio_lab.processing import calcular_metricas, instante_cruzamento, tempo_avanco


def test_instante_cruzamento_interpola_entre_amostras():
    tempo = np.array([0.0, 1.0, 2.0])
    sinal = np.array([0.0, 10.0, 20.0])
    assert instante_cruzamento(tempo, sinal, 15.0) == pytest.approx(1.5)


def test_instante_cruzamento_na_primeira_amostra():
    assert instante_cruzamento(np.array([0.0, 1.0]), np.array([5.0, 6.0]), 1.0) == 0.0


def test_instante_cruzamento_sinal_nunca_atinge():
    with pytest.raises(ValueError, match="nunca atinge"):
        instante_cruzamento(np.array([0.0, 1.0]), np.array([0.0, 1.0]), 50.0)


def test_tempo_avanco_igual_ao_analitico(serie_linear):
    """Critério de aceite 4: erro menor que 1 ms em relação ao valor analítico."""
    t_av = tempo_avanco(
        serie_linear["tempo_s"].to_numpy(),
        serie_linear["posicao_mm"].to_numpy(),
        curso_mm=100.0,
        limiar_inicial=0.05,
        limiar_final=0.95,
    )
    assert t_av == pytest.approx(0.45, abs=1e-3)


def test_tempo_avanco_nao_positivo_e_erro():
    """Evita divisão por zero no cálculo da velocidade."""
    tempo = np.array([0.0, 1.0])
    posicao = np.array([100.0, 100.0])
    with pytest.raises(ValueError, match="não positivo"):
        tempo_avanco(tempo, posicao, 100.0, 0.05, 0.95)


def test_calcular_metricas(serie_linear):
    m = calcular_metricas(serie_linear, curso_mm=100.0, limiar_inicial=0.05, limiar_final=0.95)
    assert m["tempo_avanco_s"] == pytest.approx(0.45, abs=1e-3)
    assert m["velocidade_media_mm_s"] == pytest.approx(200.0, rel=1e-2)
    assert m["pressao_max_bar"] == pytest.approx(6.0)
    assert m["sobressinal_mm"] == 0.0


def test_sobressinal_positivo(serie_linear):
    serie = serie_linear.copy()
    serie.loc[serie.index[-1], "posicao_mm"] = 102.5
    m = calcular_metricas(serie, 100.0, 0.05, 0.95)
    assert m["sobressinal_mm"] == pytest.approx(2.5)
