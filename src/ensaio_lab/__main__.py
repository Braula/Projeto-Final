"""Linha de comando: `python -m ensaio_lab {gerar-dados,executar}`."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from ensaio_lab.config import ConfigError, carregar_config
from ensaio_lab.pipeline import PipelineError, executar
from ensaio_lab.synthetic import gerar_conjunto


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ensaio_lab", description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml", help="arquivo YAML")
    sub = parser.add_subparsers(dest="comando", required=True)

    gerar = sub.add_parser("gerar-dados", help="cria ensaios SINTÉTICOS em data/raw/")
    gerar.add_argument("--forcar", action="store_true", help="sobrescreve dados existentes")
    sub.add_parser("executar", help="roda o pipeline completo")

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    try:
        config = carregar_config(args.config)
        if args.comando == "gerar-dados":
            sint = config.get("dados_sinteticos", {})
            metadados = gerar_conjunto(
                pasta_raw=Path(config["caminhos"]["metadados"]).parent,
                n_ensaios=sint.get("n_ensaios", 80),
                curso_mm=config["processamento"]["curso_mm"],
                frequencia_hz=sint.get("frequencia_hz", 500),
                duracao_s=sint.get("duracao_s", 2.0),
                n_corrompidos=sint.get("n_corrompidos", 6),
                semente=sint.get("semente", 7),
                forcar=args.forcar,
            )
            print(f"{len(metadados)} ensaios sintéticos gerados.")
        else:
            resumo = executar(config)
            print(
                f"Concluído: {resumo.n_validos} válidos, {resumo.n_invalidos} inválidos, "
                f"modelo treinado: {'sim' if resumo.modelo_treinado else 'não'}. "
                f"Veja {config['caminhos']['resultados'] / 'relatorio.md'}"
            )
    except (ConfigError, PipelineError, FileExistsError) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
