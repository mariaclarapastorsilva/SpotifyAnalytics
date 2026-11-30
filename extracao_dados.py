import csv
import json
import sqlite3
import os

def etl_relacional_sqlite():
    print("--- [1/2] Iniciando ETL para Banco Relacional (SQLite) ---")
    db_path = "spotify_analytics.db"
    if os.path.exists("tarefa bdd 2/spotify_analytics.db"):
        db_path = "tarefa bdd 2/spotify_analytics.db"
        
    csv_file = os.path.join("dataset_2", "spotify_data.csv")
    if not os.path.exists(csv_file):
        csv_file = os.path.join("tarefa bdd 2", "dataset_2", "spotify_data.csv")
    
    conn = sqlite3.connect(db_path)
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
    with open(csv_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_title = row.get("Songs & Artist", "")
            if " - " in raw_title:
                artist, song = raw_title.split(" - ", 1)
            else:
                artist, song = "Desconhecido", raw_title
                
            streams_raw = row.get("Streams", "0").strip().replace(",", "")
            daily_raw = row.get("Daily", "0").strip().replace(",", "")
            
            try:
                total_streams = int(streams_raw) if streams_raw else 0
            except ValueError:
                total_streams = 0
                
            try:
                daily_streams = int(daily_raw) if daily_raw else 0
            except ValueError:
                daily_streams = 0
                
            cursor.execute("""
                INSERT INTO spotify_daily_streams (artist, song_title, total_streams, daily_streams)
                VALUES (?, ?, ?, ?)
            """, (artist.strip(), song.strip(), total_streams, daily_streams))
            inserted += 1
            
    conn.commit()
    print(f"-> Sucesso! {inserted} registros carregados na tabela 'spotify_daily_streams' ({db_path}).")
    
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
    print("\n--- [2/2] Iniciando ETL para Banco de Documentos (MongoDB / JSON) ---")
    csv_file = os.path.join("dataset_1", "spotify_alltime_top100_songs.csv")
    if not os.path.exists(csv_file):
        csv_file = os.path.join("tarefa bdd 2", "dataset_1", "spotify_alltime_top100_songs.csv")
    json_output = "spotify_top100_documents.json"
    if os.path.exists("tarefa bdd 2"):
        json_output = os.path.join("tarefa bdd 2", "spotify_top100_documents.json")
    
    documents = []
    with open(csv_file, mode="r", encoding="utf-8") as f:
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
            
    with open(json_output, "w", encoding="utf-8") as out:
        json.dump(documents, out, indent=2, ensure_ascii=False)
        
    print(f"-> Sucesso! {len(documents)} documentos semiestruturados gerados em '{json_output}'.")
    
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        client.server_info()
        db = client["spotify_nosql"]
        col = db["top100_songs"]
        col.drop()
        col.insert_many(documents)
        print("-> Inserido diretamente no servidor MongoDB local (banco 'spotify_nosql', coleção 'top100_songs')!")
    except Exception:
        print("-> Servidor MongoDB local não detectado ativo na porta 27017.")
        print(f"   Os documentos estão 100% prontos no formato BSON/JSON em '{json_output}', prontos para importação!")

if __name__ == "__main__":
    etl_relacional_sqlite()
    etl_documentos_mongodb()
