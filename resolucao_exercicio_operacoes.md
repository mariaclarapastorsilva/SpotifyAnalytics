# Trabalho Banco de Dados - Parte 3: Operações e Conhecimentos Gerados

**Disciplina:** Banco de Dados 2  
**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas  
**Instituição:** Instituto Federal de São Paulo (IFSP) – Câmpus Jacareí  
**Professor:** Profº Raul E. S. Castanhari  
**Integrantes:** Camila R. Ribeiro, Helena Vieira e Maria Clara Pastor  
**Tema:** BDD2_18 - Engenharia de Dados: Execução de Operações para Obtenção de Novos Conhecimentos (Slide 48)  

---

## 0. Repositório dos Dados e Carga para as Operações

| Conjunto | Repositório escolhido | Origem dos dados | Justificativa |
| :--- | :--- | :--- | :--- |
| **Conjunto 2** (dados transformados, 2.500 faixas) | **SQLite**, tabela `spotify_transformed_streams` no arquivo `spotify_analytics.db` | Gravada pelo `transformacao_dados.py` (Parte 2) | Banco relacional que já guarda os dados da Parte 1. Não precisa de servidor e é adequado às operações de agregação pedidas (`SUM`, `AVG`, `COUNT`, `GROUP BY artista`). |
| **Conjunto 1** (Top 100, 100 documentos) | **MongoDB**, banco `spotify_nosql`, coleção `top100_songs` | Carregada pelo `extracao_dados.py` (Parte 1) | Mantém os documentos com subdocumentos (`artist`, `audio_features`) usados nos filtros acústicos. Se o servidor não estiver ativo, o script usa a cópia `spotify_top100_documents.json` (mesmos documentos) e avisa no terminal. |

O script `analise_conhecimentos.py` carrega o Conjunto 2 com `pandas.read_sql("SELECT * FROM spotify_transformed_streams", conn)` e o Conjunto 1 com `find()` na coleção do MongoDB. Os documentos são achatados com `pandas.json_normalize` e depois as operações são executadas.

---

## 1. Conhecimentos Gerados a partir do Conjunto 1 (Características de Áudio)

