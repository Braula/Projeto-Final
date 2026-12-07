# AGENTS.md

Instruções para qualquer agente de IA (Claude Code, Copilot, Codex etc.) que
trabalhe neste repositório. São regras do projeto e valem para **toda** tarefa.
Procedimentos de tarefas específicas ficam em `docs/skills/`.

## Project Overview

Pipeline em Python para analisar ensaios de bancada de atuadores pneumáticos:
lê séries temporais de sensores (pressão e posição), valida, calcula métricas
(tempo de avanço, velocidade média, pressão máxima, sobressinal), treina um
modelo que prevê o tempo de avanço e gera um relatório.
A especificação completa está em `docs/specs/project_spec.md` e é a fonte da verdade.

## Non-Negotiable Rules

- Seguir `docs/specs/project_spec.md`. Se o pedido contradiz a spec, parar e perguntar;
  não "corrigir" a spec por conta própria.
- Não alterar as fórmulas de `src/ensaio_lab/processing.py` sem pedido explícito.
  Refatorações devem manter as saídas numericamente iguais (verificar com `pytest.approx`).
- Nunca apagar, pular (`skip`) ou afrouxar testes existentes para fazer a suíte passar.
- Não inventar dados experimentais nem resultados. Dados de exemplo só via
  `src/ensaio_lab/synthetic.py`, sempre marcados como sintéticos.
- Não usar caminhos absolutos; todo caminho vem de `configs/config.yaml`, relativo à raiz.
- Não adicionar dependências sem registrar em `requirements.txt` e justificar no pedido.
- **Proteção de dados (LGPD):** não incluir no repositório dados pessoais, nomes de
  alunos/operadores, credenciais, chaves de API ou dados reais de terceiros.
  Não enviar conteúdo de `data/` para serviços externos.

## Protected Files/Directories

- `data/raw/` — dados brutos: somente leitura. Nunca editar, sobrescrever ou apagar.
- `docs/specs/project_spec.md` — só muda com pedido explícito do autor.
- `tests/` — pode **adicionar** testes; não remover nem enfraquecer os existentes.
- `.venv/` — ambiente virtual; não modificar.

## Development Workflow

1. Ler a spec e os arquivos envolvidos antes de editar.
2. Explicar o plano em poucos passos e esperar confirmação em mudanças grandes.
3. Fazer mudanças pequenas, uma responsabilidade por vez.
4. Funções de cálculo devem ser puras (mesma entrada → mesma saída, sem I/O).
   Leitura/escrita de arquivos fica em `io.py` e `report.py`.
5. Rodar testes e lint ao final de cada mudança e informar o resultado real.

## Commands

Ambiente: Ubuntu (WSL), Python 3, ambiente virtual em `.venv/`.

- Criar ambiente: `make venv` (ou `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`)
- Testes: `make test` (ou `.venv/bin/pytest`)
- Lint: `make lint` (ou `.venv/bin/ruff check .`)
- Formatar: `make format` (ou `.venv/bin/ruff format .`)
- Gerar dados sintéticos: `make data`
- Rodar o pipeline: `make run`
- Tudo (lint + testes): `make check`

## Testing Expectations

- Toda função nova em `src/` ganha teste em `tests/`.
- Testes usam apenas dados sintéticos/mínimos criados no próprio teste (`tmp_path`).
- Comparações com números reais usam `pytest.approx` ou `numpy.isclose`.
- Cobrir casos de erro: arquivo ausente, coluna faltando, NaN, divisão por zero.
- Uma tarefa só está pronta quando `make check` passa.

## Documentation Expectations

- Mudou parâmetro em `configs/config.yaml` → atualizar a tabela de parâmetros no `README.md`.
- Mudou entrada/saída/regra → atualizar a spec **antes** do código (com aprovação).
- Mudou o modelo ou hiperparâmetros → atualizar `docs/abordagem_ia.md`.
