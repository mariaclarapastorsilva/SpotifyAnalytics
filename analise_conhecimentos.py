import os
import pandas as pd
import numpy as np

def executar_analise():
    print("=" * 80)
    print("OPERAÇÕES ESTATÍSTICAS E GERAÇÃO DE CONHECIMENTOS (PARTE 3)")
    print("=" * 80)

    caminho_df1 = os.path.join("tarefa bdd 2", "dataset_1", "spotify_alltime_top100_songs.csv")
    if not os.path.exists(caminho_df1):
        caminho_df1 = os.path.join("dataset_1", "spotify_alltime_top100_songs.csv")

    caminho_df2 = os.path.join("tarefa bdd 2", "spotify_data_transformed.csv")
    if not os.path.exists(caminho_df2):
        caminho_df2 = "spotify_data_transformed.csv"

    df1 = pd.read_csv(caminho_df1)
    df2 = pd.read_csv(caminho_df2)

    print("\n--- CONJUNTO 1: ANÁLISE DE ATRIBUTOS ACÚSTICOS E SUCESSO HISTÓRICO ---")
    
    altos = df1[(df1['danceability'] > 0.70) & (df1['energy'] > 0.65)]
    print(f"\n1. Faixas com Alta Dançabilidade (> 0.70) e Alta Energia (> 0.65):")
    print(f"   * Total: {len(altos)} de 100 músicas ({len(altos)}%).")
    print(f"   * Posição média dessas faixas no ranking: #{altos['alltime_rank'].mean():.1f}")
    print(f"   * Posição média geral do ranking: #{df1['alltime_rank'].mean():.1f}")
    print(f"   * Presença no Top 20: Apenas {len(df1[(df1['alltime_rank'] <= 20) & (df1['danceability'] > 0.70) & (df1['energy'] > 0.65)])} faixa (Sunflower).")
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
    print(f"   * Média geral diária entre as 2.500 faixas: {media_diaria:,.0f} streams/dia.")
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
