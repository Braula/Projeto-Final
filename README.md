# ensaio-lab — Pipeline de análise de ensaios de bancada

Pipeline em Python que analisa ensaios de atuadores pneumáticos: lê as séries de
pressão e posição, descarta ensaios com falha de aquisição (informando o motivo),
calcula tempo de avanço, velocidade média, pressão máxima e sobressinal, treina um
modelo que prevê o tempo de avanço e gera figuras e um relatório.

**Trilha:** Pesquisa. **Linguagem:** Python. **Ambiente:** Ubuntu (WSL).

## Problema

A análise de ensaios era feita à mão em planilhas: tempos lidos "no olho",
fórmulas copiadas entre abas, ensaios com defeito passando despercebidos e
resultados que não se reproduzem. Detalhes em [docs/specs/project_spec.md](docs/specs/project_spec.md).

## Estrutura

```
.
├── AGENTS.md                  # regras para agentes de IA (harness)
├── Makefile                   # comandos padronizados
├── manifest.yaml              # manifesto de execução
├── requirements.txt           # dependências com versões fixas
├── pyproject.toml             # pacote, pytest e ruff
├── configs/config.yaml        # caminhos, parâmetros e hiperparâmetros
├── data/raw/                  # dados brutos (somente leitura; fora do Git)
├── docs/
│   ├── specs/project_spec.md  # especificação (spec-driven development)
│   ├── skills/relatorio-ensaio/SKILL.md
│   ├── abordagem_ia.md        # IA como ferramenta × componente
│   └── etica_seguranca.md     # LGPD, transparência, validação
├── src/ensaio_lab/
│   ├── config.py      # leitura e verificação do config
│   ├── io.py          # leitura dos CSVs
│   ├── validation.py  # regras de validação (puras)
│   ├── processing.py  # métricas (puras)
│   ├── model.py       # treino e avaliação do modelo
│   ├── report.py      # CSV, JSON, figuras e relatório
│   ├── pipeline.py    # orquestração das etapas
│   ├── synthetic.py   # gerador de dados sintéticos
│   └── __main__.py    # linha de comando
├── tests/             # pytest com dados sintéticos
└── results/           # gerado pelo pipeline (fora do Git)
```

## Como rodar (Ubuntu / WSL)

Na raiz do projeto:

```bash
make venv     # cria .venv e instala requirements.txt
make data     # gera 80 ensaios SINTÉTICOS em data/raw/
make check    # ruff + pytest
make run      # roda o pipeline; resultados em results/
```

Sem `make`, os equivalentes são:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m ensaio_lab gerar-dados
.venv/bin/ruff check . && .venv/bin/pytest
.venv/bin/python -m ensaio_lab executar
```

Para usar outro arquivo de configuração: `python -m ensaio_lab --config outro.yaml executar`.

### Usando dados reais

1. Coloque um CSV por ensaio em `data/raw/series/` com as colunas `tempo_s`, `pressao_bar`, `posicao_mm`.
2. Crie `data/raw/ensaios.csv` com `ensaio_id,arquivo,pressao_alimentacao_bar,carga_kg`.
3. Ajuste `curso_mm` em `configs/config.yaml` e rode `make run`.

## Saídas

| Arquivo | Conteúdo |
|---|---|
| `results/metricas_ensaios.csv` | Métricas de cada ensaio válido |
| `results/erros.csv` | Ensaios inválidos e o motivo |
| `results/modelo_metricas.json` | Partições, hiperparâmetros, MAE e R² |
| `results/figuras/` | Ensaio típico, tempo × pressão, previsto × real |
| `results/relatorio.md` | Resumo legível |

## Parâmetros (`configs/config.yaml`)

| Parâmetro | Padrão | Significado |
|---|---|---|
| `processamento.curso_mm` | 100 | Curso nominal do cilindro |
| `processamento.limiar_inicial` / `limiar_final` | 0,05 / 0,95 | Frações do curso que definem início e fim do avanço |
| `processamento.min_amostras` | 50 | Mínimo de linhas por ensaio |
| `modelo.semente` | 42 | Semente do particionamento e do Random Forest |
| `modelo.fracao_*` | 0,70 / 0,15 / 0,15 | Treino / validação / teste |
| `modelo.min_ensaios_modelo` | 20 | Abaixo disso o treino é pulado |
| `modelo.ridge.alpha` | 1,0 | Regularização do Ridge |
| `modelo.random_forest.*` | 200 / 6 / 2 | `n_estimators` / `max_depth` / `min_samples_leaf` |
| `dados_sinteticos.*` | 80 ensaios, 500 Hz, 2 s, 6 corrompidos | Só para `gerar-dados` |

## Testes

32 testes em `tests/`, todos com dados sintéticos criados em pasta temporária:
cálculo com resposta analítica conhecida, cada regra de validação, particionamento,
modelo melhor que a linha de base, reprodutibilidade e erros de configuração.

## Uso de IA e ética

- [docs/abordagem_ia.md](docs/abordagem_ia.md): como a IA foi usada no desenvolvimento e o modelo dentro da solução.
- [docs/etica_seguranca.md](docs/etica_seguranca.md): LGPD, transparência, limites e validação do código gerado.
- [AGENTS.md](AGENTS.md) e [docs/skills/](docs/skills/): o harness usado com o agente.
