# Spotify Streaming Analytics – Engenharia de Dados (ETL)

**Disciplina:** Banco de Dados 2  
**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas  
**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia de São Paulo (IFSP) – Câmpus Jacareí  
**Docente:** Profº Raul E. S. Castanhari  
**Integrantes:** Camila R. Ribeiro, Helena Vieira e Maria Clara Pastor  

---

📄 **Relatório final (Partes 1, 2 e 3 em um só documento):** [Relatorio_Final_Spotify_Analytics.pdf](Relatorio_Final_Spotify_Analytics.pdf) ([Word](Relatorio_Final_Spotify_Analytics.docx))

## 📖 1. Contexto do Projeto

Este projeto foi desenvolvido como atividade prática da disciplina de **Banco de Dados 2**, cobrindo o ciclo completo de um pipeline de **Engenharia de Dados (ETL – *Extract, Transform, Load*)** e análise de dados sobre o ecossistema de streaming musical do **Spotify**.

O trabalho utilizou dois conjuntos de dados reais originários da plataforma Kaggle:
1. **Conjunto 1 (Top 100 All-Time):** Metadados qualitativos detalhados sobre características acústicas (dançabilidade, energia, valência, BPM, gênero, país e ano de lançamento). Fonte: [Spotify Global Hits and Artist Analytics](https://www.kaggle.com/datasets/emanfatima2/spotify-global-hits-and-artist-analytics).
2. **Conjunto 2 (Top 2.500 Tracks):** Métricas de audiência: volume de streams totais acumulados e reproduções diárias. Fonte: [Spotify's Most Streamed Songs 2024-2026](https://www.kaggle.com/datasets/asmonline/spotify-song-performance-dataset).

---

## 🛠️ 2. O Que Foi Feito nas 3 Etapas

### Parte 1: Extração e Carga (ETL)
* **Banco Relacional (SQLite):** Extração do Conjunto 2 (2.500 registros) com colunas tipadas, na tabela `spotify_daily_streams`.
* **Banco NoSQL Orientado a Documentos (MongoDB):** Estruturação do Conjunto 1 (100 registros) em documentos hierárquicos semiestruturados com subdocumentos aninhados (`audio_features: {bpm, danceability, energy}`), inseridos na coleção `spotify_nosql.top100_songs`. Uma cópia dos documentos fica em `spotify_top100_documents.json` para importação manual (`mongoimport`).

### Parte 2: Transformação de Dados (Pandas)
Implementação de rotinas de limpeza, padronização e enriquecimento conforme as diretrizes da disciplina:
* **Desmembramento de colunas mistas:** A coluna `Songs & Artist` foi dividida nas colunas atômicas `artista` e `titulo_musica`.
* **Tratamento de dados nulos:** Identificação e imputação de valores ausentes (`NaN`) na coluna `Daily` por `0` (zero).
* **Conversão de tipos (*Type Casting*):** Coerção estrita das métricas para inteiros de 64 bits (`int64`).
* **Unicidade:** Remoção de registros 100% idênticos (nenhum encontrado). Há 26 pares 'artista - título' repetidos, mantidos porque os valores de streams diferem (a base não informa a versão de cada faixa).
* **Enriquecimento com regras de negócio:** Criação da métrica `taxa_giro_diario_pct` (giro de catálogo diário) e da coluna categórica `classificacao_catalogo` (*Mega Hit Histórico*, *Alta Rotação Contemporânea*, *Catálogo Estável* e *Reprodução Residual*).
* **Persistência dos dados tratados:** Gravação no arquivo `spotify_data_transformed.csv` e na tabela `spotify_transformed_streams` no SQLite.

### Parte 3: Execução de Operações e Geração de Conhecimentos
Os dados são carregados dos próprios bancos: o Conjunto 2 transformado vem do **SQLite** (`spotify_transformed_streams`, via `read_sql`) e o Conjunto 1 vem do **MongoDB** (`top100_songs`). Depois disso é aplicada estatística descritiva com Pandas (filtros, contagens, médias, medianas, somas por grupo e uma razão percentual) para responder às 6 questões definidas na Parte 1. Não foram usados testes de hipótese nem modelos de inteligência artificial.

---

## 📊 3. Resultados e Conhecimentos Obtidos

| Questão (Parte 1) | Operação | Resultado | Leitura (com limites) |
| :--- | :--- | :--- | :--- |
| **1.** Dança (> 0,70) e energia (> 0,65) levam ao topo? | Filtro combinado, posição média/mediana e contagem no Top 10/20/50 | 18 de 100 músicas. 0 no Top 10, 1 no Top 20 (*Señorita*), 8 no Top 50. Posição média #58,0 (demais #48,9). | Esse perfil não se destaca no topo desta lista. A diferença não foi testada estatisticamente. |
| **2.** Quais países e gêneros se destacam? | `value_counts` | EUA 52, Reino Unido 18, Canadá 8, Austrália 5, Coreia do Sul 3. Só países de língua inglesa: 88. Pop 17, Indie Pop 12, Alt Rock 7, Hip-Hop 7, Synth-Pop 6; 73 com "pop" no rótulo. | O Top 100 é concentrado em artistas de língua inglesa e em variações do pop. |
| **3.** Músicas recentes ou clássicos? | Contagem por ano de lançamento | 80 de 2015 em diante, 20 anteriores. Ano médio 2016,8. Mais antiga: *Running Up That Hill* (1985). | A lista é majoritariamente recente, mas um quinto é anterior a 2015. |
| **4.** Média diária e faixas com milhões por dia? | Média, mediana e filtro (≥ 1 milhão) | Média 504.063; mediana 376.330; 245 faixas. Líderes: *Who* (7,55 mi), *BIRDS OF A FEATHER* (7,19 mi), *Lose Control* (7,08 mi). | A base não tem data de lançamento, então não dá para saber há quanto tempo cada faixa saiu. |
| **5.** Artistas com maior total acumulado? | `groupby` por artista (Pandas) | Taylor Swift 39,78 bi (42 faixas), The Weeknd 38,46 bi (26), Bad Bunny 34,00 bi (36), Drake 33,07 bi (33), Ed Sheeran 32,53 bi (23). | Mede streams acumulados na base, não receita nem valor de catálogo. |
| **6.** Quais faixas têm giro alto ou baixo? | diário ÷ total × 100 | Mediana 0,045%/dia. Maiores: *Who* 1,25%, *Good Luck, Babe!* 0,73%. Com ≥ 1 bi e giro < 0,01%: duas faixas natalinas. | É uma única medição: não indica tendência. O padrão natalino sugere sazonalidade. |

**Limitações:** uma única coleta, sem data registrada; no Conjunto 1 o campo `alltime_rank` não segue exatamente o total de streams (21 inversões); os totais diferem entre os dois conjuntos; os 2 valores diários ausentes foram preenchidos com 0.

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
├── Relatorio_Final_Spotify_Analytics.pdf / .docx         # Relatório final unificado
│
├── extracao_dados.py                                     # Parte 1: Extração e Carga (SQLite + MongoDB)
├── transformacao_dados.py                                # Parte 2: Pipeline de Transformação (Pandas → SQLite)
├── analise_conhecimentos.py                              # Parte 3: Operações lendo do SQLite e do MongoDB
├── resultados_analise.txt                                # Saída gravada pela análise
│
├── mostrar_banco_relacional.py                           # Evidência Parte 1: SQLite
├── mostrar_banco_mongodb.py                              # Evidência Parte 1: MongoDB (pymongo)
├── consultas_mongodb.js                                  # Evidência Parte 1: MongoDB (mongosh)
├── print_dados_brutos.py                                 # Evidência Parte 2: amostra bruta
├── print_dados_transformados.py                          # Evidência Parte 2: amostra transformada
├── mostrar_repositorio_sqlite.py                         # Evidência Parte 3: dados carregados no SQLite
├── consultas_repositorio_mongodb.js                      # Evidência Parte 3: dados carregados no MongoDB
├── print_*.png                                           # Prints das execuções acima
│
├── Relatório Trabalho Banco de Dados - Parte 1.pdf       # Entrega da Parte 1
├── Relatório Trabalho Banco de Dados - Parte 2.pdf       # Entrega da Parte 2
├── resolucao_exercicio_extracao.md                       # Texto de apoio da Parte 1
├── resolucao_exercicio_transformacao.md                  # Texto de apoio da Parte 2
├── resolucao_exercicio_operacoes.md                      # Texto de apoio da Parte 3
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
python mostrar_repositorio_sqlite.py  # Parte 3: dados carregados no SQLite
mongosh spotify_nosql --quiet consultas_mongodb.js              # Parte 1: MongoDB
mongosh spotify_nosql --quiet consultas_repositorio_mongodb.js  # Parte 3: MongoDB
```

---

## 🖼️ 6. Evidências

### Parte 1: dados armazenados em cada banco

**SQLite:** consulta SQL (`mostrar_banco_relacional.py`) no arquivo `spotify_analytics.db`

![Dados no SQLite](print_banco_sqlite.png)

**MongoDB:** consulta com `mongosh` na coleção `spotify_nosql.top100_songs`

![Dados no MongoDB](print_banco_mongodb.png)

### Parte 2: dados brutos vs. transformados (mesmas linhas)

![Amostra dos dados brutos](print_1_dados_brutos.png)

![Amostra dos dados transformados](print_2_dados_transformados.png)

### Parte 3: dados carregados no repositório final

![Repositório SQLite](print_repositorio_sqlite.png)

![Repositório MongoDB](print_repositorio_mongodb.png)

### Parte 3: execução das análises

![Análise do Conjunto 1](print_analise_1.png)

![Análise do Conjunto 2](print_analise_2.png)
