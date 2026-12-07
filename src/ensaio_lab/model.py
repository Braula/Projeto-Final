"""Modelo que prevê o tempo de avanço (spec, seção 4.3).

IA como componente da solução: regressão supervisionada com scikit-learn.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ATRIBUTOS = ["pressao_alimentacao_bar", "carga_kg"]
ALVO = "tempo_avanco_s"


@dataclass
class ResultadoModelo:
    """Resultado do treino. `resumo` vai para modelo_metricas.json."""

    resumo: dict[str, Any]
    y_teste: np.ndarray = field(repr=False)
    y_previsto: np.ndarray = field(repr=False)


def dividir_dados(
    dados: pd.DataFrame,
    fracao_treino: float,
    fracao_validacao: float,
    semente: int,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Embaralha com semente fixa e separa treino / validação / teste."""
    n = len(dados)
    n_treino = int(round(n * fracao_treino))
    n_validacao = int(round(n * fracao_validacao))
    if n_treino < 1 or n_validacao < 1 or n - n_treino - n_validacao < 1:
        raise ValueError(f"{n} ensaios não bastam para as três partições")

    ordem = np.random.default_rng(semente).permutation(n)
    treino = dados.iloc[ordem[:n_treino]]
    validacao = dados.iloc[ordem[n_treino : n_treino + n_validacao]]
    teste = dados.iloc[ordem[n_treino + n_validacao :]]
    return treino, validacao, teste


def criar_candidatos(config_modelo: dict[str, Any]) -> dict[str, Any]:
    """Modelos comparados. A linha de base sempre prevê a média do treino."""
    rf = config_modelo["random_forest"]
    return {
        "linha_de_base_media": DummyRegressor(strategy="mean"),
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=config_modelo["ridge"]["alpha"])),
        "random_forest": RandomForestRegressor(
            n_estimators=rf["n_estimators"],
            max_depth=rf["max_depth"],
            min_samples_leaf=rf["min_samples_leaf"],
            random_state=config_modelo["semente"],
        ),
    }


def _avaliar(modelo: Any, dados: pd.DataFrame) -> tuple[dict[str, float], np.ndarray]:
    previsto = modelo.predict(dados[ATRIBUTOS])
    real = dados[ALVO].to_numpy()
    metricas = {
        "mae_s": round(float(mean_absolute_error(real, previsto)), 6),
        "r2": round(float(r2_score(real, previsto)), 6),
    }
    return metricas, previsto


def treinar_e_avaliar(
    metricas_ensaios: pd.DataFrame, config_modelo: dict[str, Any]
) -> ResultadoModelo:
    """Treina os candidatos, escolhe pelo MAE de validação e avalia o escolhido no teste."""
    treino, validacao, teste = dividir_dados(
        metricas_ensaios,
        config_modelo["fracao_treino"],
        config_modelo["fracao_validacao"],
        config_modelo["semente"],
    )

    candidatos = criar_candidatos(config_modelo)
    resultados_validacao = {}
    for nome, modelo in candidatos.items():
        modelo.fit(treino[ATRIBUTOS], treino[ALVO])
        resultados_validacao[nome], _ = _avaliar(modelo, validacao)

    escolhido = min(resultados_validacao, key=lambda nome: resultados_validacao[nome]["mae_s"])
    # O conjunto de teste é usado uma única vez: só no modelo escolhido e na linha de base.
    metricas_teste, previsto = _avaliar(candidatos[escolhido], teste)
    metricas_base, _ = _avaliar(candidatos["linha_de_base_media"], teste)

    hiperparametros = {
        "ridge": dict(config_modelo["ridge"]),
        "random_forest": dict(config_modelo["random_forest"]),
    }
    resumo = {
        "alvo": ALVO,
        "atributos": ATRIBUTOS,
        "semente": config_modelo["semente"],
        "particoes": {"treino": len(treino), "validacao": len(validacao), "teste": len(teste)},
        "hiperparametros": hiperparametros,
        "validacao": resultados_validacao,
        "modelo_escolhido": escolhido,
        "teste": metricas_teste,
        "teste_linha_de_base": metricas_base,
    }
    return ResultadoModelo(resumo=resumo, y_teste=teste[ALVO].to_numpy(), y_previsto=previsto)
