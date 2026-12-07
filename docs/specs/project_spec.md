# Especificação do Projeto — Pipeline de Análise de Ensaios de Bancada

> Spec-Driven Development: este arquivo foi escrito **antes** do código e é a
> referência para o desenvolvimento humano e para o agente de IA.
> Toda mudança de comportamento começa aqui.

## 1. Contexto e problema

Em ensaios de bancada com atuadores pneumáticos (cilindro de dupla ação,
válvula direcional, sensor de pressão e sensor de posição linear), cada ensaio
gera um arquivo CSV com a série temporal dos sensores. Hoje a análise é feita à
mão em planilhas:

- o tempo de avanço é lido "no olho" no gráfico;
- fórmulas são copiadas entre abas e ficam inconsistentes;
- ensaios com falha de aquisição (sensor desconectado, arquivo cortado) passam
  despercebidos;
- não há como reproduzir o resultado de outra pessoa.

## 2. Objetivo

Um pipeline em Python, reprodutível, que:

1. lê os ensaios brutos;
2. valida cada ensaio e separa os inválidos com o motivo;
3. calcula métricas de desempenho por ensaio;
4. treina e avalia um modelo de aprendizado de máquina que **prevê o tempo de
   avanço** a partir da pressão de alimentação e da carga;
5. gera figuras e um relatório em Markdown.

## 3. Entradas

| Entrada | Formato | Descrição |
|---|---|---|
| `configs/config.yaml` | YAML | Caminhos, parâmetros de processamento e hiperparâmetros. |
| `data/raw/ensaios.csv` | CSV | Uma linha por ensaio: `ensaio_id`, `arquivo`, `pressao_alimentacao_bar`, `carga_kg`. |
| `data/raw/series/<arquivo>.csv` | CSV | Série temporal do ensaio: `tempo_s`, `pressao_bar`, `posicao_mm`. |

Regras das entradas:

- `tempo_s` estritamente crescente, em segundos.
- `pressao_bar` em bar manométrico, `>= 0`.
- `posicao_mm` em mm, de 0 (recuado) até o curso nominal (`curso_mm` no config).
- `pressao_alimentacao_bar > 0` e `carga_kg >= 0`.

## 4. Processamento

### 4.1 Validação (por ensaio)

Um ensaio é **inválido** se:

- faltar alguma coluna obrigatória;
- tiver valores ausentes (NaN);
- tiver menos de `min_amostras` linhas;
- `tempo_s` não for estritamente crescente;
- `pressao_bar` tiver valor negativo;
- a posição inicial já estiver acima de `limiar_inicial` × `curso_mm` (cilindro não começou recuado);
- `pressao_alimentacao_bar <= 0`, `carga_kg < 0` ou algum deles ausente em `ensaios.csv`;
- a posição nunca atingir `limiar_final` × `curso_mm` (o cilindro não completou o avanço).

### 4.2 Métricas (por ensaio válido)

- `tempo_avanco_s`: tempo entre a posição cruzar `limiar_inicial` × curso e
  `limiar_final` × curso (padrão 5 % e 95 %), com interpolação linear entre amostras.
- `velocidade_media_mm_s`: `(limiar_final − limiar_inicial) × curso_mm / tempo_avanco_s`.
- `pressao_max_bar`: maior pressão medida.
- `sobressinal_mm`: `max(posicao_mm) − curso_mm`, limitado a no mínimo 0.

### 4.3 Modelo de aprendizado de máquina

- **Alvo:** `tempo_avanco_s`.
- **Atributos:** `pressao_alimentacao_bar`, `carga_kg`.
- **Particionamento:** treino / validação / teste (padrão 70 / 15 / 15 %),
  sorteado com `semente` fixa.
- **Candidatos:** linha de base (média do treino), `Ridge` e `RandomForestRegressor`,
  com hiperparâmetros no config.
- **Seleção:** menor MAE na validação. O conjunto de teste é usado **uma única
  vez**, apenas no modelo escolhido.
- **Métricas reportadas:** MAE e R² em validação e teste.

## 5. Saídas (em `results/`)

| Arquivo | Conteúdo |
|---|---|
| `metricas_ensaios.csv` | Uma linha por ensaio válido com as métricas da seção 4.2. |
| `erros.csv` | Ensaios inválidos: `ensaio_id`, `motivo`. |
| `modelo_metricas.json` | Modelo escolhido, hiperparâmetros, tamanho das partições, MAE/R². |
| `figuras/*.png` | Curva de um ensaio típico; tempo de avanço × pressão; previsto × real. |
| `relatorio.md` | Resumo legível de tudo acima. |

## 6. Casos de erro

| Situação | Comportamento |
|---|---|
| `config.yaml` inexistente ou campo obrigatório faltando | Encerra com mensagem clara (`ConfigError`) e código de saída ≠ 0. |
| `ensaios.csv` inexistente | Encerra com mensagem clara e código de saída ≠ 0. |
| Arquivo de série de um ensaio inexistente | Ensaio vai para `erros.csv`; pipeline continua. |
| Ensaio reprovado na validação (4.1) | Ensaio vai para `erros.csv` com o motivo; pipeline continua. |
| Menos de `min_ensaios_modelo` ensaios válidos | Métricas e relatório são gerados; o treino é pulado e o relatório explica o motivo. |
| Nenhum ensaio válido | Encerra com mensagem clara e código de saída ≠ 0. |

## 7. Critérios de aceite

1. `pytest` passa sem falhas usando apenas dados sintéticos gerados nos próprios testes.
2. `ruff check .` não aponta problemas.
3. Com os dados sintéticos padrão (`python -m ensaio_lab gerar-dados`), o comando
   `python -m ensaio_lab executar` termina com código 0 e cria todos os arquivos da seção 5.
4. Para um sinal sintético com avanço linear conhecido, `tempo_avanco_s` calculado
   difere do valor analítico em menos de 1 ms.
5. Ensaios corrompidos de propósito (coluna faltando, NaN, tempo fora de ordem,
   pressão negativa, avanço incompleto) aparecem em `erros.csv` com o motivo correto.
6. Rodar o pipeline duas vezes com a mesma semente produz `modelo_metricas.json` idêntico.
7. O modelo escolhido tem MAE de teste menor que a linha de base (média).
8. Nenhum caminho absoluto no código; todos os caminhos vêm do config e são
   relativos à raiz do projeto.

## 8. Fora do escopo

- Aquisição de dados em tempo real / comunicação com o CLP.
- Interface gráfica.
- Dados de pessoas (o projeto lida só com dados de máquina).
