# Spotify Streaming Analytics – Engenharia de Dados (ETL)

**Disciplina:** Banco de Dados 2  
**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas  
**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia de São Paulo (IFSP) – Câmpus Jacareí  
**Docente:** Profº Raul E. S. Castanhari  
**Integrantes:** Camila R. Ribeiro, Helena Vieira e Maria Clara Pastor  

---

## 📖 1. Contexto do Projeto

Este projeto foi desenvolvido como atividade prática da disciplina de **Banco de Dados 2**, cobrindo o ciclo completo de um pipeline de **Engenharia de Dados (ETL – *Extract, Transform, Load*)** e análise de dados sobre o ecossistema de streaming musical do **Spotify**.

O trabalho utilizou dois conjuntos de dados reais originários da plataforma Kaggle:
1. **Conjunto 1 (Top 100 All-Time):** Metadados qualitativos detalhados sobre características acústicas (dançabilidade, energia, valência, BPM, gênero, país e ano de lançamento).
2. **Conjunto 2 (Top 2.500 Tracks):** Métricas massivas de audiência contínua, volume de streams totais acumulados e reproduções diárias.

---

## 🛠️ 2. O Que Foi Feito nas 3 Etapas

### Parte 1: Extração e Carga (ETL)
* **Banco Relacional (SQLite):** Extração do Conjunto 2 (2.500 registros) com tipagem estrita para a tabela `spotify_daily_streams`, otimizada para consultas agregadas (`SUM`, `AVG`, `COUNT`).
* **Banco NoSQL Orientado a Documentos (MongoDB):** Estruturação do Conjunto 1 (100 registros) em documentos hierárquicos semiestruturados com subdocumentos aninhados (`audio_features: {bpm, danceability, energy}`), inseridos na coleção `spotify_nosql.top100_songs`. Uma cópia dos documentos fica em `spotify_top100_documents.json` para importação manual (`mongoimport`).

### Parte 2: Transformação de Dados (Pandas)
Implementação de rotinas de limpeza, padronização e enriquecimento conforme as diretrizes da disciplina:
* **Desmembramento de colunas mistas:** A coluna `Songs & Artist` foi dividida nas colunas atômicas `artista` e `titulo_musica`.
* **Tratamento de dados nulos:** Identificação e imputação de valores ausentes (`NaN`) na coluna `Daily` por `0` (zero).
* **Conversão de tipos (*Type Casting*):** Coerção estrita das métricas para inteiros de 64 bits (`int64`).
* **Unicidade:** Remoção de registros 100% idênticos (nenhum encontrado). Os 26 nomes repetidos são versões distintas da faixa, com streams diferentes, e foram mantidos.
* **Enriquecimento com regras de negócio:** Criação da métrica `taxa_giro_diario_pct` (giro de catálogo diário) e da coluna categórica `classificacao_catalogo` (*Mega Hit Histórico*, *Alta Rotação Contemporânea*, *Catálogo Estável* e *Reprodução Residual*).
* **Persistência dos dados tratados:** Gravação no arquivo `spotify_data_transformed.csv` e na tabela `spotify_transformed_streams` no SQLite.

### Parte 3: Execução de Operações e Geração de Conhecimentos
Os dados são carregados dos próprios bancos: o Conjunto 2 transformado vem do **SQLite** (`spotify_transformed_streams`, via `read_sql`) e o Conjunto 1 vem do **MongoDB** (`top100_songs`). Depois disso são aplicadas as operações estatísticas e analíticas que respondem às 6 questões de negócio definidas na concepção do trabalho.

---

## 📊 3. Tabela Consolidada de Resultados e Conhecimentos Obtidos

