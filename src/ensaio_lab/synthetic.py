"""Gerador de ensaios SINTÉTICOS para demonstração e testes.

Os dados gerados aqui não são medições reais. O modelo físico é simplificado:
o tempo de avanço cresce com a carga e diminui com a pressão de alimentação.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

T_INICIO_S = 0.2  # instante em que o cilindro começa a se mover
DEFEITOS = (
    "coluna_ausente",
    "nan",
    "tempo_fora_de_ordem",
    "pressao_negativa",
    "avanco_incompleto",
    "arquivo_ausente",
)


def duracao_movimento(pressao_alimentacao_bar: float, carga_kg: float) -> float:
    """Duração total do movimento (0 → curso) no modelo sintético, em segundos."""
    return 0.15 + 0.06 * carga_kg / (pressao_alimentacao_bar - 1.0)


def gerar_serie(
    pressao_alimentacao_bar: float,
    carga_kg: float,
    curso_mm: float,
    frequencia_hz: float,
    duracao_s: float,
    rng: np.random.Generator,
) -> pd.DataFrame:
    """Série temporal de um ensaio com ruído de sensor."""
    tempo = np.arange(0.0, duracao_s, 1.0 / frequencia_hz)
    duracao = duracao_movimento(pressao_alimentacao_bar, carga_kg) * rng.normal(1.0, 0.03)

    # Perfil suave de posição (smoothstep) entre T_INICIO_S e T_INICIO_S + duracao.
    x = np.clip((tempo - T_INICIO_S) / duracao, 0.0, 1.0)
    posicao = curso_mm * x * x * (3 - 2 * x) + rng.normal(0.0, 0.2, tempo.size)

    # Pressão sobe como um sistema de primeira ordem após a comutação da válvula.
    t_valvula, tau = 0.1, 0.05
    subida = 1 - np.exp(-np.clip(tempo - t_valvula, 0.0, None) / tau)
    pressao = pressao_alimentacao_bar * subida + rng.normal(0.0, 0.02, tempo.size)

    return pd.DataFrame(
        {
            "tempo_s": np.round(tempo, 6),
            "pressao_bar": np.round(np.clip(pressao, 0.0, None), 4),
            "posicao_mm": np.round(np.clip(posicao, 0.0, None), 4),
        }
    )


def estragar(serie: pd.DataFrame, defeito: str) -> pd.DataFrame:
    """Aplica um defeito conhecido, para exercitar a validação."""
    serie = serie.copy()
    meio = len(serie) // 2
    if defeito == "coluna_ausente":
        return serie.drop(columns="pressao_bar")
    if defeito == "nan":
        serie.loc[meio, "posicao_mm"] = np.nan
    elif defeito == "tempo_fora_de_ordem":
        serie.loc[meio, "tempo_s"] = serie.loc[meio - 5, "tempo_s"]
    elif defeito == "pressao_negativa":
        serie.loc[meio, "pressao_bar"] = -0.5
    elif defeito == "avanco_incompleto":
        serie["posicao_mm"] = serie["posicao_mm"] * 0.6
    return serie


def gerar_conjunto(
    pasta_raw: Path,
    n_ensaios: int,
    curso_mm: float,
    frequencia_hz: float,
    duracao_s: float,
    n_corrompidos: int,
    semente: int,
    forcar: bool = False,
) -> pd.DataFrame:
    """Escreve ensaios.csv e series/*.csv em `pasta_raw`. Retorna os metadados.

    Recusa sobrescrever dados existentes (podem ser reais) sem `forcar=True`.
    """
    pasta_raw = Path(pasta_raw)
    pasta_series = pasta_raw / "series"
    arquivo_meta = pasta_raw / "ensaios.csv"
    if arquivo_meta.exists() and not forcar:
        raise FileExistsError(
            f"{arquivo_meta} já existe. Use --forcar para sobrescrever (apaga dados atuais)."
        )
    pasta_series.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(semente)
    linhas = []
    for i in range(n_ensaios):
        ensaio_id = f"E{i + 1:03d}"
        arquivo = f"{ensaio_id}.csv"
        pressao = round(float(rng.uniform(3.0, 8.0)), 2)
        carga = round(float(rng.uniform(0.0, 20.0)), 2)
        serie = gerar_serie(pressao, carga, curso_mm, frequencia_hz, duracao_s, rng)

        if i < n_corrompidos:
            defeito = DEFEITOS[i % len(DEFEITOS)]
            if defeito == "arquivo_ausente":
                linhas.append((ensaio_id, arquivo, pressao, carga))
                continue
            serie = estragar(serie, defeito)

        serie.to_csv(pasta_series / arquivo, index=False)
        linhas.append((ensaio_id, arquivo, pressao, carga))

    metadados = pd.DataFrame(
        linhas, columns=["ensaio_id", "arquivo", "pressao_alimentacao_bar", "carga_kg"]
    )
    metadados.to_csv(arquivo_meta, index=False)
    return metadados
