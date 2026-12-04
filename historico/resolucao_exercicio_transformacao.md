# Trabalho Banco de Dados - Parte 2: Transformação de Dados (ETL)

**Disciplina:** Banco de Dados 2  
**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas  
**Instituição:** Instituto Federal de São Paulo (IFSP) – Câmpus Jacareí  
**Professor:** Profº Raul E. S. Castanhari  
**Integrantes do Grupo:** Camila R. Ribeiro, Helena Vieira e Maria Clara Pastor  
**Tema:** BDD2_17 – Engenharia de Dados: Transformação (Slides 20 e 21)  

---

## 1. Observação dos Dados e Definição das Transformações

Na continuidade do projeto de Engenharia de Dados iniciado na Parte 1, examinamos os dados brutos armazenados e extraídos do conjunto de dados massivo **Spotify Top Streamed Tracks** (`spotify_data.csv`, com 2.500 registros, originário da plataforma Kaggle). 

### A) Diagnóstico dos Dados Brutos (O que foi observado)
1. **Coluna composta e malformada (`Songs & Artist`):** O nome do artista e o título da música encontram-se concatenados em uma única sequência de texto utilizando o delimitador `" - "`. Isso impede operações fundamentais de bancos de dados, como agrupamentos e indexações independentes por artista (`GROUP BY artista`), filtros específicos por faixa e ordenações por título.
2. **Dados Ausentes e Incompletos (Valores Nulos):** Foram identificados valores nulos (`NaN`) na coluna quantitativa de reproduções diárias (`Daily`), como nas faixas *"Shivers"* de Ed Sheeran (linha 398) e *"F.N"* de Lil Tjay (linha 1795). A presença desses nulos impede operações aritméticas e pode quebrar pipelines analíticos.
3. **Inconsistência de Tipos de Dados (*Type Inconsistency*):** A coluna de streams diários foi importada com tipo de ponto flutuante (`float64`) exibindo casas decimais artificiais (`.0`), e a coluna de streams totais carece de separação de milhar ou formatação compatível com valores monetários ou de audiência em escala de bilhões.
4. **Ausência de Métricas Analíticas e de Negócio:** Os dados brutos apresentam apenas volumes absolutos (`Streams` e `Daily`). Não há indicadores derivados essenciais para o negócio de streaming musical, tais como o giro diário de catálogo (% de streams diários em relação ao estoque acumulado) e uma classificação categórica do perfil de longevidade de cada obra.

---

### B) Definição das Transformações (Alinhadas ao Slide 21 da Aula)
Com base nas necessidades identificadas e nos exemplos fornecidos pelo docente no Slide 21 (*preencher dados nulos, formatar dados malformados, converter tipos de dados, renomear colunas, assegurar unicidade/não-nulos, gerar dados agregados*), foram definidas e implementadas as seguintes transformações:

1. **Formatar dados malformados e desmembrar colunas:** Desmembramento da coluna mista `Songs & Artist` em duas novas colunas atômicas e estruturadas: `artista` (`artist`) e `titulo_musica` (`song_title`), aplicando remoção de espaços em branco marginais (`strip`).
2. **Tratamento de dados nulos (Preenchimento e asseguramento de não-nulos):** Substituição de valores ausentes (`NaN`) na coluna `Daily` por `0` (zero), indicando que a faixa não teve registros ativos de streaming no dia de apuração, garantindo que a base fique livre de campos nulos.
3. **Conversão de tipos de dados (*Type Casting*):** Coerção estrita dos volumes de streams (`Streams` e `Daily`) para números inteiros de 64 bits (`int64`), eliminando notações decimais impróprias.
4. **Renomeação e padronização de colunas:** Adoção do padrão *snake_case* (`artista`, `titulo_musica`, `streams_totais`, `streams_diarios`).
5. **Asseguramento de unicidade:** Remoção de registros 100% idênticos (mesmo artista, título, streams totais e diários). Nenhum registro idêntico foi encontrado. Os 26 nomes `artista - título` que se repetem foram **mantidos**, pois são versões distintas da mesma faixa (single, versão de álbum, remix) com volumes de streams diferentes. Exemplo: *Billie Eilish – Happier Than Ever* aparece com 1,39 bi e com 509 mi de streams.
6. **Enriquecimento e Regras de Negócio (Geração de Métricas Agregadas):**
   * **Taxa de Giro Diário (`taxa_giro_diario_pct`):** Métrica percentual calculada pela fórmula:
     $$\text{taxa\_giro\_diario\_pct} = \left(\frac{\text{streams\_diarios}}{\text{streams\_totais}}\right) \times 100$$
     Permite comparar músicas em alta rotação recente contra faixas históricas cujo consumo diário é residual.
   * **Volume Agregado em Bilhões (`volume_bilhoes`):** Simplificação de leitura do volume total em bilhões com 3 casas decimais.
   * **Classificação de Longevidade do Catálogo (`classificacao_catalogo`):** Rotulagem analítica baseada em regras de negócio:
     * *Mega Hit Histórico:* $\ge 3$ bilhões de streams totais e $\ge 1$ milhão de streams diários.
     * *Alta Rotação Contemporânea:* $\ge 1$ milhão de streams diários (independente do total).
     * *Catálogo Estável:* entre 300.000 e 999.999 streams diários.
     * *Reprodução Residual:* $< 300.000$ streams diários.

