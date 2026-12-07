"""Leitura e verificação do arquivo de configuração."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    """Configuração ausente ou incompleta."""


CAMPOS_OBRIGATORIOS: dict[str, tuple[str, ...]] = {
    "caminhos": ("metadados", "series", "resultados"),
    "processamento": ("curso_mm", "limiar_inicial", "limiar_final", "min_amostras"),
    "modelo": (
        "semente",
        "fracao_treino",
        "fracao_validacao",
        "fracao_teste",
        "min_ensaios_modelo",
        "ridge",
        "random_forest",
    ),
}


def carregar_config(caminho: str | Path) -> dict[str, Any]:
    """Lê o YAML, confere os campos obrigatórios e converte caminhos em Path."""
    caminho = Path(caminho)
    if not caminho.is_file():
        raise ConfigError(f"Arquivo de configuração não encontrado: {caminho}")

    with caminho.open(encoding="utf-8") as arquivo:
        config = yaml.safe_load(arquivo) or {}

    validar_config(config)
    config["caminhos"] = {chave: Path(valor) for chave, valor in config["caminhos"].items()}
    return config


def validar_config(config: dict[str, Any]) -> None:
    """Levanta ConfigError com a lista de tudo que estiver faltando ou incoerente."""
    faltando = []
    for secao, campos in CAMPOS_OBRIGATORIOS.items():
        if secao not in config or not isinstance(config[secao], dict):
            faltando.append(secao)
            continue
        faltando += [f"{secao}.{campo}" for campo in campos if campo not in config[secao]]
    if faltando:
        raise ConfigError("Campos obrigatórios ausentes no config: " + ", ".join(faltando))

    proc = config["processamento"]
    if proc["curso_mm"] <= 0:
        raise ConfigError("processamento.curso_mm deve ser positivo")
    if not 0 < proc["limiar_inicial"] < proc["limiar_final"] < 1:
        raise ConfigError("É preciso 0 < limiar_inicial < limiar_final < 1")

    mod = config["modelo"]
    soma = mod["fracao_treino"] + mod["fracao_validacao"] + mod["fracao_teste"]
    if abs(soma - 1.0) > 1e-9:
        raise ConfigError(f"As frações de treino/validação/teste somam {soma}, deveriam somar 1")
