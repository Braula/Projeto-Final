"""Leitura dos arquivos de entrada (único módulo que lê dados brutos)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

COLUNAS_SERIE = ("tempo_s", "pressao_bar", "posicao_mm")
COLUNAS_METADADOS = ("ensaio_id", "arquivo", "pressao_alimentacao_bar", "carga_kg")


def ler_metadados(caminho: Path) -> pd.DataFrame:
    """Lê ensaios.csv. Falta do arquivo ou de colunas é erro fatal."""
    if not Path(caminho).is_file():
        raise FileNotFoundError(f"Arquivo de metadados não encontrado: {caminho}")
    metadados = pd.read_csv(caminho)
    faltando = [c for c in COLUNAS_METADADOS if c not in metadados.columns]
    if faltando:
        raise ValueError(f"Colunas ausentes em {caminho}: {', '.join(faltando)}")
    return metadados


def ler_serie(caminho: Path) -> pd.DataFrame:
    """Lê a série temporal de um ensaio. A validação fica em validation.py."""
    if not Path(caminho).is_file():
        raise FileNotFoundError(f"arquivo de série não encontrado: {Path(caminho).name}")
    return pd.read_csv(caminho)
