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

| Critério | Banco 1: NoSQL Documentos (MongoDB) | Banco 2: Relacional SQL (SQLite) |
| :--- | :--- | :--- |
| **Tipo de Banco** | **Orientado a Documentos (NoSQL)** | **Relacional (RDBMS / SQL ANSI)** |
| **Conjunto Atribuído** | Conjunto 1 (`spotify_alltime_top100_songs.csv`) | Conjunto 2 (`spotify_data.csv` - 2.500 linhas) |
| **Justificativa da Escolha** | O conjunto possui múltiplas métricas de áudio complexas. O MongoDB permite armazenar essas informações em **subdocumentos aninhados** (`audio_features: {bpm, energy, danceability}`), com esquema flexível. | O conjunto é estritamente tabular e numérico. Bancos relacionais são adequados para cálculos agregados (`SUM`, `AVG`, `COUNT`) e ordenação por volume. |
| **Linguagem / Interface** | MQL (MongoDB Query Language) / BSON / JSON | SQL ANSI (`SELECT`, `GROUP BY`, `ORDER BY`) |

---

## 4. Extração dos conjuntos de dados para os bancos (Pipeline ETL)

O pipeline implementa o modelo **em lote (*batch*)** e abordagem **pull** (conforme visto nos slides 20 e 21).

O script `extracao_dados.py` faz as duas cargas: o Conjunto 2 vai para a tabela `spotify_daily_streams` no SQLite (artista e música separados no último `" - "`) e o Conjunto 1 vai para a coleção `spotify_nosql.top100_songs` no MongoDB, com uma cópia em `spotify_top100_documents.json`.

```python
import csv
import json
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")
CAMINHO_CONJUNTO_1 = os.path.join(BASE_DIR, "dataset_1", "spotify_alltime_top100_songs.csv")
CAMINHO_CONJUNTO_2 = os.path.join(BASE_DIR, "dataset_2", "spotify_data.csv")
CAMINHO_JSON = os.path.join(BASE_DIR, "spotify_top100_documents.json")

MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB = "spotify_nosql"
MONGO_COLECAO = "top100_songs"


def etl_relacional_sqlite():
    print("--- [1/2] Iniciando ETL para Banco Relacional (SQLite) ---")
    conn = sqlite3.connect(CAMINHO_DB)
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

    inserted = 0
    with open(CAMINHO_CONJUNTO_2, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_title = row.get("Songs & Artist", "")
            # separa no último " - " (há artista que contém " - " no nome)
            if " - " in raw_title:
                artist, song = raw_title.rsplit(" - ", 1)
            elif raw_title.endswith(" -"):
                artist, song = raw_title[:-2], "Faixa Sem Título"
            else:
                artist, song = "Desconhecido", raw_title

            streams_raw = row.get("Streams", "0").strip().replace(",", "")
            daily_raw = row.get("Daily", "0").strip().replace(",", "")

            try:
                total_streams = int(float(streams_raw)) if streams_raw else 0
            except ValueError:
                total_streams = 0

            try:
                daily_streams = int(float(daily_raw)) if daily_raw else 0
            except ValueError:
                daily_streams = 0

            cursor.execute("""
                INSERT INTO spotify_daily_streams (artist, song_title, total_streams, daily_streams)
                VALUES (?, ?, ?, ?)
            """, (artist.strip(), song.strip(), total_streams, daily_streams))
            inserted += 1

    conn.commit()
    print(f"-> Sucesso! {inserted} registros carregados na tabela 'spotify_daily_streams' "
          f"({os.path.basename(CAMINHO_DB)}).")

    cursor.execute("""
        SELECT artist, song_title, total_streams, daily_streams
        FROM spotify_daily_streams
        ORDER BY total_streams DESC
        LIMIT 3;
    """)
    print("-> Top 3 músicas com maior volume total de streams (Relacional):")
    for r in cursor.fetchall():
        print(f"   * {r[0]} - '{r[1]}' | Total: {r[2]:,} | Diário: {r[3]:,}")

    conn.close()


def etl_documentos_mongodb():
    print("\n--- [2/2] Iniciando ETL para Banco de Documentos (MongoDB) ---")
    documents = []
    with open(CAMINHO_CONJUNTO_1, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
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

    # Cópia em JSON (mesmo formato dos documentos), útil para mongoimport / Compass
    with open(CAMINHO_JSON, "w", encoding="utf-8") as out:
        json.dump(documents, out, indent=2, ensure_ascii=False)
    print(f"-> {len(documents)} documentos gerados (cópia em '{os.path.basename(CAMINHO_JSON)}').")

    try:
        from pymongo import MongoClient
    except ImportError:
        print("-> ERRO: biblioteca 'pymongo' não instalada (pip install pymongo).")
        print("   Os documentos NÃO foram carregados no MongoDB.")
        return

    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.server_info()
    except Exception:
        print(f"-> ERRO: servidor MongoDB não encontrado em {MONGO_URI}.")
        print("   Os documentos NÃO foram carregados no MongoDB. Inicie o serviço (mongod)")
        print("   e rode este script novamente, ou importe o JSON manualmente com:")
        print(f"   mongoimport --db {MONGO_DB} --collection {MONGO_COLECAO} --jsonArray "
              f"--drop --file {os.path.basename(CAMINHO_JSON)}")
        return

    col = client[MONGO_DB][MONGO_COLECAO]
    col.drop()
    col.insert_many([dict(d) for d in documents])
    total = col.count_documents({})
    print(f"-> Sucesso! {total} documentos inseridos no MongoDB "
          f"(banco '{MONGO_DB}', coleção '{MONGO_COLECAO}').")
    client.close()


if __name__ == "__main__":
    etl_relacional_sqlite()
    etl_documentos_mongodb()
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
