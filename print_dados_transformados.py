import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "spotify_data_transformed.csv")
if not os.path.exists(csv_path):
    raise SystemExit("ERRO: rode transformacao_dados.py antes para gerar spotify_data_transformed.csv")

df_trans = pd.read_csv(csv_path)

print("=" * 115)
print("ENGENHARIA DE DADOS - ETAPA DE TRANSFORMAÇÃO: AMOSTRA DE DADOS TRANSFORMADOS (TRANSFORMED DATA)")
print(f"Ferramenta: Python 3 + Pandas | Origem: spotify_data_transformed.csv | Registros: {len(df_trans)}")
print("=" * 115)
print("\n[TRANSFORMAÇÕES IMPLEMENTADAS COM SUCESSO]")
print("1. Coluna 'Songs & Artist' desmembrada com sucesso em 'artista' e 'titulo_musica' normalizados.")
print("2. Dados ausentes / Nulos tratados: valores 'NaN' em 'Daily' preenchidos com 0 (zero) e tipados.")
print("3. Coerção de tipos: 'streams_totais' e 'streams_diarios' convertidos para inteiros (int64).")
print("4. Regras de negócio aplicadas: 'taxa_giro_diario_pct' calculada e 'classificacao_catalogo' atribuída.")

print("\n[AMOSTRA 1: REGISTROS TRANSFORMADOS CORRESPONDENTES AOS ANTERIORES (LINHAS 0 A 7)]")
print("-" * 115)
print(f"{'LINHA':<6} | {'ARTISTA':<15} | {'MÚSICA':<20} | {'STREAMS TOTAIS':<16} | {'DIÁRIOS':<11} | {'GIRO (%)':<9} | {'CLASSIFICAÇÃO DO CATÁLOGO'}")
print("-" * 115)
for idx in range(8):
    row = df_trans.iloc[idx]
    tot = f"{int(row['streams_totais']):,}"
    dia = f"{int(row['streams_diarios']):,}"
    pct = f"{row['taxa_giro_diario_pct']:.4f}%"
    print(f"{idx:<6} | {str(row['artista'])[:15]:<15} | {str(row['titulo_musica'])[:20]:<20} | {tot:<16} | {dia:<11} | {pct:<9} | {row['classificacao_catalogo']}")
print("-" * 115)

print("\n[AMOSTRA 2: REGISTROS ANTERIORMENTE NULOS TRATADOS E CONVERTIDOS (LINHAS 398 E 1795)]")
print("-" * 115)
print(f"{'LINHA':<6} | {'ARTISTA':<15} | {'MÚSICA':<20} | {'STREAMS TOTAIS':<16} | {'DIÁRIOS':<11} | {'GIRO (%)':<9} | {'CLASSIFICAÇÃO DO CATÁLOGO'}")
print("-" * 115)
for idx in [398, 1795]:
    row = df_trans.iloc[idx]
    tot = f"{int(row['streams_totais']):,}"
    dia = f"{int(row['streams_diarios']):,}"
    pct = f"{row['taxa_giro_diario_pct']:.4f}%"
    print(f"{idx:<6} | {str(row['artista'])[:15]:<15} | {str(row['titulo_musica'])[:20]:<20} | {tot:<16} | {dia:<11} | {pct:<9} | {row['classificacao_catalogo']}")
print("-" * 115)