| Questão Definida na Parte 1 | Operação Executada | Resultado / Conhecimento Obtido | Conclusão Prática |
| :--- | :--- | :--- | :--- |
| **1. Dançabilidade (> 0.70) e Energia (> 0.65) garantem o topo histórico?** | Filtro booleano combinado e cálculo de ranking médio | Apenas **18% das músicas** têm alta dança e energia simultaneamente. No Top 20, há apenas **1 música** (*Señorita*). Ranking médio dessas faixas: **#58.0** (abaixo da média geral #50.5). | **Músicas puramente dançantes não dominam o topo histórico.** Os maiores sucessos de longo prazo apostam em melodias vocais equilibradas. |
| **2. Quais países e gêneros mais se destacam no Top 100?** | Agrupamento por frequência (`value_counts`) | **Países:** EUA (52%), Reino Unido (18%), Canadá (8%), Austrália (5%) e Coreia do Sul (3%). Países anglófonos somam **83%**.<br>**Gêneros:** Pop (17), Indie Pop (12), Alt Rock (7), Hip-Hop (7) e Synth-Pop (6). | A indústria musical anglófona e o gênero **Pop/Indie Pop** exercem forte hegemonia no consumo global da plataforma. |
| **3. O público prefere músicas recentes ou há clássicos de antes de 2015?** | Distribuição temporal por ano de lançamento | **80% das faixas** foram lançadas a partir de 2015; apenas **20%** são anteriores. O ano médio é **2016.8**. Faixa mais antiga: *Running Up That Hill* (Kate Bush, **1985**). | **Forte preferência por músicas da era do streaming.** Clássicos antigos só entram no Top 100 quando impulsionados por fenômenos virais externos. |
| **4. Qual a média diária de streams e quantas faixas atraem milhões todo dia?** | Média aritmética e filtro de corte ($\ge 1\text{M}$) | Média geral: **504.063 streams/dia**.<br>**245 faixas** superam 1 milhão/dia.<br>Líderes diários: *Jimin – "Who"* (7,55M/dia), *Billie Eilish* (7,19M/dia) e *Teddy Swims* (7,08M/dia). | Uma minoria seleta de faixas virais recentes consegue manter tração diária multimilionária contínua. |
| **5. Quais artistas possuem o maior volume total acumulado no catálogo?** | `GROUP BY artista` com `SUM(streams_totais)` | 1. **👑Taylor Swift:** 39,78 bilhões (42 faixas)<br>2. **The Weeknd:** 38,46 bilhões (26 faixas)<br>3. **Bad Bunny:** 34,00 bilhões (36 faixas)<br>4. **Drake:** 33,07 bilhões (33 faixas)<br>5. **Ed Sheeran:** 32,53 bilhões (23 faixas) | **Taylor Swift e The Weeknd** possuem os repertórios mais valiosos e consumidos da história do streaming. |
| **6. Qual o índice de rotação de catálogo (músicas acelerando vs estagnadas)?** | Cálculo percentual da taxa diária: $(\text{diario} / \text{total}) \times 100$ | **Alta rotação:** *Jimin – "Who"* (giro de **1,25%/dia**), *Chappell Roan* (**0,73%/dia**).<br>**Estagnadas / Sazonais:** Faixas com mais de 1 bilhão total com giro diário $< 0,01\%$, como canções natalinas fora de época (*Rockin' Around the Christmas Tree*, *It's Beginning to Look a Lot like Christmas*). *Shivers* aparece com 0% só porque seu valor diário era nulo no dado bruto. | O giro diário permite separar com precisão sucessos em ascensão recente de obras históricas cujo consumo diário estagnou. |

---

## 📁 4. Estrutura de Diretórios do Repositório