### 1.1. Avaliação de Dançabilidade (> 0.70) e Energia (> 0.65) no Topo Histórico
* **Resultado Obtido:** Apenas **18 das 100 músicas** (18%) mais ouvidas da história do Spotify possuem simultaneamente alta dançabilidade e alta energia. No Top 20 absoluto, apenas 1 música atende a esse critério (*"Señorita"* de Shawn Mendes & Camila Cabello, posição #11, dançabilidade 0,75 e energia 0,74).
* **Posição Média:** As músicas com alta dançabilidade e energia têm posição média de **#58.0** no ranking (pior que a média geral de #50.5).
* **Conclusão:** Músicas muito dançantes e aceleradas não garantem o topo histórico global. Os maiores sucessos de longo prazo (como *"Blinding Lights"*, *"Shape of You"* e *"Someone You Loved"*) são músicas com andamento equilibrado e forte presença melódica/vocal.

---

### 1.2. Destaque por Países e Gêneros Musicais
* **Países Dominantes:**
  1. **Estados Unidos:** 52 músicas (52%)
  2. **Reino Unido:** 18 músicas (18%)
  3. **Canadá:** 8 músicas (8%)
  4. **Austrália:** 5 músicas (5%)
  5. **Coreia do Sul:** 3 músicas (3%)
  * *Observação:* Países de língua inglesa concentram **83%** de todas as faixas do Top 100 histórico.
* **Gêneros em Destaque:**
  1. **Pop:** 17 músicas
  2. **Indie Pop:** 12 músicas
  3. **Alt Rock:** 7 músicas
  4. **Hip-Hop:** 7 músicas
  5. **Synth-Pop:** 6 músicas

---

### 1.3. Linha do Tempo (Músicas Recentes vs. Clássicos Anteriores a 2015)
* **Resultado:** **80%** das faixas do Top 100 foram lançadas a partir de 2015, e apenas **20%** foram lançadas antes desse ano.
* **Média Temporal:** O ano médio de lançamento de uma faixa no Top 100 é **2016.8**.
* **Música Mais Antiga:** *"Running Up That Hill"* de Kate Bush (lançada em **1985**), impulsionada pela cultura pop recente (série *Stranger Things*).
* **Conclusão:** O consumo de streaming é amplamente dominado por faixas contemporâneas impulsionadas por algoritmos e playlists digitais.

---

## 2. Conhecimentos Gerados a partir do Conjunto 2 (Volume e Desempenho Diário)

### 2.1. Média Diária de Streams e Retenção Contínua
* **Média Diária Geral:** Entre as 2.500 faixas analisadas, a média diária de reprodução é de **504.063 streams/dia**.
* **Faixas com Audiência Diária Milionária:** Exatamente **245 faixas** superam 1 milhão de reproduções todos os dias ($\ge 1.000.000$).
* **Top 3 Músicas Mais Ouvidas por Dia Atualmente:**
  1. *Jimin – "Who":* **7.553.534** streams/dia
  2. *Billie Eilish – "BIRDS OF A FEATHER":* **7.194.182** streams/dia
  3. *Teddy Swims – "Lose Control":* **7.082.537** streams/dia

---

### 2.2. Artistas com Maior Volume Total Agregado no Ranking
Ao somar o repertório de cada artista após a desagregação da coluna `Songs & Artist`:
1. **Taylor Swift:** **39,78 bilhões** de streams (42 músicas no ranking)
2. **The Weeknd:** **38,46 bilhões** de streams (26 músicas no ranking)
3. **Bad Bunny:** **34,00 bilhões** de streams (36 músicas no ranking)
4. **Drake:** **33,07 bilhões** de streams (33 músicas no ranking)
5. **Ed Sheeran:** **32,53 bilhões** de streams (23 músicas no ranking)
* **Conclusão:** Taylor Swift e The Weeknd possuem os catálogos musicais mais valiosos e consumidos da história da plataforma.

---

### 2.3. Índice de Rotação de Catálogo (Giro Diário vs. Estagnação)
A taxa percentual de giro diário $(\text{diario} / \text{total}) \times 100$ evidenciou dois comportamentos contrastantes:
* **Faixas em Alta Aceleração (Giro Diário Acelerado):**
  * *Jimin – "Who":* giro de **1,25% ao dia** (7,55 milhões diários sobre 603 milhões acumulados).
  * *Chappell Roan – "Good Luck, Babe!":* giro de **0,73% ao dia** (5,12 milhões diários sobre 706 milhões acumulados).
  * *Billie Eilish – "BIRDS OF A FEATHER":* giro de **0,67% ao dia** (7,19 milhões diários sobre 1,07 bilhão acumulado).
* **Faixas com Grande Volume mas Consumo Diário Estagnado:**
  * Faixas com mais de 1 bilhão de reproduções acumuladas que hoje possuem giro diário quase nulo ($< 0,01\%$), como músicas sazonais de Natal fora de época (*"Rockin' Around the Christmas Tree"*, com 0,0031%/dia, e *"It's Beginning to Look a Lot like Christmas"*, de Michael Bublé, com 0,0093%/dia).
  * *Observação:* *"Shivers"* (Ed Sheeran) aparece com giro de 0% porque seu valor diário estava ausente (`NaN`) no dado bruto e foi preenchido com 0 na Parte 2. Isso reflete a imputação de nulos e não uma estagnação real de consumo.

---

## 3. Tabela Resumo dos Conhecimentos Obtidos

| Pergunta (Definida na Parte 1) | Operação Realizada | Principal Descoberta Obtida |
| :--- | :--- | :--- |
| **Dançabilidade e Energia no Topo** | Filtro booleano e média de rank | Apenas 18% têm alta dança e energia; o topo privilegia faixas melódicas e equilibradas. |
| **Países e Gêneros em Destaque** | Agrupamento por frequência (`value_counts`) | EUA (52%) e Reino Unido (18%) dominam 70% do ranking; Pop e Indie Pop lideram. |
| **Linha do Tempo (Antes de 2015)** | Percentual por ano de lançamento | 80% das faixas são de 2015 em diante; média é 2016.8; faixa mais antiga é de 1985 (Kate Bush). |
| **Média Diária e Retenção** | Média aritmética e filtro $\ge 1\text{M}$ | Média de 504 mil streams/dia; 245 faixas continuam atraindo mais de 1 milhão por dia. |
| **Volume Agregado por Artista** | `groupby('artista')['streams'].sum()` | Taylor Swift (39,78 bi) e The Weeknd (38,46 bi) são os artistas com maior volume agregado. |
| **Índice de Rotação de Catálogo** | Cálculo da taxa percentual diário/total | Músicas virais recentes giram até 1,25%/dia; faixas antigas caem para menos de 0,01%/dia. |

---

## 4. Script de Execução

Arquivo executável: `analise_conhecimentos.py`.
Como a análise lê dos bancos, as Partes 1 e 2 precisam ser executadas antes:
```bash
python extracao_dados.py         # Parte 1: carrega SQLite e MongoDB
python transformacao_dados.py    # Parte 2: grava spotify_transformed_streams
python analise_conhecimentos.py  # Parte 3: operações e conhecimentos
```
