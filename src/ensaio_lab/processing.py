"""Cálculo das métricas de um ensaio (spec, seção 4.2). Funções puras.

Regra do AGENTS.md: não alterar estas fórmulas sem pedido explícito.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def instante_cruzamento(tempo: np.ndarray, sinal: np.ndarray, nivel: float) -> float:
    """Primeiro instante em que `sinal` atinge `nivel`, com interpolação linear.

    Levanta ValueError se o sinal nunca atingir o nível.
    """
    acima = np.flatnonzero(sinal >= nivel)
    if acima.size == 0:
        raise ValueError(f"o sinal nunca atinge o nível {nivel}")
    i = int(acima[0])
    if i == 0:
        return float(tempo[0])
    t0, t1 = tempo[i - 1], tempo[i]
    s0, s1 = sinal[i - 1], sinal[i]
    return float(t0 + (nivel - s0) * (t1 - t0) / (s1 - s0))


def tempo_avanco(
    tempo: np.ndarray,
    posicao: np.ndarray,
    curso_mm: float,
    limiar_inicial: float,
    limiar_final: float,
) -> float:
    """Tempo entre a posição cruzar limiar_inicial·curso e limiar_final·curso."""
    t_ini = instante_cruzamento(tempo, posicao, limiar_inicial * curso_mm)
    t_fim = instante_cruzamento(tempo, posicao, limiar_final * curso_mm)
    duracao = t_fim - t_ini
    if duracao <= 0:
        raise ValueError("tempo de avanço não positivo")
    return duracao


def calcular_metricas(
    serie: pd.DataFrame,
    curso_mm: float,
    limiar_inicial: float,
    limiar_final: float,
) -> dict[str, float]:
    """Métricas de um ensaio já validado."""
    tempo = serie["tempo_s"].to_numpy(dtype=float)
    posicao = serie["posicao_mm"].to_numpy(dtype=float)
    pressao = serie["pressao_bar"].to_numpy(dtype=float)

    t_av = tempo_avanco(tempo, posicao, curso_mm, limiar_inicial, limiar_final)
    deslocamento = (limiar_final - limiar_inicial) * curso_mm
    return {
        "tempo_avanco_s": t_av,
        "velocidade_media_mm_s": deslocamento / t_av,
        "pressao_max_bar": float(pressao.max()),
        "sobressinal_mm": max(0.0, float(posicao.max()) - curso_mm),
    }
