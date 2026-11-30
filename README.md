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
* **Banco NoSQL Orientado a Documentos (MongoDB / JSON):** Estruturação do Conjunto 1 (100 registros) em documentos hierárquicos semiestruturados com subdocumentos aninhados (`audio_features: {bpm, danceability, energy}`), exportados para `spotify_top100_documents.json`.

### Parte 2: Transformação de Dados (Pandas)
Implementação de rotinas de limpeza, padronização e enriquecimento conforme as diretrizes da disciplina:
* **Desmembramento de colunas mistas:** A coluna `Songs & Artist` foi dividida nas colunas atômicas `artista` e `titulo_musica`.
* **Tratamento de dados nulos:** Identificação e imputação de valores ausentes (`NaN`) na coluna `Daily` por `0` (zero).
* **Conversão de tipos (*Type Casting*):** Coerção estrita das métricas para inteiros de 64 bits (`int64`).
* **Enriquecimento com regras de negócio:** Criação da métrica `taxa_giro_diario_pct` (giro de catálogo diário) e da coluna categórica `classificacao_catalogo` (*Mega Hit Histórico*, *Alta Rotação Contemporânea*, *Catálogo Estável* e *Reprodução Residual*).
* **Persistência dos dados tratados:** Gravação no arquivo `spotify_data_transformed.csv` e na tabela `spotify_transformed_streams` no SQLite.

### Parte 3: Execução de Operações e Geração de Conhecimentos
Aplicação de operações estatísticas e analíticas para responder exatamente às 6 questões de negócio definidas na concepção do trabalho.

---

## 📊 3. Tabela Consolidada de Resultados e Conhecimentos Obtidos

| Questão Definida na Parte 1 | Operação Executada | Resultado / Conhecimento Obtido | Conclusão Prática |
| :--- | :--- | :--- | :--- |
| **1. Dançabilidade (> 0.70) e Energia (> 0.65) garantem o topo histórico?** | Filtro booleano combinado e cálculo de ranking médio | Apenas **18% das músicas** têm alta dança e energia simultaneamente. No Top 20, há apenas **1 música** (*Sunflower*). Ranking médio dessas faixas: **#58.0** (abaixo da média geral #50.5). | **Músicas puramente dançantes não dominam o topo histórico.** Os maiores sucessos de longo prazo apostam em melodias vocais equilibradas. |
| **2. Quais países e gêneros mais se destacam no Top 100?** | Agrupamento por frequência (`value_counts`) | **Países:** EUA (52%), Reino Unido (18%), Canadá (8%), Austrália (5%) e Coreia do Sul (3%). Países anglófonos somam **83%**.<br>**Gêneros:** Pop (17), Indie Pop (12), Alt Rock (7), Hip-Hop (7) e Synth-Pop (6). | A indústria musical anglófona e o gênero **Pop/Indie Pop** exercem forte hegemonia no consumo global da plataforma. |
| **3. O público prefere músicas recentes ou há clássicos de antes de 2015?** | Distribuição temporal por ano de lançamento | **80% das faixas** foram lançadas a partir de 2015; apenas **20%** são anteriores. O ano médio é **2016.8**. Faixa mais antiga: *Running Up That Hill* (Kate Bush, **1985**). | **Forte preferência por músicas da era do streaming.** Clássicos antigos só entram no Top 100 quando impulsionados por fenômenos virais externos. |
| **4. Qual a média diária de streams e quantas faixas atraem milhões todo dia?** | Média aritmética e filtro de corte ($\ge 1\text{M}$) | Média geral: **504.063 streams/dia**.<br>**245 faixas** superam 1 milhão/dia.<br>Líderes diários: *Jimin – "Who"* (7,55M/dia), *Billie Eilish* (7,19M/dia) e *Teddy Swims* (7,08M/dia). | Uma minoria seleta de faixas virais recentes consegue manter tração diária multimilionária contínua. |
| **5. Quais artistas possuem o maior volume total acumulado no catálogo?** | `GROUP BY artista` com `SUM(streams_totais)` | 1. **👑Taylor Swift:** 39,78 bilhões (42 faixas)<br>2. **The Weeknd:** 38,46 bilhões (26 faixas)<br>3. **Bad Bunny:** 34,00 bilhões (36 faixas)<br>4. **Drake:** 33,07 bilhões (33 faixas)<br>5. **Ed Sheeran:** 32,53 bilhões (23 faixas) | **Taylor Swift e The Weeknd** possuem os repertórios mais valiosos e consumidos da história do streaming. |
| **6. Qual o índice de rotação de catálogo (músicas acelerando vs estagnadas)?** | Cálculo percentual da taxa diária: $(\text{diario} / \text{total}) \times 100$ | **Alta rotação:** *Jimin – "Who"* (giro de **1,25%/dia**), *Chappell Roan* (**0,73%/dia**).<br>**Estagnadas / Sazonais:** Faixas com mais de 1 bilhão total com giro diário $< 0,01\%$, como canções natalinas fora de época e *Shivers* (Ed Sheeran). | O giro diário permite separar com precisão sucessos em ascensão recente de obras históricas cujo consumo diário estagnou. |

---

## 📁 4. Estrutura de Diretórios do Repositório

```text
├── dataset_1/                                            # Conjunto 1: Top 100 All-Time (Atributos Acústicos)
│   └── spotify_alltime_top100_songs.csv
├── dataset_2/                                            # Conjunto 2: Top 2.500 Tracks (Streams Diários e Totais)
│   └── spotify_data.csv
│
├── LICENSE                                               # Licença do repositório
├── README.md                                             # Documentação principal do projeto
│
├── Relatório Trabalho Banco de Dados - Parte 1.docx      # Relatório Oficial Parte 1 (Word)
├── Relatório Trabalho Banco de Dados - Parte 2.docx      # Relatório Oficial Parte 2 (Word)
├── Relatório Trabalho Banco de Dados - Parte 3.docx      # Relatório Oficial Parte 3 (Word)
│
├── analise_conhecimentos.py                              # Script Parte 3: Operações estatísticas e respostas
├── extracao_dados.py                                     # Script Parte 1: Extração e Carga (SQLite + MongoDB)
│
├── print_dados_brutos.py                                 # Exibição no terminal: Amostra dos Dados Brutos
├── print_dados_transformados.py                           # Exibição no terminal: Amostra dos Dados Transformados
│
├── resolucao_exercicio_extracao.md                       # Relatório Parte 1 (Markdown)
├── resolucao_exercicio_operacoes.md                      # Relatório Parte 3 (Markdown)
├── resolucao_exercicio_transformacao.md                  # Relatório Parte 2 (Markdown)
│
├── spotify_top100_documents.json                         # Documentos BSON/JSON para NoSQL
└── transformacao_dados.py                                # Script Parte 2: Pipeline de Transformação (Pandas)
```
---

## 🚀 5. Como Executar os Scripts

### Pré-requisitos
* Python 3 instalado
* Biblioteca Pandas (`pip install pandas`)

### Execução no Terminal:

* **Para rodar a análise estatística e ver as respostas da Parte 3:**
  ```bash
  python analise_conhecimentos.py
  ```

* **Para rodar o pipeline de transformação da Parte 2:**
  ```bash
  python transformacao_dados.py
  ```

* **Para rodar a extração e carga inicial da Parte 1:**
  ```bash
  python extracao_dados.py
  ```

* **Para visualizar as telas comparativas no terminal:**
  ```bash
  python print_dados_brutos.py
  python print_dados_transformados.py
  ```
