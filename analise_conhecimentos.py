"""
Parte 3 - Execução de operações para obtenção de novos conhecimentos.

Repositórios usados:
  * Conjunto 2 (dados transformados): SQLite, tabela 'spotify_transformed_streams'
    gravada por transformacao_dados.py.
  * Conjunto 1: MongoDB, banco 'spotify_nosql', coleção 'top100_songs'
    carregada por extracao_dados.py. Se o servidor não estiver ativo, usa a cópia
    'spotify_top100_documents.json' (mesmos documentos) e avisa no terminal.

Método: estatística descritiva (filtros, contagens, médias, medianas, somas por
grupo e uma razão percentual) com Pandas. Não foram usados testes de hipótese
nem modelos de inteligência artificial.

Ordem de execução: extracao_dados.py -> transformacao_dados.py -> analise_conhecimentos.py
A saída também é gravada em 'resultados_analise.txt'.
"""
import json
import os
import sqlite3
import sys

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")
CAMINHO_JSON = os.path.join(BASE_DIR, "spotify_top100_documents.json")
CAMINHO_RESULTADOS = os.path.join(BASE_DIR, "resultados_analise.txt")
MONGO_URI = "mongodb://localhost:27017/"

# Parâmetros das análises
LIMITE_DANCA = 0.70
LIMITE_ENERGIA = 0.65
ANO_CORTE = 2015
LIMITE_DIARIO = 1_000_000
LIMITE_TOTAL_ESTAGNADAS = 1_000_000_000
LIMITE_GIRO_BAIXO = 0.01  # % ao dia

# Valores de 'artist_country' formados apenas por países de língua inglesa predominante
PAISES_ANGLOFONOS = ["USA", "UK", "Canada", "Australia", "New Zealand", "Ireland",
                     "USA/UK", "NZ/USA"]

_linhas = []


def exibir(texto=""):
    """Imprime no terminal e guarda a linha para o arquivo de resultados."""
    print(texto)
    _linhas.append(texto)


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
        "audio_features.bpm": "bpm",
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


def analisar_conjunto_1(df):
    exibir("\n--- CONJUNTO 1: TOP 100 HISTÓRICO ---")

    filtro = (df["danceability"] > LIMITE_DANCA) & (df["energy"] > LIMITE_ENERGIA)
    altos, demais = df[filtro], df[~filtro]
    exibir(f"\n1. Dançabilidade > {LIMITE_DANCA} e energia > {LIMITE_ENERGIA}")
    exibir(f"   * Músicas que atendem aos dois cortes: {len(altos)} de {len(df)}")
    exibir(f"   * Posição média: #{altos['alltime_rank'].mean():.1f} | demais: "
           f"#{demais['alltime_rank'].mean():.1f} | geral: #{df['alltime_rank'].mean():.1f}")
    exibir(f"   * Posição mediana: #{altos['alltime_rank'].median():.1f}")
    for k in (10, 20, 50):
        n = int((altos["alltime_rank"] <= k).sum())
        exibir(f"   * No Top {k}: {n} ({n / k:.0%} do Top {k}; no Top 100 são {len(altos)}%)")
    exibir("   * No Top 20: " + ", ".join(altos[altos["alltime_rank"] <= 20]["song_title"]))
    exibir(f"   * BPM mediano do Top 100: {df['bpm'].median():.0f}")

    exibir("\n2. Países e gêneros")
    for pais, qtd in df["artist_country"].value_counts().head(5).items():
        exibir(f"   * País {pais}: {qtd}")
    anglofonos = int(df["artist_country"].isin(PAISES_ANGLOFONOS).sum())
    exibir(f"   * Somente países de língua inglesa: {anglofonos} de {len(df)}")
    for genero, qtd in df["primary_genre"].value_counts().head(5).items():
        exibir(f"   * Gênero {genero}: {qtd}")
    com_pop = int(df["primary_genre"].str.contains("pop", case=False).sum())
    exibir(f"   * Músicas com 'pop' no rótulo de gênero (inclui Electropop): {com_pop}")

    antes = int((df["release_year"] < ANO_CORTE).sum())
    antiga = df.sort_values("release_year").iloc[0]
    exibir(f"\n3. Ano de lançamento (corte: {ANO_CORTE})")
    exibir(f"   * A partir de {ANO_CORTE}: {len(df) - antes} | antes: {antes}")
    exibir(f"   * Ano médio: {df['release_year'].mean():.1f} | mediano: {df['release_year'].median():.1f}")
    exibir(f"   * Mais antiga: '{antiga['song_title']}' ({antiga['artist']}, {antiga['release_year']})")


