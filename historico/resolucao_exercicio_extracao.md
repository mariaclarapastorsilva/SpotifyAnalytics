# Resolução do Trabalho - Engenharia de Dados: Extração (ETL)
**Disciplina:** Banco de Dados 2  
**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas  
**Instituição:** IFSP - Câmpus Jacareí  
**Tema:** BDD2_16 - Engenharia de Dados: Extração (Slide 23)

---

## 1. Escolha de dois conjuntos de dados a serem extraídos
Utilizamos os conjuntos de dados reais fornecidos da plataforma **Kaggle** sobre streaming musical no **Spotify**:

1. **Conjunto 1 (Qualitativo / Características Musicais):** `spotify_alltime_top100_songs.csv`
   * **Origem:** Kaggle (Spotify Most Streamed Songs of All Time).
   * **Estrutura:** 100 registros e 14 colunas.
   * **Campos principais:** `alltime_rank`, `song_title`, `artist`, `total_streams_billions`, `primary_genre`, `bpm`, `release_year`, `artist_country`, `explicit`, `danceability`, `energy`, `valence`, `acousticness`.
   * **Natureza dos dados:** Dados com rica variedade de métricas acústicas e atributos que descrevem o perfil sonoro das faixas mais executadas da história.

2. **Conjunto 2 (Quantitativo / Desempenho e Volume Diário):** `spotify_data.csv`
   * **Origem:** Kaggle (Spotify Top Streamed Tracks Dataset).
   * **Estrutura:** 2.500 registros de faixas.
   * **Campos principais:** `Songs & Artist` (string composta), `Streams` (volume acumulado), `Daily` (volume diário de reproduções).
   * **Natureza dos dados:** Dados massivos homogêneos focados em volume de streaming e consumo recorrente.

---

## 2. Definição de quais informações e conhecimentos gerar

### A) A partir do Conjunto 1 (Características de Áudio - NoSQL):
* **Padrão Acústico do Sucesso:** Avaliar se faixas com alta dançabilidade ($> 0.70$) e alta energia ($> 0.65$) têm maior probabilidade de atingir o topo histórico global.
* **Distribuição Geográfica e de Gênero:** Identificar quais países e gêneros mais se destacam entre os 100 maiores sucessos de todos os tempos.
* **Preservação Temporal:** Mapear se o público prefere músicas mais recentes ou se há grande presença de clássicos lançados antes de 2015.

### B) A partir do Conjunto 2 (Volume e Desempenho Diário - Relacional):
* **Longevidade vs. Pico Efêmero:** Identificar quais músicas continuam mantendo mais de 1 milhão de reproduções diárias (`daily_streams > 1.000.000`) mesmo anos após o lançamento.
* **Volume Acumulado por Artista:** Calcular a soma total de streams consolidados por artista a partir da desagregação da coluna `Songs & Artist`.
* **Identificação de Tendências:** Comparar o ranking de volume histórico contra o ranking de reprodução diária atual para detectar quais faixas estão em ascensão e quais estão desacelerando.

---

## 3. Escolha de dois bancos de dados de tipos diferentes

| Critério | Banco 1: NoSQL Documentos (MongoDB) | Banco 2: Relacional SQL (SQLite / MySQL) |
| :--- | :--- | :--- |
| **Tipo de Banco** | **Orientado a Documentos (NoSQL)** | **Relacional (RDBMS / SQL ANSI)** |
| **Conjunto Atribuído** | Conjunto 1 (`spotify_alltime_top100_songs.csv`) | Conjunto 2 (`spotify_data.csv` - 2.500 linhas) |
| **Justificativa da Escolha** | O conjunto possui múltiplas métricas de áudio complexas. O MongoDB permite armazenar essas informações em **subdocumentos aninhados** (`audio_features: {bpm, energy, danceability}`), oferecendo esquema flexível e direto para APIs. | O conjunto é estritamente tabular e numérico. Bancos relacionais são otimizados para cálculos agregados em lote (`SUM`, `AVG`, `COUNT`) e indexação numérica B-Tree para ordenações rápidas. |
| **Linguagem / Interface** | MQL (MongoDB Query Language) / BSON / JSON | SQL ANSI (`SELECT`, `GROUP BY`, `ORDER BY`) |

---

## 4. Extração dos conjuntos de dados para os bancos (Pipeline ETL)

O pipeline implementa o modelo **em lote (*batch*)** e abordagem **pull** (conforme visto nos slides 20 e 21).

