"""
Mostra os dados armazenados no banco relacional (SQLite), consultando o
arquivo spotify_analytics.db diretamente com SQL. Usado para o print da Parte 1.

Equivalente no terminal (sqlite3):
    sqlite3 spotify_analytics.db
    .headers on
    .mode column
    SELECT COUNT(*) FROM spotify_daily_streams;
    SELECT * FROM spotify_daily_streams LIMIT 10;
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")

if not os.path.exists(CAMINHO_DB):
    raise SystemExit("ERRO: spotify_analytics.db não encontrado. Rode extracao_dados.py antes.")

conn = sqlite3.connect(CAMINHO_DB)
cur = conn.cursor()

print("=" * 100)
print("BANCO RELACIONAL (SQLite) - arquivo: spotify_analytics.db")
print("=" * 100)

cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
print("Tabelas:", ", ".join(r[0] for r in cur.fetchall()))

cur.execute("SELECT sql FROM sqlite_master WHERE name='spotify_daily_streams';")
print("\nEstrutura da tabela:")
print(cur.fetchone()[0].strip())

cur.execute("SELECT COUNT(*) FROM spotify_daily_streams;")
print(f"\nsqlite> SELECT COUNT(*) FROM spotify_daily_streams;\n{cur.fetchone()[0]}")

print("\nsqlite> SELECT * FROM spotify_daily_streams LIMIT 10;")
cur.execute("SELECT * FROM spotify_daily_streams LIMIT 10;")
print(f"{'id':<4} | {'artist':<20} | {'song_title':<32} | {'total_streams':>14} | {'daily_streams':>13}")
print("-" * 95)
for r in cur.fetchall():
    print(f"{r[0]:<4} | {r[1][:20]:<20} | {r[2][:32]:<32} | {r[3]:>14,} | {r[4]:>13,}")

conn.close()
