"""Regras de validação de um ensaio (spec, seção 4.1). Funções puras."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ensaio_lab.io import COLUNAS_SERIE


class EnsaioInvalido(Exception):
    """O ensaio não passa na validação; a mensagem é o motivo registrado em erros.csv."""


def validar_parametros(pressao_alimentacao_bar: float, carga_kg: float) -> None:
    """Confere os parâmetros do ensaio vindos de ensaios.csv."""
    if pd.isna(pressao_alimentacao_bar) or pd.isna(carga_kg):
        raise EnsaioInvalido("parâmetros do ensaio ausentes")
    if pressao_alimentacao_bar <= 0:
        raise EnsaioInvalido("pressão de alimentação deve ser positiva")
    if carga_kg < 0:
        raise EnsaioInvalido("carga negativa")


def validar_serie(
    serie: pd.DataFrame,
    curso_mm: float,
    limiar_inicial: float,
    limiar_final: float,
    min_amostras: int,
) -> None:
    """Levanta EnsaioInvalido com o primeiro problema encontrado; não retorna nada se ok."""
    faltando = [c for c in COLUNAS_SERIE if c not in serie.columns]
    if faltando:
        raise EnsaioInvalido(f"coluna ausente: {', '.join(faltando)}")

    dados = serie[list(COLUNAS_SERIE)]
    if dados.isna().any().any():
        raise EnsaioInvalido("valores ausentes (NaN)")
    if len(dados) < min_amostras:
        raise EnsaioInvalido(f"poucas amostras ({len(dados)} < {min_amostras})")

    tempo = dados["tempo_s"].to_numpy(dtype=float)
    if np.any(np.diff(tempo) <= 0):
        raise EnsaioInvalido("tempo não estritamente crescente")
    if (dados["pressao_bar"] < 0).any():
        raise EnsaioInvalido("pressão negativa")

    posicao = dados["posicao_mm"].to_numpy(dtype=float)
    if posicao[0] >= limiar_inicial * curso_mm:
        raise EnsaioInvalido("cilindro não começou recuado")
    if posicao.max() < limiar_final * curso_mm:
        raise EnsaioInvalido("avanço incompleto")
