"""Fixtures com dados sintéticos mínimos. Nenhum teste usa data/raw/."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def serie_linear() -> pd.DataFrame:
    """Avanço linear de 0 a 100 mm entre t=0,1 s e t=0,6 s (velocidade 200 mm/s).

    5 % do curso (5 mm) é atingido em t = 0,125 s e 95 % (95 mm) em t = 0,575 s,
    logo o tempo de avanço analítico é 0,45 s.
    """
    tempo = np.arange(0.0, 1.0, 0.001)
    posicao = np.clip((tempo - 0.1) * 200.0, 0.0, 100.0)
    pressao = np.full_like(tempo, 6.0)
    return pd.DataFrame({"tempo_s": tempo, "pressao_bar": pressao, "posicao_mm": posicao})


@pytest.fixture
def config_teste(tmp_path: Path) -> dict:
    """Config igual ao padrão, mas com todos os caminhos dentro de tmp_path."""
    return {
        "caminhos": {
            "metadados": tmp_path / "raw" / "ensaios.csv",
            "series": tmp_path / "raw" / "series",
            "resultados": tmp_path / "results",
        },
        "processamento": {
            "curso_mm": 100.0,
            "limiar_inicial": 0.05,
            "limiar_final": 0.95,
            "min_amostras": 50,
        },
        "modelo": {
            "semente": 42,
            "fracao_treino": 0.70,
            "fracao_validacao": 0.15,
            "fracao_teste": 0.15,
            "min_ensaios_modelo": 20,
            "ridge": {"alpha": 1.0},
            "random_forest": {"n_estimators": 30, "max_depth": 5, "min_samples_leaf": 2},
        },
    }
