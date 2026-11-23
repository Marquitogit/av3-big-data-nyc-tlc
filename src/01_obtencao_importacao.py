"""
01_obtencao_importacao.py
-------------------------
Trabalho Avaliativo AV3 - Análises de Negócios com Uso de Big Data

Etapa 1: Obtenção, Importação e Auditoria Volumétrica da Base de Dados.
Fonte Oficial: New York City Taxi & Limousine Commission (NYC TLC) - Trip Record Data
Portal Oficial: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
Escopo: Green Taxi Trip Records - 1º Semestre de 2024 (Janeiro a Junho de 2024 - 6 arquivos .parquet)
Tabela Auxiliar Oficial: Taxi Zone Lookup Table (taxi_zone_lookup.csv)
"""

from pathlib import Path
import time
import urllib.request
import pandas as pd

# Configuração de diretórios
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
TABLES_DIR = BASE_DIR / "results" / "tables"

for directory in [RAW_DIR, PROCESSED_DIR, TABLES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Links oficiais diretos (CDN oficial da NYC TLC)
MONTHS = ["01", "02", "03", "04", "05", "06"]
PARQUET_URLS = {
    f"green_tripdata_2024-{m}.parquet": (
        f"https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-{m}.parquet"
    )
    for m in MONTHS
}
ZONE_LOOKUP_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"


def download_file(url: str, dest_path: Path, retries: int = 3) -> Path:
    """Realiza o download seguro e idempotente de um arquivo oficial com verificação de integridade."""
    if dest_path.exists() and dest_path.stat().st_size > 0:
        print(f"[CACHE] Arquivo já presente: {dest_path.name} ({dest_path.stat().st_size / 1024:.1f} KB)")
        return dest_path

    for attempt in range(1, retries + 1):
        try:
            print(f"[DOWNLOAD] Baixando {dest_path.name} (tentativa {attempt}/{retries})...")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (AV3-BigData-Pipeline)"})
            with urllib.request.urlopen(req, timeout=30) as response, open(dest_path, "wb") as out_file:
                out_file.write(response.read())
            size_kb = dest_path.stat().st_size / 1024.0
            print(f"[SUCESSO] {dest_path.name} salvo com {size_kb:.1f} KB.")
            return dest_path
        except Exception as exc:
            print(f"[AVISO] Falha na tentativa {attempt} para {url}: {exc}")
            if dest_path.exists():
                dest_path.unlink()
            if attempt == retries:
                raise RuntimeError(f"Não foi possível baixar {url} após {retries} tentativas.") from exc
            time.sleep(2)
    return dest_path


def main() -> None:
    print("=" * 80)
    print("ETAPA 1: OBTENÇÃO E IMPORTAÇÃO DA BASE DE DADOS (FORMATO .PARQUET)")
    print("=" * 80)

    audit_rows = []
    dfs = []
    total_disk_bytes = 0

    # 1. Download e leitura dos 6 arquivos Parquet mensais
    for filename, url in PARQUET_URLS.items():
        local_path = RAW_DIR / filename
        download_file(url, local_path)

        file_bytes = local_path.stat().st_size
        total_disk_bytes += file_bytes

        df_month = pd.read_parquet(local_path)
        month_tag = filename.replace("green_tripdata_", "").replace(".parquet", "")
        df_month["source_file"] = filename
        df_month["reference_month"] = month_tag

        mem_mb = df_month.memory_usage(deep=True).sum() / (1024 ** 2)
        audit_rows.append(
            {
                "Arquivo": filename,
                "Mês_Referência": month_tag,
                "Registros": len(df_month),
                "Variáveis_Originais": df_month.shape[1] - 2,
                "Tamanho_Disco_KB": round(file_bytes / 1024.0, 2),
                "Tamanho_Disco_MB": round(file_bytes / (1024.0 ** 2), 4),
                "Memória_RAM_MB": round(mem_mb, 2),
                "URL_Fonte_Oficial": url,
            }
        )
        dfs.append(df_month)

    # 2. Download da tabela oficial de zonas de NYC
    zone_path = RAW_DIR / "taxi_zone_lookup.csv"
    download_file(ZONE_LOOKUP_URL, zone_path)
    zone_bytes = zone_path.stat().st_size
    df_zones = pd.read_csv(zone_path)
    print(f"[INFO] Tabela auxiliar taxi_zone_lookup.csv carregada: {len(df_zones)} zonas mapeadas.")

    # 3. Consolidação dos 6 arquivos Parquet em um único dataset bruto
    df_raw = pd.concat(dfs, ignore_index=True)

    # 4. Enriquecimento geográfico (Join com Borough e Zone de Embarque e Desembarque)
    pu_zones = df_zones[["LocationID", "Borough", "Zone", "service_zone"]].rename(
        columns={
            "LocationID": "PULocationID",
            "Borough": "PU_Borough",
            "Zone": "PU_Zone",
            "service_zone": "PU_ServiceZone",
        }
    )
    do_zones = df_zones[["LocationID", "Borough", "Zone", "service_zone"]].rename(
        columns={
            "LocationID": "DOLocationID",
            "Borough": "DO_Borough",
            "Zone": "DO_Zone",
            "service_zone": "DO_ServiceZone",
        }
    )

    df_raw = df_raw.merge(pu_zones, on="PULocationID", how="left")
    df_raw = df_raw.merge(do_zones, on="DOLocationID", how="left")

    # Salvar base bruta consolidada em Parquet para rastreabilidade
    consolidated_raw_path = PROCESSED_DIR / "nyc_green_taxi_2024_h1_raw_consolidated.parquet"
    df_raw.to_parquet(consolidated_raw_path, index=False)
    consolidated_bytes = consolidated_raw_path.stat().st_size

    # 5. Sumário de auditoria volumétrica e de variáveis
    df_audit = pd.DataFrame(audit_rows)
    total_row = {
        "Arquivo": "TOTAL_CONSOLIDADO (6 arquivos .parquet)",
        "Mês_Referência": "2024-01 a 2024-06",
        "Registros": len(df_raw),
        "Variáveis_Originais": 20,
        "Tamanho_Disco_KB": round(total_disk_bytes / 1024.0, 2),
        "Tamanho_Disco_MB": round(total_disk_bytes / (1024.0 ** 2), 4),
        "Memória_RAM_MB": round(df_raw.memory_usage(deep=True).sum() / (1024 ** 2), 2),
        "URL_Fonte_Oficial": "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page",
    }
    df_audit = pd.concat([df_audit, pd.DataFrame([total_row])], ignore_index=True)
    audit_csv_path = TABLES_DIR / "01_auditoria_volumetria_arquivos.csv"
    df_audit.to_csv(audit_csv_path, index=False, encoding="utf-8-sig")

    # 6. Diagnóstico preliminar de tipos e valores ausentes na base bruta
    schema_rows = []
    for col in df_raw.columns:
        null_count = int(df_raw[col].isna().sum())
        null_pct = round((null_count / len(df_raw)) * 100, 4)
        n_unique = int(df_raw[col].nunique(dropna=True))
        schema_rows.append(
            {
                "Variável": col,
                "Tipo_Dado": str(df_raw[col].dtype),
                "Registros_Preenchidos": int(len(df_raw) - null_count),
                "Valores_Ausentes_Nulos": null_count,
                "Percentual_Nulos_%": null_pct,
                "Cardinalidade_Únicos": n_unique,
            }
        )
    df_schema = pd.DataFrame(schema_rows)
    schema_csv_path = TABLES_DIR / "02_diagnostico_variaveis_brutas.csv"
    df_schema.to_csv(schema_csv_path, index=False, encoding="utf-8-sig")

    print("\n" + "-" * 80)
    print("RESUMO DA AUDITORIA DE OBTENÇÃO E VOLUME:")
    print(f"• Quantidade de arquivos .parquet originais: {len(PARQUET_URLS)}")
    print(f"• Total de registros brutos importados:      {len(df_raw):,}".replace(",", "."))
    print(f"• Variáveis originais (schema NYC TLC):      20")
    print(f"• Variáveis após enriquecimento geográfico:  {df_raw.shape[1]}")
    print(f"• Tamanho total dos arquivos brutos (.parquet + .csv): {(total_disk_bytes + zone_bytes) / (1024**2):.2f} MB")
    print(f"• Tamanho do Parquet consolidado bruto:      {consolidated_bytes / (1024**2):.2f} MB")
    print(f"• Consumo em memória RAM (DataFrame bruto):  {df_raw.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    print(f"• Tabelas de auditoria salvas em:            {TABLES_DIR}")
    print("-" * 80)


if __name__ == "__main__":
    main()
