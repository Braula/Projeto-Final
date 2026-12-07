# Aspectos éticos e de segurança

## Privacidade de dados (LGPD)

- O projeto trata apenas dados de máquina (pressão, posição, carga). Não há
  dados pessoais.
- O repositório contém apenas dados **sintéticos**, gerados por código e marcados como tais.
- `.gitignore` bloqueia `data/raw/*`, `results/`, `.env` e chaves: dados reais
  de laboratório não vão para o Git.
- Os nomes de arquivos e ensaios não identificam operadores nem alunos.
- O `AGENTS.md` proíbe o agente de enviar conteúdo de `data/` para serviços externos
  e de incluir credenciais ou dados pessoais no repositório.
- O gerador sintético recusa sobrescrever `data/raw/ensaios.csv` sem `--forcar`,
  para não apagar dados reais por engano.

## Transparência sobre o uso de IA

- `docs/abordagem_ia.md` separa o que a IA fez no desenvolvimento do que a IA faz
  dentro da solução.
- O relatório gerado diz de quais arquivos vêm os números e quais são os limites do modelo.
- Nenhum texto do relatório é gerado por modelo de linguagem: todo número vem de cálculo.

## Limites da automação

- Ensaios inválidos não são "consertados": vão para `erros.csv` com o motivo, e a
  decisão fica com uma pessoa.
- O modelo não extrapola com segurança fora da faixa de treino.
- O pipeline não comanda a bancada; ele só analisa dados já gravados.

## Validação do código gerado por IA

1. **Spec antes do código:** a IA trabalhou contra critérios de aceite escritos
   antes, em `docs/specs/project_spec.md`.
2. **Testes com resposta conhecida:** o tempo de avanço é conferido contra um sinal
   com valor analítico (0,45 s, erro < 1 ms).
3. **Testes de erro:** cada defeito previsto na spec tem um teste.
4. **Reprodutibilidade:** um teste roda o pipeline duas vezes e exige resultados idênticos.
5. **Lint:** `ruff check` sem avisos.
6. **Revisão humana** com as perguntas do curso: novas bibliotecas? testes
   suprimidos? risco de estouro de memória? credenciais ou caminhos sensíveis?

> **[PREENCHER PESSOALMENTE]** Registre aqui sua revisão: o que você leu, o que
> testou à mão e o que encontrou ou alterou.
