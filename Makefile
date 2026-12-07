# Comandos padronizados do projeto (Ubuntu/WSL). Rode a partir da raiz.
# target: pré-requisitos
#	receita

PY := .venv/bin/python

.PHONY: venv data run test lint format check clean

venv:
	python3 -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

data:
	$(PY) -m ensaio_lab gerar-dados

run:
	$(PY) -m ensaio_lab executar

test:
	$(PY) -m pytest

lint:
	$(PY) -m ruff check .

format:
	$(PY) -m ruff format .

check: lint test

clean:
	rm -rf results .pytest_cache .ruff_cache
