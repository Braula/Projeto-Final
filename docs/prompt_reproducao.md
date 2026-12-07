# Prompt para reproduzir o projeto com outra IA

Estruturado no formato do "Prompt Técnico" do curso:
contexto, objetivo, problema, ambiente, código, requisitos, restrições e critério de sucesso.
Para o resultado ficar o mais próximo possível, **anexe junto** `docs/specs/project_spec.md`
e `AGENTS.md`. A spec é a fonte da verdade; o prompt só a resume.

---

```text
## Contexto
Sou aluno de um curso de desenvolvimento de software assistido por IA (Unesp).
O projeto final é um pipeline científico (Trilha de Pesquisa) para analisar ensaios de
bancada de atuadores pneumáticos (cilindro de dupla ação com sensor de pressão e sensor
de posição linear). Cada ensaio gera um CSV com a série temporal dos sensores.

## Objetivo
Criar um pacote Python chamado `ensaio_lab` que:
1. lê os ensaios brutos;
2. valida cada ensaio e separa os inválidos com o motivo;
3. calcula métricas por ensaio;
4. treina e avalia um modelo de ML que prevê o tempo de avanço a partir da pressão de
   alimentação e da carga;
5. gera figuras e um relatório em Markdown.

## Problema
Hoje a análise é feita à mão em planilhas: tempo de avanço lido "no olho", fórmulas
copiadas entre abas, ensaios com falha de aquisição passando despercebidos e resultados
que não se reproduzem.

## Ambiente
- Ubuntu (WSL2), Python 3.14, ambiente virtual em `.venv/` criado com `python3 -m venv`.
- Bibliotecas: numpy, pandas, scikit-learn, matplotlib (backend Agg), PyYAML, pytest, ruff.
  Fixe as versões em requirements.txt e inclua `-e .` no final.
- Pacote em layout `src/` com pyproject.toml (setuptools); pytest com `pythonpath = ["src"]`;
  ruff com line-length 100 e regras E, F, I, B, UP, SIM.

## Código (estrutura obrigatória)
.
├── AGENTS.md
├── Makefile               # targets: venv, data, run, test, lint, format, check, clean
├── manifest.yaml          # manifesto de execução (ambiente, etapas, entradas, saídas, sementes)
├── requirements.txt
├── pyproject.toml
├── .gitignore             # .venv, caches, results/, data/raw/* (exceto .gitkeep), .env, *.key
├── configs/config.yaml
├── data/raw/.gitkeep
├── docs/
│   ├── specs/project_spec.md
│   ├── skills/relatorio-ensaio/SKILL.md
│   ├── abordagem_ia.md
│   └── etica_seguranca.md
├── src/ensaio_lab/
│   ├── __init__.py, __main__.py
│   ├── config.py      # carregar_config(): lê YAML, ConfigError se faltar campo, frações somam 1,
│   │                  # 0 < limiar_inicial < limiar_final < 1, curso_mm > 0; caminhos viram Path
│   ├── io.py          # ler_metadados() e ler_serie(); FileNotFoundError com mensagem clara
│   ├── validation.py  # EnsaioInvalido; validar_parametros(); validar_serie() (funções puras)
│   ├── processing.py  # instante_cruzamento() com interpolação linear; tempo_avanco();
│   │                  # calcular_metricas() (funções puras)
│   ├── model.py       # dividir_dados(); criar_candidatos(); treinar_e_avaliar() -> ResultadoModelo
│   ├── report.py      # CSVs, JSON (sort_keys, indent 2), 3 figuras PNG, relatorio.md
│   ├── pipeline.py    # processar_ensaios() e executar(); PipelineError para erros fatais
│   └── synthetic.py   # gerador de dados SINTÉTICOS com defeitos de propósito
└── tests/  conftest.py, test_processing.py, test_validation.py, test_model.py, test_pipeline.py

## Requisitos
Entradas:
- configs/config.yaml com as seções:
  caminhos (metadados: data/raw/ensaios.csv, series: data/raw/series, resultados: results);
  processamento (curso_mm: 100, limiar_inicial: 0.05, limiar_final: 0.95, min_amostras: 50);
  modelo (semente: 42, frações 0.70/0.15/0.15, min_ensaios_modelo: 20, ridge.alpha: 1.0,
          random_forest: n_estimators 200, max_depth 6, min_samples_leaf 2);
  dados_sinteticos (n_ensaios 80, frequencia_hz 500, duracao_s 2.0, n_corrompidos 6, semente 7).
- data/raw/ensaios.csv: ensaio_id, arquivo, pressao_alimentacao_bar, carga_kg.
- data/raw/series/<arquivo>.csv: tempo_s, pressao_bar, posicao_mm.

Validação (ensaio inválido vai para results/erros.csv com o motivo e o pipeline continua):
coluna ausente; NaN; menos de min_amostras linhas; tempo não estritamente crescente;
pressão negativa; posição inicial >= limiar_inicial·curso ("não começou recuado");
posição máxima < limiar_final·curso ("avanço incompleto"); pressão de alimentação <= 0,
carga < 0 ou parâmetros ausentes; arquivo da série inexistente.

Métricas:
- tempo_avanco_s = instante em que a posição cruza 95 % do curso − instante em que cruza 5 %,
  com interpolação linear entre amostras; erro se não for positivo;
- velocidade_media_mm_s = (0.95 − 0.05)·curso / tempo_avanco_s;
- pressao_max_bar = máximo da pressão;
- sobressinal_mm = max(0, posição máxima − curso).

Modelo:
- alvo tempo_avanco_s; atributos pressao_alimentacao_bar e carga_kg;
- particionamento treino/validação/teste com numpy default_rng(semente).permutation;
- candidatos: DummyRegressor(mean), make_pipeline(StandardScaler, Ridge),
  RandomForestRegressor(random_state=semente);
- escolher pelo menor MAE de validação; usar o teste uma única vez, só no escolhido
  e na linha de base; arredondar métricas a 6 casas;
- se houver menos de min_ensaios_modelo válidos, pular o treino, explicar no relatório
  e apagar um modelo_metricas.json antigo.

Saídas em results/: metricas_ensaios.csv, erros.csv, modelo_metricas.json,
figuras/ensaio_exemplo.png (posição e pressão em eixos gêmeos),
figuras/tempo_vs_pressao.png (dispersão colorida pela carga),
figuras/previsto_vs_real.png (com linha ideal), relatorio.md.

Gerador sintético (synthetic.py):
- pressão uniforme 3–8 bar, carga uniforme 0–20 kg (2 casas);
- duração do movimento = (0.15 + 0.06·carga/(pressão − 1))·N(1, 0.03);
- posição em smoothstep a partir de t = 0.2 s, ruído N(0, 0.2 mm), cortada em >= 0;
- pressão de primeira ordem: comutação em 0.1 s, tau 0.05 s, ruído N(0, 0.02 bar), cortada em >= 0;
- os primeiros n_corrompidos ensaios recebem, em ordem: coluna ausente, NaN,
  tempo fora de ordem, pressão negativa, avanço incompleto (posição × 0.6), arquivo ausente;
- recusar sobrescrever data/raw/ensaios.csv sem --forcar.

Linha de comando: `python -m ensaio_lab [--config caminho] {gerar-dados [--forcar], executar}`;
erro fatal imprime "ERRO: ..." no stderr e retorna código 1.

Testes (pytest, apenas dados sintéticos em tmp_path):
- sinal de avanço linear 200 mm/s de t=0.1 s com amostragem de 1 ms: tempo de avanço = 0.45 s
  (tolerância 1 ms) e velocidade ≈ 200 mm/s;
- um teste para cada regra de validação e para cada defeito do gerador;
- partições disjuntas e completas; erro com poucos dados;
- modelo escolhido melhor que a linha de base; treino reprodutível;
- pipeline gera todas as saídas; duas execuções produzem JSON idêntico;
- poucos ensaios pulam o treino; config inexistente/incompleto; CLI retorna 1 sem config.

Documentação:
- docs/specs/project_spec.md com contexto, objetivo, entradas, processamento, saídas,
  casos de erro, critérios de aceite e fora do escopo;
- AGENTS.md com as seções Project Overview, Non-Negotiable Rules,
  Protected Files/Directories, Development Workflow, Commands, Testing Expectations,
  Documentation Expectations;
- SKILL.md com cabeçalho name/description e seções Procedimento, Recomendação de decisão,
  O que não fazer;
- abordagem_ia.md (IA como ferramenta × componente, com base de dados, hiperparâmetros,
  partições, resultados e limites) e etica_seguranca.md (LGPD, transparência, limites,
  validação do código gerado), cada um com um trecho [PREENCHER PESSOALMENTE];
- README.md com problema, estrutura, como rodar com e sem make, uso de dados reais,
  saídas, tabela de parâmetros, testes e links para os docs.
Escreva tudo (código, nomes, mensagens e documentação) em português.

## Restrições
- Escreva a spec antes do código e siga-a.
- Funções de cálculo e validação devem ser puras; I/O só em io.py e report.py.
- Nenhum caminho absoluto; tudo vem do config, relativo à raiz do projeto.
- Não invente dados reais; todo dado de exemplo vem do gerador e é declarado sintético.
- Nada de dados pessoais, credenciais ou chaves no repositório.
- Não pule nem afrouxe testes para fazê-los passar.

## Critério de sucesso
No Ubuntu, a partir da raiz:
make venv && make check && make data && make run
termina sem erros: ruff sem avisos, todos os testes passando, 74 ensaios válidos,
6 inválidos com os motivos certos, e um modelo escolhido com MAE de teste menor que a
linha de base. Ao final, rode esses comandos, mostre a saída real e liste
o que eu preciso revisar ou preencher pessoalmente.
```