---

## 2. Escolha da Ferramenta de Transformação de Dados

A ferramenta selecionada para a execução da etapa de transformação foi o **Python com a biblioteca Pandas** (em conjunto com o banco de dados **SQLite** para persistência e validação relacional).

### Justificativa da Escolha:
* **Alinhamento com o Conteúdo da Disciplina:** O Slide 18 da aula (*BDD2_17 - Engenharia de Dados: Transformação*) indica expressamente o ecossistema Python com a biblioteca **Pandas** (`pandas.pydata.org`) como a principal ferramenta para manipulação, limpeza e transformação de dados tabulares e semiestruturados.
* **Poder de Expressão e Vetorização:** O Pandas oferece métodos vetorizados de alto desempenho para tratamento de strings (`str.split`), limpeza de valores nulos (`fillna`), conversão eficiente de tipos (`astype`) e aplicação de funções de negócio personalizadas (`apply`).
* **Interoperabilidade Completa:** Integra-se perfeitamente com a persistência relacional do **SQLite** (através do método `to_sql`), permitindo alimentar as tabelas que foram modeladas e extraídas na Parte 1 deste trabalho, além de exportar arquivos CSV padronizados para consumo analítico.

---

## 3. Implementação e Programa/Script de Transformação

O script completo foi estruturado em Python (`transformacao_dados.py`), contendo rotinas de limpeza, verificação de unicidade, enriquecimento de dados e integração com o banco relacional:

```python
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
    split_cols = df["Songs & Artist"].str.split(" - ", n=1, expand=True)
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
    print("       (são versões distintas da mesma faixa — single, álbum, remix —")
    print("        com volumes de streams diferentes, portanto registros válidos)")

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
```

---

## 4. Comparativo Visual: Amostra dos Dados Brutos vs. Amostra dos Dados Transformados

Conforme solicitado nas instruções, apresentamos abaixo as duas capturas de tela do computador demonstrando, de forma direta e comparável, os registros em seu estado bruto e, em seguida, os mesmos registros exatos após o pipeline de transformação.

### Imagem 1: Amostra dos Dados Brutos (Raw Data)
A imagem abaixo exibe o terminal do computador com a execução do script `print_dados_brutos.py`, evidenciando a coluna concatenada `Songs & Artist`, a notação imprópria de ponto flutuante na coluna `Daily` e a presença de dados faltantes (`NaN` nas linhas 398 e 1795):

![Amostra dos Dados Brutos](print_1_dados_brutos.png)

---

### Imagem 2: Amostra dos Dados Transformados (Transformed Data)
A imagem abaixo exibe o terminal do computador com a execução do script `print_dados_transformados.py`, mostrando exatamente os mesmos registros correspondentes aos da imagem anterior, agora devidamente atômicos, limpos, convertidos para inteiros, com os nulos corrigidos e enriquecidos com as métricas analíticas de negócio:

![Amostra dos Dados Transformados](print_2_dados_transformados.png)

---

### Tabela Sintética de Comparação Direta

| Aspecto | Estado Bruto (Antes da Transformação) | Estado Transformado (Após a Transformação) | Benefício Alcançado |
| :--- | :--- | :--- | :--- |
| **Identificação da Obra** | Coluna única `'The Weeknd - Blinding Lights'` | Colunas atômicas: `artista: 'The Weeknd'` e `titulo_musica: 'Blinding Lights'` | Permite agrupamento por artista (`GROUP BY`) e buscas relacionais diretas por faixa. |
| **Integridade de Nulos** | Linhas com valor `NaN` em `Daily` (ex: linhas 398 e 1795) | Valores nulos preenchidos com `0` (zero) de forma padronizada | Evita quebra de pipelines, falhas de inserção e erros de cálculo em consultas SQL. |
| **Tipagem Numérica** | `Daily` com decimais artificiais (`1619447.0`) | Tipo inteiro estrito de 64 bits (`int64`: `1619447`) | Economia de memória e integridade de tipos matemáticos. |
| **Giro de Catálogo** | Inexistente (apenas contadores absolutos) | Coluna calculada `taxa_giro_diario_pct` (ex: `0.0363%`) | Avalia a longevidade e velocidade diária de retenção de ouvintes. |
| **Segmentação de Negócio** | Inexistente | Coluna categórica `classificacao_catalogo` (*Mega Hit Histórico*, *Alta Rotação*, etc.) | Facilita a tomada de decisão para campanhas promocionais e relatórios executivos. |
| **Persistência** | Arquivo CSV bruto com caracteres especiais | Arquivo limpo `spotify_data_transformed.csv` e tabela `spotify_transformed_streams` no SQLite | Dados prontos para consumo por ferramentas de BI, dashboards e APIs. |
