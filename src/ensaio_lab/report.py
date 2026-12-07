"""Escrita das saídas: CSVs, JSON, figuras e relatório Markdown (spec, seção 5)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # gera PNG sem precisar de janela/tela
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from ensaio_lab.model import ResultadoModelo  # noqa: E402


def salvar_tabelas(pasta: Path, metricas: pd.DataFrame, erros: pd.DataFrame) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    metricas.to_csv(pasta / "metricas_ensaios.csv", index=False, float_format="%.6f")
    erros.to_csv(pasta / "erros.csv", index=False)


def salvar_resumo_modelo(pasta: Path, resumo: dict[str, Any]) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / "modelo_metricas.json").open("w", encoding="utf-8") as arquivo:
        json.dump(resumo, arquivo, indent=2, ensure_ascii=False, sort_keys=True)


def figura_serie(caminho: Path, ensaio_id: str, serie: pd.DataFrame) -> None:
    fig, eixo_pos = plt.subplots(figsize=(8, 4))
    eixo_pos.plot(serie["tempo_s"], serie["posicao_mm"], color="tab:blue", label="posição")
    eixo_pos.set_xlabel("tempo (s)")
    eixo_pos.set_ylabel("posição (mm)", color="tab:blue")
    eixo_pres = eixo_pos.twinx()
    eixo_pres.plot(serie["tempo_s"], serie["pressao_bar"], color="tab:red", label="pressão")
    eixo_pres.set_ylabel("pressão (bar)", color="tab:red")
    eixo_pos.set_title(f"Ensaio {ensaio_id}")
    fig.tight_layout()
    fig.savefig(caminho, dpi=120)
    plt.close(fig)


def figura_tempo_vs_pressao(caminho: Path, metricas: pd.DataFrame) -> None:
    fig, eixo = plt.subplots(figsize=(6, 4))
    pontos = eixo.scatter(
        metricas["pressao_alimentacao_bar"],
        metricas["tempo_avanco_s"],
        c=metricas["carga_kg"],
        cmap="viridis",
    )
    fig.colorbar(pontos, label="carga (kg)")
    eixo.set_xlabel("pressão de alimentação (bar)")
    eixo.set_ylabel("tempo de avanço (s)")
    eixo.set_title("Tempo de avanço × pressão")
    fig.tight_layout()
    fig.savefig(caminho, dpi=120)
    plt.close(fig)


def figura_previsto_vs_real(caminho: Path, resultado: ResultadoModelo) -> None:
    fig, eixo = plt.subplots(figsize=(5, 5))
    eixo.scatter(resultado.y_teste, resultado.y_previsto)
    limites = [
        min(resultado.y_teste.min(), resultado.y_previsto.min()),
        max(resultado.y_teste.max(), resultado.y_previsto.max()),
    ]
    eixo.plot(limites, limites, linestyle="--", color="gray", label="ideal")
    eixo.set_xlabel("tempo de avanço real (s)")
    eixo.set_ylabel("tempo de avanço previsto (s)")
    eixo.set_title(f"Teste — {resultado.resumo['modelo_escolhido']}")
    eixo.legend()
    fig.tight_layout()
    fig.savefig(caminho, dpi=120)
    plt.close(fig)


def escrever_relatorio(
    pasta: Path,
    metricas: pd.DataFrame,
    erros: pd.DataFrame,
    resultado: ResultadoModelo | None,
    motivo_sem_modelo: str | None,
) -> None:
    total = len(metricas) + len(erros)
    linhas = [
        "# Relatório de ensaios de bancada",
        "",
        "> Gerado automaticamente por `python -m ensaio_lab executar`.",
        "> Os números abaixo vêm de `metricas_ensaios.csv` e `modelo_metricas.json`.",
        "",
        "## Resumo",
        "",
        f"- Ensaios lidos: {total}",
        f"- Ensaios válidos: {len(metricas)}",
        f"- Ensaios inválidos: {len(erros)} (detalhes em `erros.csv`)",
        "",
        "## Métricas dos ensaios válidos",
        "",
        "| Métrica | Média | Desvio padrão | Mínimo | Máximo |",
        "|---|---|---|---|---|",
    ]
    for coluna in ("tempo_avanco_s", "velocidade_media_mm_s", "pressao_max_bar", "sobressinal_mm"):
        serie = metricas[coluna]
        linhas.append(
            f"| `{coluna}` | {serie.mean():.4f} | {serie.std():.4f} "
            f"| {serie.min():.4f} | {serie.max():.4f} |"
        )

    if len(erros):
        linhas += ["", "## Ensaios inválidos", "", "| Ensaio | Motivo |", "|---|---|"]
        linhas += [f"| {e.ensaio_id} | {e.motivo} |" for e in erros.itertuples()]

    linhas += ["", "## Modelo de previsão do tempo de avanço", ""]
    if resultado is None:
        linhas.append(f"Treino não realizado: {motivo_sem_modelo}")
    else:
        resumo = resultado.resumo
        p = resumo["particoes"]
        linhas += [
            f"- Partições: treino {p['treino']}, validação {p['validacao']}, teste {p['teste']} "
            f"(semente {resumo['semente']})",
            f"- Modelo escolhido pelo MAE de validação: **{resumo['modelo_escolhido']}**",
            f"- Teste: MAE = {resumo['teste']['mae_s']:.4f} s, R² = {resumo['teste']['r2']:.3f}",
            f"- Linha de base (média) no teste: MAE = "
            f"{resumo['teste_linha_de_base']['mae_s']:.4f} s",
            "",
            "| Candidato | MAE validação (s) | R² validação |",
            "|---|---|---|",
        ]
        linhas += [
            f"| {nome} | {m['mae_s']:.4f} | {m['r2']:.3f} |"
            for nome, m in resumo["validacao"].items()
        ]
        linhas += [
            "",
            "Limite: o modelo só vale dentro da faixa de pressão e carga dos dados de treino.",
        ]

    linhas += [
        "",
        "## Figuras",
        "",
        "![Ensaio típico](figuras/ensaio_exemplo.png)",
        "",
        "![Tempo de avanço × pressão](figuras/tempo_vs_pressao.png)",
    ]
    if resultado is not None:
        linhas += ["", "![Previsto × real](figuras/previsto_vs_real.png)"]

    (pasta / "relatorio.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
