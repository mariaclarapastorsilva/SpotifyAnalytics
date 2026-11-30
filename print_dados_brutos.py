import pandas as pd
import os

csv_path = os.path.join("dataset_2", "spotify_data.csv")
if not os.path.exists(csv_path):
    csv_path = os.path.join("tarefa bdd 2", "dataset_2", "spotify_data.csv")
if not os.path.exists(csv_path):
    csv_path = "spotify_data.csv"

df_raw = pd.read_csv(csv_path)

print("=" * 92)
print("ENGENHARIA DE DADOS - ETAPA DE TRANSFORMAÇÃO: AMOSTRA DE DADOS BRUTOS (RAW DATA)")
print(f"Origem do Arquivo: {csv_path} | Registros: {len(df_raw)}")
print("=" * 92)
print("\n[DIAGNÓSTICO E OBSERVAÇÃO DOS DADOS BRUTOS]")
print("1. Coluna mista 'Songs & Artist': Artista e música concatenados com hífen ' - ' (desnormalizado).")
print("2. Dados ausentes / Nulos: 2 ocorrências de valores 'NaN' identificados na coluna 'Daily'.")
print("3. Inconsistência de Tipos: 'Daily' com notação float (.0) e 'Streams' sem separação estruturada.")
print("4. Ausência de indicadores de negócio derivados para análise de longevidade e rotação musical.")

print("\n[AMOSTRA 1: PRIMEIROS 8 REGISTROS BRUTOS DO DATASET]")
print("-" * 92)
print(f"{'LINHA':<6} | {'SONGS & ARTIST (COLUNA COMPOSTA)':<40} | {'STREAMS':<15} | {'DAILY'}")
print("-" * 92)
for idx in range(8):
    row = df_raw.iloc[idx]
    daily_val = str(row['Daily'])
    print(f"{idx:<6} | {str(row['Songs & Artist']):<40} | {str(row['Streams']):<15} | {daily_val}")
print("-" * 92)

print("\n[AMOSTRA 2: EVIDÊNCIA DE DADOS NULOS/INCOMPLETOS NOS DADOS BRUTOS (LINHAS COM NaN)]")
print("-" * 92)
print(f"{'LINHA':<6} | {'SONGS & ARTIST (COLUNA COMPOSTA)':<40} | {'STREAMS':<15} | {'DAILY'}")
print("-" * 92)
null_rows = df_raw[df_raw['Daily'].isnull()]
for idx, row in null_rows.iterrows():
    print(f"{idx:<6} | {str(row['Songs & Artist']):<40} | {str(row['Streams']):<15} | {str(row['Daily'])}")
print("-" * 92)
