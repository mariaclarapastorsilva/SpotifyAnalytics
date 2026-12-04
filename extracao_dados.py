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
