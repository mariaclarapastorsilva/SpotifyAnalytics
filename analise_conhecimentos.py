"""
Parte 3 - Execução de operações para obtenção de novos conhecimentos.

Repositórios usados (os mesmos bancos carregados nas Partes 1 e 2):
  * Conjunto 2 (dados transformados): SQLite, tabela 'spotify_transformed_streams'
    gravada por transformacao_dados.py. Escolhido por ser relacional, sem servidor
    e adequado às agregações (SUM, AVG, COUNT, GROUP BY) das perguntas 4 a 6.
  * Conjunto 1: MongoDB, banco 'spotify_nosql', coleção 'top100_songs'
    carregada por extracao_dados.py. Se o servidor não estiver ativo, usa a cópia
    'spotify_top100_documents.json' (mesmos documentos) e avisa no terminal.

Ordem de execução: extracao_dados.py -> transformacao_dados.py -> analise_conhecimentos.py
"""
import json
import os
import sqlite3
import sys

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")
CAMINHO_JSON = os.path.join(BASE_DIR, "spotify_top100_documents.json")
MONGO_URI = "mongodb://localhost:27017/"


def carregar_conjunto_1():
    """Lê os documentos do MongoDB (ou da cópia JSON) e achata em tabela."""
    documentos, origem = None, None
    try:
        from pymongo import MongoClient
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.server_info()
        documentos = list(client["spotify_nosql"]["top100_songs"].find({}, {"_id": 0}))
        origem = "MongoDB (spotify_nosql.top100_songs)"
        client.close()
    except Exception:
        pass

    if not documentos:
        with open(CAMINHO_JSON, encoding="utf-8") as f:
            documentos = json.load(f)
        origem = f"{os.path.basename(CAMINHO_JSON)} (MongoDB indisponível)"

    df = pd.json_normalize(documentos).rename(columns={
        "rank": "alltime_rank",
        "artist.name": "artist",
        "artist.country": "artist_country",
        "audio_features.danceability": "danceability",
        "audio_features.energy": "energy",
    })
    return df, origem


def carregar_conjunto_2():
    """Lê os dados transformados da tabela do SQLite."""
    if not os.path.exists(CAMINHO_DB):
        sys.exit("ERRO: 'spotify_analytics.db' não encontrado. Rode extracao_dados.py e "
                 "transformacao_dados.py antes desta análise.")
    conn = sqlite3.connect(CAMINHO_DB)
    try:
        df = pd.read_sql("SELECT * FROM spotify_transformed_streams", conn)
    except pd.errors.DatabaseError:
        sys.exit("ERRO: tabela 'spotify_transformed_streams' não existe. "
                 "Rode transformacao_dados.py antes desta análise.")
    finally:
        conn.close()
    return df, "SQLite (spotify_analytics.db / spotify_transformed_streams)"


