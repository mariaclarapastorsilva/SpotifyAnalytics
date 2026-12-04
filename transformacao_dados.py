import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BRUTO = os.path.join(BASE_DIR, "dataset_2", "spotify_data.csv")
CAMINHO_CSV_TRANSFORMADO = os.path.join(BASE_DIR, "spotify_data_transformed.csv")
CAMINHO_DB = os.path.join(BASE_DIR, "spotify_analytics.db")


def classificar_faixa(row):
    total = row["streams_totais"]
    diario = row["streams_diarios"]
    if total >= 3_000_000_000 and diario >= 1_000_000:
        return "Mega Hit Histórico"
    elif diario >= 1_000_000:
        return "Alta Rotação Contemporânea"
    elif diario >= 300_000:
        return "Catálogo Estável"
    else:
        return "Reprodução Residual"


def executar_transformacao():
    print("=" * 80)
    print("PIPELINE DE TRANSFORMAÇÃO DE DADOS (ETL - PARTE 2)")
    print("Ferramenta: Python 3 com biblioteca Pandas")
    print("=" * 80)

    print(f"\n[1] Lendo arquivo bruto: '{os.path.relpath(CAMINHO_BRUTO, BASE_DIR)}'...")
    df_raw = pd.read_csv(CAMINHO_BRUTO)
    print(f"    -> Registros carregados: {len(df_raw)}")
    print(f"    -> Colunas brutas: {list(df_raw.columns)}")
    print(f"    -> Valores nulos detectados em 'Daily': {df_raw['Daily'].isnull().sum()}")

    df = df_raw.copy()

    print("\n[2] Desmembrando coluna composta 'Songs & Artist'...")
    # separa no último " - " (há artista que contém " - " no nome);
    # um valor terminado em " -" é um artista sem título
    split_cols = df["Songs & Artist"].str.replace(r" -$", " - ", regex=True).str.rsplit(" - ", n=1, expand=True)
    df["artista"] = split_cols[0].fillna("Desconhecido").str.strip()
    df["titulo_musica"] = split_cols[1].fillna("Faixa Sem Título").str.strip()
    df["titulo_musica"] = df["titulo_musica"].replace("", "Faixa Sem Título")

    print("\n[3] Tratando valores ausentes e nulos em 'Daily'...")
    df["Daily"] = df["Daily"].fillna(0)

    print("\n[4] Convertendo tipos de dados numéricos...")
    df["streams_totais"] = df["Streams"].astype("int64")
    df["streams_diarios"] = df["Daily"].astype("int64")

    print("\n[5] Assegurando unicidade dos registros...")
    chave = ["artista", "titulo_musica", "streams_totais", "streams_diarios"]
    duplicatas_exatas = df.duplicated(subset=chave).sum()
    df = df.drop_duplicates(subset=chave).reset_index(drop=True)
    nomes_repetidos = df.duplicated(subset=["artista", "titulo_musica"]).sum()
    print(f"    -> Registros 100% idênticos removidos: {duplicatas_exatas}")
    print(f"    -> Nomes 'artista - título' repetidos mantidos: {nomes_repetidos}")
    print("       (mantidos porque os volumes de streams diferem; a base não")
    print("        informa a versão de cada faixa)")

    print("\n[6] Aplicando regras de negócio e métricas derivadas...")
    df["taxa_giro_diario_pct"] = ((df["streams_diarios"] / df["streams_totais"]) * 100).round(4)
    df["volume_bilhoes"] = (df["streams_totais"] / 1e9).round(3)
    df["classificacao_catalogo"] = df.apply(classificar_faixa, axis=1)

    colunas_finais = [
        "artista",
        "titulo_musica",
        "streams_totais",
        "streams_diarios",
        "taxa_giro_diario_pct",
        "volume_bilhoes",
        "classificacao_catalogo",
    ]
    df_transformed = df[colunas_finais].copy()

    df_transformed.to_csv(CAMINHO_CSV_TRANSFORMADO, index=False, encoding="utf-8")
    print(f"\n[7] Arquivo transformado exportado em '{os.path.basename(CAMINHO_CSV_TRANSFORMADO)}'")

    conn = sqlite3.connect(CAMINHO_DB)
    df_transformed.to_sql("spotify_transformed_streams", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()
    print(f"[8] Tabela 'spotify_transformed_streams' gravada no SQLite ('{os.path.basename(CAMINHO_DB)}')")

    print("\n" + "=" * 80)
    print("RESUMO QUANTITATIVO DA TRANSFORMAÇÃO:")
    print("=" * 80)
    print(f"Total de registros processados: {len(df_transformed)}")
    print(f"Total de valores nulos após transformação: {df_transformed.isnull().sum().sum()}")
    print("\nDistribuição por Classificação de Catálogo:")
    print(df_transformed["classificacao_catalogo"].value_counts().to_string())
    print("\nTop 5 Artistas com Maior Volume Total Agregado (Pós-Transformação):")
    top_artistas = df_transformed.groupby("artista")["streams_totais"].sum().sort_values(ascending=False).head(5)
    for artista, total in top_artistas.items():
        print(f"  * {artista}: {total:,} streams")
    print("=" * 80)


if __name__ == "__main__":
    executar_transformacao()
