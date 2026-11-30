"""
Mostra os documentos armazenados no MongoDB, consultando o servidor
(banco 'spotify_nosql', coleção 'top100_songs'). Usado para o print da Parte 1.

Este script NÃO lê o arquivo JSON: se o servidor não estiver ativo ou a coleção
estiver vazia, ele encerra com erro, garantindo que o print mostra o banco real.

Equivalente no mongosh:
    use spotify_nosql
    db.top100_songs.countDocuments()
    db.top100_songs.find({}, {_id: 0}).sort({rank: 1}).limit(3)
"""
import json

from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    info = client.server_info()
except Exception:
    raise SystemExit(f"ERRO: servidor MongoDB não encontrado em {MONGO_URI}. Inicie o mongod.")

col = client["spotify_nosql"]["top100_songs"]
total = col.count_documents({})
if total == 0:
    raise SystemExit("ERRO: coleção 'top100_songs' vazia. Rode extracao_dados.py com o MongoDB ativo.")

print("=" * 90)
print(f"BANCO DE DOCUMENTOS (MongoDB {info['version']}) - {MONGO_URI}")
print("=" * 90)
print("Bancos no servidor:", ", ".join(client.list_database_names()))
print("Coleções em spotify_nosql:", ", ".join(client["spotify_nosql"].list_collection_names()))

print(f"\nspotify_nosql> db.top100_songs.countDocuments()\n{total}")

print("\nspotify_nosql> db.top100_songs.find().sort({rank: 1}).limit(3)")
for doc in col.find().sort("rank", 1).limit(3):
    doc["_id"] = f"ObjectId('{doc['_id']}')"
    print(json.dumps(doc, indent=2, ensure_ascii=False))

client.close()