def linha_giro(r):
    return (f"     - {r['artista']} - '{r['titulo_musica']}': {r['taxa_giro_diario_pct']:.4f}%/dia "
            f"(diário {int(r['streams_diarios']):,}; total {int(r['streams_totais']):,})")


def analisar_conjunto_2(df):
    exibir("\n--- CONJUNTO 2: STREAMS TOTAIS E DIÁRIOS ---")
    exibir(f"   * Menor total de streams na base: {int(df['streams_totais'].min()):,}")

    exibir("\n4. Streams diários")
    exibir(f"   * Média: {df['streams_diarios'].mean():,.0f} | mediana: {df['streams_diarios'].median():,.0f}")
    exibir(f"   * Faixas com {LIMITE_DIARIO:,} ou mais por dia: {int((df['streams_diarios'] >= LIMITE_DIARIO).sum())}")
    for _, r in df.sort_values("streams_diarios", ascending=False).head(3).iterrows():
        exibir(f"     - {r['artista']} - '{r['titulo_musica']}': {int(r['streams_diarios']):,}")

    exibir("\n5. Artistas com maior total acumulado (soma por artista)")
    top = df.groupby("artista")["streams_totais"].agg(["sum", "count"]).sort_values("sum", ascending=False).head(5)
    for artista, r in top.iterrows():
        exibir(f"   * {artista}: {int(r['sum']):,} streams em {int(r['count'])} faixas")

    exibir("\n6. Giro diário (streams diários / streams totais x 100)")
    exibir(f"   * Giro mediano: {df['taxa_giro_diario_pct'].median():.4f}%/dia")
    exibir("   * Maiores giros:")
    for _, r in df.sort_values("taxa_giro_diario_pct", ascending=False).head(3).iterrows():
        exibir(linha_giro(r))

    # Faixas com diário = 0 vieram de valor ausente e ficam fora desta comparação
    grandes = df[(df["streams_totais"] >= LIMITE_TOTAL_ESTAGNADAS) & (df["streams_diarios"] > 0)]
    baixos = grandes[grandes["taxa_giro_diario_pct"] < LIMITE_GIRO_BAIXO].sort_values("taxa_giro_diario_pct")
    exibir(f"   * Faixas com 1 bilhão ou mais e giro abaixo de {LIMITE_GIRO_BAIXO}%/dia: {len(baixos)}")
    for _, r in baixos.iterrows():
        exibir(linha_giro(r))
    exibir(f"   * Faixas fora da comparação por diário ausente: {int((df['streams_diarios'] == 0).sum())}")

    exibir("\n   Classificação por regras (heurística definida na Parte 2):")
    for classe, qtd in df["classificacao_catalogo"].value_counts().items():
        exibir(f"   * {classe}: {qtd}")


def executar_analise():
    exibir("=" * 80)
    exibir("OPERAÇÕES E GERAÇÃO DE CONHECIMENTOS (PARTE 3)")
    exibir("=" * 80)

    df1, origem1 = carregar_conjunto_1()
    df2, origem2 = carregar_conjunto_2()
    exibir(f"Conjunto 1 lido de: {origem1} | {len(df1)} documentos")
    exibir(f"Conjunto 2 lido de: {origem2} | {len(df2)} registros")

    analisar_conjunto_1(df1)
    analisar_conjunto_2(df2)
    exibir("\n" + "=" * 80)

    with open(CAMINHO_RESULTADOS, "w", encoding="utf-8") as f:
        f.write("\n".join(_linhas) + "\n")


if __name__ == "__main__":
    executar_analise()
