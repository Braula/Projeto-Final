# Abordagem de IA: ferramenta e componente

Este projeto usa IA de duas formas, que precisam ficar separadas.

## 1. IA como ferramenta de desenvolvimento

O código foi desenvolvido com um agente de codificação (Claude Code), limitado
por `AGENTS.md` e guiado por `docs/specs/project_spec.md`.

| Etapa | Uso da IA | Como foi verificado |
|---|---|---|
| Planejamento | Transformar a spec em estrutura de pacote (`io`, `validation`, `processing`, `model`, `report`, `pipeline`). | Revisão humana da estrutura contra a spec. |
| Geração de código | Primeira versão dos módulos. | Testes automatizados + leitura linha a linha (ver `docs/etica_seguranca.md`). |
| Geração de testes | Casos de borda: NaN, coluna ausente, divisão por zero, arquivo ausente, poucos dados. | Cada teste foi conferido para garantir que falha se a regra for removida. |
| Diagnóstico | Correção dos avisos do `ruff`. | `make check` limpo. |

> **[PREENCHER PESSOALMENTE]** Descreva aqui, com suas palavras, o que você
> pediu à IA, o que precisou corrigir e o que você mudou depois de revisar.

## 2. IA como componente da solução (aprendizado de máquina)

O pipeline treina um modelo de regressão que prevê o **tempo de avanço** do cilindro.

| Item | Valor |
|---|---|
| Tarefa | Regressão supervisionada |
| Alvo | `tempo_avanco_s` (calculado pelo próprio pipeline a partir do sensor de posição) |
| Atributos | `pressao_alimentacao_bar`, `carga_kg` |
| Base de dados | 80 ensaios **sintéticos** (`src/ensaio_lab/synthetic.py`), 6 corrompidos de propósito → 74 válidos |
| Particionamento | 70 % treino / 15 % validação / 15 % teste, embaralhado com semente 42 (52 / 11 / 11 ensaios) |
| Candidatos | Linha de base (média), `Ridge` (com padronização), `RandomForestRegressor` |
| Hiperparâmetros | Ridge: `alpha=1.0`. Random Forest: `n_estimators=200`, `max_depth=6`, `min_samples_leaf=2`, `random_state=42` |
| Seleção | Menor MAE na validação; teste usado uma única vez, no modelo escolhido |
| Biblioteca | scikit-learn |

### Resultado com os dados sintéticos padrão

| Modelo | MAE validação (s) | R² validação |
|---|---|---|
| Linha de base (média) | 0,0623 | −0,04 |
| Ridge | 0,0223 | 0,88 |
| **Random Forest (escolhido)** | **0,0137** | **0,94** |

No teste, o Random Forest teve MAE = 0,0227 s e R² = 0,85, contra MAE = 0,0687 s
da linha de base. O modelo erra, em média, cerca de 3× menos que "chutar a média".

### Limites

- Os dados são sintéticos; com dados reais os números vão mudar.
- O modelo só vale dentro da faixa de treino (3–8 bar, 0–20 kg).
- Com 11 ensaios no teste, as métricas têm incerteza alta.
- O modelo prevê, não substitui o ensaio: decisões de projeto seguem sendo do engenheiro.
