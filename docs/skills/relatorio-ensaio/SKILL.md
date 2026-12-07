---
name: relatorio-ensaio
description: Usar quando pedirem para analisar novos ensaios de bancada, gerar ou atualizar o relatório de resultados (results/relatorio.md) ou interpretar as métricas do pipeline.
---

## Procedimento

1. Confirmar que os novos ensaios estão em `data/raw/series/` e listados em
   `data/raw/ensaios.csv` (não editar esses arquivos; só ler).
2. Rodar `make check` para garantir que o código está íntegro.
3. Rodar `make run`.
4. Ler `results/erros.csv`. Para cada ensaio inválido, relatar o motivo como está;
   não tentar "consertar" o dado bruto.
5. Ler `results/metricas_ensaios.csv` e `results/modelo_metricas.json`.
6. Redigir a interpretação **somente** com números presentes nesses arquivos,
   citando de qual arquivo veio cada número.

## Recomendação de decisão

- Se faltar a unidade de alguma coluna nova, perguntar antes de processar.
- Se mais de 20 % dos ensaios forem inválidos, avisar o usuário antes de interpretar.
- Se o modelo escolhido não superar a linha de base, dizer isso claramente em vez de
  trocar hiperparâmetros até "dar certo".

## O que não fazer

- Não inventar dados experimentais, valores ou conclusões que não estejam nos arquivos.
- Não alterar `data/raw/`.
- Não usar o conjunto de teste para escolher modelo ou hiperparâmetros.
- Não extrapolar o modelo para pressões/cargas fora da faixa dos dados de treino.
