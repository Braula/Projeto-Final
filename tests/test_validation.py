import numpy as np
import pytest

from ensaio_lab.validation import EnsaioInvalido, validar_parametros, validar_serie

PARAMS = {"curso_mm": 100.0, "limiar_inicial": 0.05, "limiar_final": 0.95, "min_amostras": 50}


def test_serie_valida_passa(serie_linear):
    validar_serie(serie_linear, **PARAMS)


def test_coluna_ausente(serie_linear):
    with pytest.raises(EnsaioInvalido, match="coluna ausente: pressao_bar"):
        validar_serie(serie_linear.drop(columns="pressao_bar"), **PARAMS)


def test_valor_nan(serie_linear):
    serie_linear.loc[10, "posicao_mm"] = np.nan
    with pytest.raises(EnsaioInvalido, match="NaN"):
        validar_serie(serie_linear, **PARAMS)


def test_poucas_amostras(serie_linear):
    with pytest.raises(EnsaioInvalido, match="poucas amostras"):
        validar_serie(serie_linear.head(10), **PARAMS)


def test_tempo_fora_de_ordem(serie_linear):
    serie_linear.loc[500, "tempo_s"] = 0.1
    with pytest.raises(EnsaioInvalido, match="tempo não estritamente crescente"):
        validar_serie(serie_linear, **PARAMS)


def test_pressao_negativa(serie_linear):
    serie_linear.loc[5, "pressao_bar"] = -0.1
    with pytest.raises(EnsaioInvalido, match="pressão negativa"):
        validar_serie(serie_linear, **PARAMS)


def test_nao_comecou_recuado(serie_linear):
    serie_linear["posicao_mm"] = serie_linear["posicao_mm"] + 50.0
    with pytest.raises(EnsaioInvalido, match="não começou recuado"):
        validar_serie(serie_linear, **PARAMS)


def test_avanco_incompleto(serie_linear):
    serie_linear["posicao_mm"] = serie_linear["posicao_mm"] * 0.5
    with pytest.raises(EnsaioInvalido, match="avanço incompleto"):
        validar_serie(serie_linear, **PARAMS)


@pytest.mark.parametrize(
    ("pressao", "carga", "motivo"),
    [
        (0.0, 5.0, "pressão de alimentação"),
        (6.0, -1.0, "carga negativa"),
        (float("nan"), 5.0, "ausentes"),
    ],
)
def test_parametros_invalidos(pressao, carga, motivo):
    with pytest.raises(EnsaioInvalido, match=motivo):
        validar_parametros(pressao, carga)