```text
├── dataset_1/                                            # Conjunto 1: Top 100 All-Time (Atributos Acústicos)
│   ├── spotify_alltime_top100_songs.csv                  # ← usado no trabalho
│   ├── spotify_wrapped_2025_top50_artists.csv            # extra, não usado (ver nota abaixo)
│   └── spotify_wrapped_2025_top50_songs.csv              # extra, não usado
├── dataset_2/                                            # Conjunto 2: Top 2.500 Tracks (Streams Diários e Totais)
│   ├── spotify_data.csv                                  # ← usado no trabalho
│   └── spotify top songs data 2026.csv                   # extra, não usado
│
├── LICENSE                                               # Licença do repositório
├── README.md                                             # Documentação principal do projeto
│
├── Relatório Trabalho Banco de Dados - Parte 1.pdf       # Relatório Oficial Parte 1 (PDF)
├── Relatório Trabalho Banco de Dados - Parte 2.pdf       # Relatório Oficial Parte 2 (PDF)
├── Relatório Trabalho Banco de Dados - Parte 3.pdf       # Relatório Oficial Parte 3 (PDF)
│
├── extracao_dados.py                                     # Parte 1: Extração e Carga (SQLite + MongoDB)
├── transformacao_dados.py                                # Parte 2: Pipeline de Transformação (Pandas → SQLite)
├── analise_conhecimentos.py                              # Parte 3: Operações lendo do SQLite e do MongoDB
│
├── mostrar_banco_relacional.py                           # Evidência Parte 1: consulta SQL direto no SQLite
├── mostrar_banco_mongodb.py                              # Evidência Parte 1: consulta direto no servidor MongoDB
├── print_dados_brutos.py                                 # Evidência Parte 2: amostra dos dados brutos
├── print_dados_transformados.py                          # Evidência Parte 2: amostra dos dados transformados
├── consultas_mongodb.js                                  # Consultas do mongosh usadas no print do MongoDB
│
├── print_banco_sqlite.png                                # Print Parte 1: dados no SQLite (sqlite3)
├── print_banco_mongodb.png                               # Print Parte 1: dados no MongoDB (mongosh)
├── print_1_dados_brutos.png                              # Print Parte 2: amostra bruta
├── print_2_dados_transformados.png                       # Print Parte 2: mesma amostra transformada
│
├── resolucao_exercicio_extracao.md                       # Relatório Parte 1 (Markdown)
├── resolucao_exercicio_transformacao.md                  # Relatório Parte 2 (Markdown)
├── resolucao_exercicio_operacoes.md                      # Relatório Parte 3 (Markdown)
│
└── spotify_top100_documents.json                         # Cópia dos documentos do MongoDB (para mongoimport)
```

> **Sobre os arquivos extras:** o trabalho usa **apenas dois conjuntos**: `dataset_1/spotify_alltime_top100_songs.csv` e `dataset_2/spotify_data.csv`. Os arquivos `spotify_wrapped_2025_*.csv` e `spotify top songs data 2026.csv` vieram junto no download do Kaggle e foram mantidos só como referência. Nenhum script os utiliza.

> **Arquivos gerados (não versionados):** `spotify_analytics.db` (banco SQLite) e `spotify_data_transformed.csv` são criados ao executar os scripts das Partes 1 e 2.

---

## 🚀 5. Como Executar os Scripts

### Pré-requisitos
* Python 3
* Bibliotecas: `pip install pandas pymongo`
* MongoDB Community Server rodando em `localhost:27017` (para a carga do Conjunto 1)

### Ordem de execução
Os scripts dependem uns dos outros e devem rodar nesta ordem:

```bash
python extracao_dados.py          # 1. Parte 1: cria spotify_analytics.db e carrega o MongoDB
python transformacao_dados.py     # 2. Parte 2: gera spotify_data_transformed.csv e a tabela spotify_transformed_streams
python analise_conhecimentos.py   # 3. Parte 3: operações lendo dos bancos
```

Se o MongoDB não estiver ativo, o `extracao_dados.py` avisa que os documentos **não** foram carregados e mostra o comando `mongoimport` equivalente. Nesse caso, o `analise_conhecimentos.py` usa a cópia JSON e informa isso no terminal.

### Telas de evidência
```bash
python mostrar_banco_relacional.py    # Parte 1: dados no SQLite
python mostrar_banco_mongodb.py       # Parte 1: dados no MongoDB (exige servidor ativo)
python print_dados_brutos.py          # Parte 2: amostra bruta
python print_dados_transformados.py   # Parte 2: mesma amostra transformada
```

---

## 🖼️ 6. Evidências

### Parte 1: dados armazenados em cada banco

**SQLite:** consulta com `sqlite3` no arquivo `spotify_analytics.db`

![Dados no SQLite](print_banco_sqlite.png)

**MongoDB:** consulta com `mongosh` na coleção `spotify_nosql.top100_songs`

![Dados no MongoDB](print_banco_mongodb.png)

### Parte 2: dados brutos vs. transformados (mesmas linhas)

![Amostra dos dados brutos](print_1_dados_brutos.png)

![Amostra dos dados transformados](print_2_dados_transformados.png)
