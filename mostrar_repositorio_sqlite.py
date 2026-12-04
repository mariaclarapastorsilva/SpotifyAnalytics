"""
Evidência da Parte 3: porção significativa dos dados transformados já carregados
no repositório final relacional (tabela 'spotify_transformed_streams').
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")

if not os.path.exists(CAMINHO_DB):
    raise SystemExit("ERRO: spotify_analytics.db não encontrado. Rode extracao_dados.py e transformacao_dados.py antes.")

conn = sqlite3.connect(CAMINHO_DB)
cur = conn.cursor()

print("REPOSITÓRIO FINAL (SQLite) - spotify_analytics.db / spotify_transformed_streams")
cur.execute("SELECT COUNT(*) FROM spotify_transformed_streams;")
print("\nsqlite> SELECT COUNT(*) FROM spotify_transformed_streams;")
print(cur.fetchone()[0])

print("\nsqlite> SELECT * FROM spotify_transformed_streams LIMIT 30;")
cur.execute("SELECT * FROM spotify_transformed_streams LIMIT 30;")
print(f"{'artista':<18} | {'titulo_musica':<26} | {'streams_totais':>14} | {'diarios':>10} | "
      f"{'giro_%':>7} | {'bilhoes':>7} | classificacao_catalogo")
print("-" * 118)
for r in cur.fetchall():
    print(f"{r[0][:18]:<18} | {r[1][:26]:<26} | {r[2]:>14,} | {r[3]:>10,} | {r[4]:>7.4f} | {r[5]:>7.3f} | {r[6]}")

conn.close()