def executar_analise():
    print("=" * 80)
    print("OPERAÇÕES ESTATÍSTICAS E GERAÇÃO DE CONHECIMENTOS (PARTE 3)")
    print("=" * 80)

    df1, origem1 = carregar_conjunto_1()
    df2, origem2 = carregar_conjunto_2()
    print(f"Conjunto 1 lido de: {origem1} | {len(df1)} documentos")
    print(f"Conjunto 2 lido de: {origem2} | {len(df2)} registros")

    print("\n--- CONJUNTO 1: ANÁLISE DE ATRIBUTOS ACÚSTICOS E SUCESSO HISTÓRICO ---")

    altos = df1[(df1['danceability'] > 0.70) & (df1['energy'] > 0.65)]
    print(f"\n1. Faixas com Alta Dançabilidade (> 0.70) e Alta Energia (> 0.65):")
    print(f"   * Total: {len(altos)} de 100 músicas ({len(altos)}%).")
    print(f"   * Posição média dessas faixas no ranking: #{altos['alltime_rank'].mean():.1f}")
    print(f"   * Posição média geral do ranking: #{df1['alltime_rank'].mean():.1f}")
    top20 = altos[altos['alltime_rank'] <= 20]
    nomes_top20 = ", ".join(top20['song_title'])
    print(f"   * Presença no Top 20: {len(top20)} faixa(s) ({nomes_top20}).")
    print("   -> Conclusão: Músicas puramente dançantes/enérgicas NÃO garantem o topo. O público histórico prefere faixas melódicas e equilibradas.")

    print(f"\n2. Destaque Geográfico e de Gêneros:")
    top_paises = df1['artist_country'].value_counts().head(5)
    print("   * Top 5 Países:")
    for pais, qtd in top_paises.items():
        print(f"     - {pais}: {qtd} músicas ({qtd}%)")
    top_generos = df1['primary_genre'].value_counts().head(5)
    print("   * Top 5 Gêneros:")
    for gen, qtd in top_generos.items():
        print(f"     - {gen}: {qtd} músicas ({qtd}%)")

    antes_2015 = len(df1[df1['release_year'] < 2015])
    pos_2015 = len(df1[df1['release_year'] >= 2015])
    print(f"\n3. Linha do Tempo dos Maiores Sucessos:")
    print(f"   * Lançadas a partir de 2015: {pos_2015} faixas ({pos_2015}%)")
    print(f"   * Lançadas antes de 2015: {antes_2015} faixas ({antes_2015}%)")
    print(f"   * Ano médio de lançamento: {df1['release_year'].mean():.1f}")
    mais_antiga = df1.sort_values('release_year').iloc[0]
    print(f"   * Música mais antiga no Top 100: '{mais_antiga['song_title']}' ({mais_antiga['artist']}, {mais_antiga['release_year']}).")

    print("\n--- CONJUNTO 2: ANÁLISE DE AUDIÊNCIA DIÁRIA, CATÁLOGO E LONGEVIDADE ---")

    media_diaria = df2['streams_diarios'].mean()
    milhao_dia = df2[df2['streams_diarios'] >= 1_000_000]
    print(f"\n1. Média Diária de Streams e Longevidade:")
    print(f"   * Média geral diária entre as {len(df2):,} faixas: {media_diaria:,.0f} streams/dia.")
    print(f"   * Faixas de Alta Rotação (>= 1 Milhão/dia): {len(milhao_dia)} músicas.")
    print("   * Top 3 faixas com maior consumo diário:")
    for _, r in df2.sort_values('streams_diarios', ascending=False).head(3).iterrows():
        print(f"     - {r['artista']} - '{r['titulo_musica']}': {int(r['streams_diarios']):,} streams/dia (Total: {int(r['streams_totais']):,})")

    print(f"\n2. Artistas com Maior Volume Total Agregado no Ranking:")
    top_art = df2.groupby('artista')['streams_totais'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(5)
    for art, row in top_art.iterrows():
        print(f"   * {art}: {row['sum']:,.0f} streams totais somando {row['count']} faixas.")

    print(f"\n3. Índice de Rotação de Catálogo (Giro Diário):")
    alta_rot = df2[df2['streams_totais'] >= 500_000_000].sort_values('taxa_giro_diario_pct', ascending=False).head(3)
    print("   * Faixas em Alta Aceleração (Maior % de giro diário sobre o acumulado):")
    for _, r in alta_rot.iterrows():
        print(f"     - {r['artista']} - '{r['titulo_musica']}': giro de {r['taxa_giro_diario_pct']:.4f}%/dia (Diário: {int(r['streams_diarios']):,})")

    estagnadas = df2[df2['streams_totais'] >= 1_000_000_000].sort_values('taxa_giro_diario_pct', ascending=True).head(3)
    print("   * Faixas com Grande Volume Histórico mas Estagnadas no Consumo Diário:")
    for _, r in estagnadas.iterrows():
        print(f"     - {r['artista']} - '{r['titulo_musica']}': giro de {r['taxa_giro_diario_pct']:.4f}%/dia (Diário: {int(r['streams_diarios']):,})")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    executar_analise()