### A) Código ETL para Banco Relacional (SQLite) - Conjunto 2
```python
import csv
import sqlite3

# 1. Conexão e DDL da Tabela Relacional
conn = sqlite3.connect("spotify_analytics.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS spotify_daily_streams;")
cursor.execute("""
    CREATE TABLE spotify_daily_streams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        artist TEXT NOT NULL,
        song_title TEXT NOT NULL,
        total_streams INTEGER NOT NULL,
        daily_streams INTEGER NOT NULL
    );
""")

# 2. Extração (Extract) e Transformação (Transform)
with open("dataset_2/spotify_data.csv", mode="r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        raw_title = row.get("Songs & Artist", "")
        if " - " in raw_title:
            artist, song = raw_title.split(" - ", 1)
        else:
            artist, song = "Desconhecido", raw_title
            
        streams = int(row.get("Streams", "0").replace(",", "").strip() or 0)
        daily = int(row.get("Daily", "0").replace(",", "").strip() or 0)
        
        # 3. Carga (Load)
        cursor.execute("""
            INSERT INTO spotify_daily_streams (artist, song_title, total_streams, daily_streams)
            VALUES (?, ?, ?, ?)
        """, (artist.strip(), song.strip(), streams, daily))

conn.commit()
conn.close()
print("Sucesso: 2.500 registros extraídos e carregados no banco relacional!")
```

### B) Código ETL para Banco de Documentos (MongoDB) - Conjunto 1
```python
import csv
import json

documents = []
with open("dataset_1/spotify_alltime_top100_songs.csv", mode="r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        # Transformação para documento aninhado BSON/JSON
        doc = {
            "rank": int(row["alltime_rank"]),
            "song_title": row["song_title"],
            "artist": {
                "name": row["artist"],
                "country": row["artist_country"]
            },
            "release_year": int(row["release_year"]),
            "primary_genre": row["primary_genre"],
            "is_explicit": row["explicit"].lower() == "true",
            "streams_billions": float(row["total_streams_billions"]),
            "audio_features": {
                "bpm": int(row["bpm"]),
                "danceability": float(row["danceability"]),
                "energy": float(row["energy"]),
                "valence": float(row["valence"]),
                "acousticness": float(row["acousticness"])
            }
        }
        documents.append(doc)

# Exportação JSON estruturado
with open("spotify_top100_documents.json", "w", encoding="utf-8") as out:
    json.dump(documents, out, indent=2, ensure_ascii=False)

# Carga direta no MongoDB
try:
    from pymongo import MongoClient
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = client["spotify_nosql"]
    db["top100_songs"].drop()
    db["top100_songs"].insert_many(documents)
    print("Sucesso: 100 documentos carregados no MongoDB!")
except Exception:
    print("Documentos exportados em 'spotify_top100_documents.json' prontos para carga!")
```

---

## 5. Validação dos Dados Após a Carga

### Consulta no Banco Relacional (Top 5 Artistas com Maior Volume Total):
```sql
SELECT artist, COUNT(*) AS total_faixas, SUM(total_streams) AS streams_totais
FROM spotify_daily_streams
GROUP BY artist
ORDER BY streams_totais DESC
LIMIT 5;
```

### Consulta no Banco de Documentos (Filtragem por Características de Áudio no MongoDB):
```javascript
// No MongoDB Shell (mongosh):
db.top100_songs.find(
    { 
        "audio_features.danceability": { $gte: 0.80 }, 
        "audio_features.energy": { $gte: 0.70 } 
    },
    { song_title: 1, "artist.name": 1, "audio_features": 1, _id: 0 }
).sort({ streams_billions: -1 });
```

---

## 6. Evidência dos Dados Armazenados em Cada Banco

Os prints devem mostrar os dados **dentro de cada banco**, consultados pela ferramenta do próprio banco. Uma saída de script que lê um CSV ou JSON não serve como evidência.

### Banco Relacional (SQLite)
No **DB Browser for SQLite**, abrir `spotify_analytics.db` e ir na aba *Navegar Dados*, tabela `spotify_daily_streams`. Pelo terminal:
```bash
sqlite3 spotify_analytics.db
.headers on
.mode column
SELECT COUNT(*) FROM spotify_daily_streams;
SELECT * FROM spotify_daily_streams LIMIT 10;
```
Alternativa em Python: `python mostrar_banco_relacional.py`, que faz as mesmas consultas SQL direto no arquivo do banco.

### Banco de Documentos (MongoDB)
Com o serviço `mongod` ativo e o `extracao_dados.py` executado (a mensagem esperada é *"100 documentos inseridos no MongoDB"*), abrir o **MongoDB Compass** em `mongodb://localhost:27017` e ir em `spotify_nosql` > `top100_songs`. Pelo terminal:
```javascript
mongosh
use spotify_nosql
db.top100_songs.countDocuments()
db.top100_songs.find({}, {_id: 0}).sort({rank: 1}).limit(3)
```
Alternativa em Python: `python mostrar_banco_mongodb.py`. O script consulta o servidor e encerra com erro se ele não estiver ativo, ou seja, nunca lê o JSON.

### Prints obtidos

**SQLite (sqlite3):**

![Dados no SQLite](print_banco_sqlite.png)

**MongoDB (mongosh):**

![Dados no MongoDB](print_banco_mongodb.png)
