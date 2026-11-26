"""
02_limpeza_preparacao.py
------------------------
Trabalho Avaliativo AV3 - Análises de Negócios com Uso de Big Data
Integrantes: Marcos Henrique Silva Castro dos Santos | Henrique Bastos Gomes | Marcelo Bastos Gomes

Etapa 2: Limpeza, Tratamento de Problemas Reais de Qualidade, Engenharia de Atributos
e Avaliação Quantitativa da Necessidade de Normalização/Padronização.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
TABLES_DIR = BASE_DIR / "results" / "tables"

for directory in [PROCESSED_DIR, TABLES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def evaluate_normalization(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """
    Avalia matematicamente o efeito de diferentes técnicas de normalização/padronização
    (Original, Min-Max, Z-Score, RobustScaler via IQR e Transformação Log1p) sobre
    a assimetria (skewness), curtose (kurtosis) e aderência à normalidade (Kolmogorov-Smirnov).
    """
    records = []
    for col in cols:
        s = df[col].dropna().astype(float)
        s_minmax = (s - s.min()) / (s.max() - s.min())
        s_zscore = (s - s.mean()) / s.std(ddof=1)
        q25, med, q75 = np.percentile(s, [25, 50, 75])
        iqr = q75 - q25 if (q75 - q25) > 0 else 1.0
        s_robust = (s - med) / iqr
        s_log1p = np.log1p(np.maximum(s, 0.0))

        variants = {
            "1_Original": s,
            "2_MinMax_[0,1]": s_minmax,
            "3_ZScore_(Padronizacao)": s_zscore,
            "4_RobustScaler_(IQR)": s_robust,
            "5_Log1p_ln(1+x)": s_log1p,
        }

        for method_name, series_trans in variants.items():
            std_val = series_trans.std(ddof=1)
            normed = (series_trans - series_trans.mean()) / std_val if std_val > 0 else series_trans
            ks_stat, ks_pval = stats.kstest(normed, "norm")

            records.append(
                {
                    "Variável": col,
                    "Técnica_Transformação": method_name,
                    "Média": round(float(series_trans.mean()), 4),
                    "Desvio_Padrão": round(float(series_trans.std(ddof=1)), 4),
                    "Mediana": round(float(series_trans.median()), 4),
                    "IQR": round(
                        float(np.percentile(series_trans, 75) - np.percentile(series_trans, 25)), 4
                    ),
                    "Mínimo": round(float(series_trans.min()), 4),
                    "Máximo": round(float(series_trans.max()), 4),
                    "Assimetria_Skewness": round(float(stats.skew(series_trans)), 4),
                    "Curtose_Kurtosis": round(float(stats.kurtosis(series_trans)), 4),
                    "KS_Estatística_Normalidade": round(float(ks_stat), 4),
                    "KS_p_valor": float(ks_pval),
                }
            )
    return pd.DataFrame(records)


def main() -> None:
    print("=" * 80)
    print("ETAPA 2: LIMPEZA, TRATAMENTO DE QUALIDADE E AVALIAÇÃO DE NORMALIZAÇÃO")
    print("=" * 80)

    raw_consolidated_path = PROCESSED_DIR / "nyc_green_taxi_2024_h1_raw_consolidated.parquet"
    if not raw_consolidated_path.exists():
        raise FileNotFoundError(
            f"Arquivo bruto consolidado não encontrado em {raw_consolidated_path}. "
            "Execute 01_obtencao_importacao.py primeiro."
        )

    df = pd.read_parquet(raw_consolidated_path)
    n_initial = len(df)
    print(f"[INFO] Registros brutos carregados: {n_initial:,}".replace(",", "."))

    # Cálculo preliminar de variáveis físicas para auditoria de qualidade
    df["duration_min"] = (
        df["lpep_dropoff_datetime"] - df["lpep_pickup_datetime"]
    ).dt.total_seconds() / 60.0

    df["speed_mph"] = np.where(
        df["duration_min"] > 0,
        df["trip_distance"] / (df["duration_min"] / 60.0),
        np.nan,
    )

    cleaning_log = []

    def record_step(
        step_id: str,
        problem: str,
        rule: str,
        before_n: int,
        after_n: int,
        action_type: str,
        affected_override: int | None = None,
    ) -> None:
        removed = before_n - after_n
        affected = affected_override if affected_override is not None else removed
        pct_initial = (affected / n_initial) * 100.0
        cleaning_log.append(
            {
                "Ordem": step_id,
                "Problema_de_Qualidade": problem,
                "Regra_ou_Procedimento_Aplicado": rule,
                "Tipo_Ação": action_type,
                "Registros_Antes": before_n,
                "Registros_Removidos": removed,
                "Registros_Tratados_Retidos": affected if removed == 0 else 0,
                "Registros_Restantes": after_n,
                "Impacto_%_Base_Bruta": round(pct_initial, 4),
            }
        )
        print(
            f"[{step_id}] {problem}: removidos={removed:,}, tratados={affected if removed == 0 else 0:,} ({pct_initial:.2f}%) -> Restantes: {after_n:,}".replace(
                ",", "."
            )
        )

    # -------------------------------------------------------------------------
    # 1. Remoção de coluna 100% nula (ehail_fee)
    # -------------------------------------------------------------------------
    ehail_nulls = int(df["ehail_fee"].isna().sum())
    if ehail_nulls == len(df):
        df = df.drop(columns=["ehail_fee"])
        record_step(
            "01_Coluna_100%_Nula",
            "Atributo ehail_fee 100% nulo (descontinuado no schema TLC)",
            "Exclusão vertical da coluna ehail_fee (variância zero)",
            len(df),
            len(df),
            "Remoção de Coluna",
            affected_override=ehail_nulls,
        )

    # -------------------------------------------------------------------------
    # 2. Pares de Estorno Contábil (+/-) e Tarifas Inválidas (< US$ 2,50 ou Gorjeta < 0)
    # -------------------------------------------------------------------------
    # Nota técnica: A bandeirada mínima regulamentar da NYC TLC é US$ 2,50 (legado) / US$ 3,00 (atual).
    # Valores entre US$ 0,01 e US$ 2,49 correspondem a testes de bancada de taxímetro ou ajustes inválidos.
    b0 = len(df)
    dup_key = ["VendorID", "lpep_pickup_datetime", "lpep_dropoff_datetime", "PULocationID", "DOLocationID"]
    neg_keys = df.loc[df["total_amount"] < 0, dup_key].drop_duplicates()
    neg_keys["_is_reversal_pair"] = True
    df = df.merge(neg_keys, on=dup_key, how="left")
    df["_is_reversal_pair"] = df["_is_reversal_pair"].fillna(False)

    mask_financial_invalid = (
        df["_is_reversal_pair"]
        | (df["total_amount"] < 2.50)
        | (df["fare_amount"] < 2.50)
        | (df["tip_amount"] < 0)
    )
    df = df.loc[~mask_financial_invalid].drop(columns=["_is_reversal_pair"]).copy()
    record_step(
        "02_Estornos_e_Tarifas_Invalidas",
        "Pares de estorno contábil (+/-), tarifas abaixo da bandeirada (< US$ 2,50) ou gorjetas < 0",
        "Remoção das 2 pernas de estornos pareados e de registros com fare_amount < 2,50, total_amount < 2,50 ou tip_amount < 0",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 3. Duplicatas Exatas ou Lógicas Remanescentes
    # -------------------------------------------------------------------------
    b0 = len(df)
    df = df.drop_duplicates(
        subset=["VendorID", "lpep_pickup_datetime", "lpep_dropoff_datetime", "PULocationID", "DOLocationID", "total_amount"],
        keep="first",
    ).copy()
    record_step(
        "03_Duplicatas_Logicas",
        "Registros duplicados exatos ou de mesma chave composta de viagem/valor",
        "Descarte de duplicatas mantendo a primeira ocorrência válida",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 4. Inconsistências Temporais (Datas fora do 1º Semestre de 2024)
    # -------------------------------------------------------------------------
    b0 = len(df)
    mask_valid_period = (df["lpep_pickup_datetime"] >= "2024-01-01 00:00:00") & (
        df["lpep_pickup_datetime"] <= "2024-06-30 23:59:59"
    )
    df = df.loc[mask_valid_period].copy()
    record_step(
        "04_Datas_Fora_do_Semestre",
        "Timestamps corrompidos fora de Jan-Jun/2024 (ex.: ano 2008/2009)",
        "Filtro estrito para janela temporal 2024-01-01 a 2024-06-30",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 5. Duração de Corrida Inválida (<= 0, < 1 min ou > 180 min)
    # -------------------------------------------------------------------------
    b0 = len(df)
    mask_valid_duration = (df["duration_min"] >= 1.0) & (df["duration_min"] <= 180.0)
    df = df.loc[mask_valid_duration].copy()
    record_step(
        "05_Duracao_Invalida",
        "Corridas com duração negativa/zero, abortadas (< 1 min) ou extremas (> 180 min)",
        "Retenção do intervalo operacional válido: 1,0 <= duration_min <= 180,0 minutos",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 6. Erros de Telemetria/Odômetro em Distância (< 0.1 mi ou > 100 mi)
    # -------------------------------------------------------------------------
    b0 = len(df)
    mask_valid_distance = (df["trip_distance"] >= 0.1) & (df["trip_distance"] <= 100.0)
    df = df.loc[mask_valid_distance].copy()
    record_step(
        "06_Telemetria_Distancia",
        "Distância zerada (< 0,1 mi) ou erro severo de odômetro GPS (> 100 mi, até 201.421 mi)",
        "Retenção do intervalo operacional válido: 0,1 <= trip_distance <= 100,0 milhas",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 7. Velocidade Média Fisicamente Impossível (< 1 mph ou > 80 mph) e Tarifa Extrema
    # -------------------------------------------------------------------------
    b0 = len(df)
    mask_valid_speed = (df["speed_mph"] >= 1.0) & (df["speed_mph"] <= 80.0) & (df["total_amount"] <= 500.0)
    df = df.loc[mask_valid_speed].copy()
    record_step(
        "07_Velocidade_e_Tarifa_Fisica",
        "Velocidade média urbana fisicamente inviável (< 1 mph ou > 80 mph) ou tarifa > US$ 500",
        "Filtro físico: 1,0 <= speed_mph <= 80,0 mph e total_amount <= 500,00",
        b0,
        len(df),
        "Filtragem de Registros",
    )

    # -------------------------------------------------------------------------
    # 8. Tratamento de Dados Ausentes Estruturais e Códigos Fora de Domínio
    # -------------------------------------------------------------------------
    n_missing_meta = int(df["payment_type"].isna().sum())
    n_zero_pass = int((df["passenger_count"] == 0).sum())
    n_over_pass = int((df["passenger_count"] > 6).sum())
    n_rate99 = int((df["RatecodeID"] == 99).sum())

    df["is_app_dispatch"] = df["payment_type"].isna()

    payment_map = {
        1.0: "Cartão de Crédito",
        2.0: "Dinheiro",
        3.0: "Sem Cobrança (No Charge)",
        4.0: "Disputa",
        5.0: "Desconhecido",
        6.0: "Corrida Anulada",
    }
    df["payment_type_clean"] = df["payment_type"].map(payment_map).fillna("App / E-Dispatch (Não Informado)")
    df["payment_type"] = df["payment_type"].fillna(0.0).astype(int)

    ratecode_map = {
        1.0: "Tarifa Padrão (Standard)",
        2.0: "Aeroporto JFK",
        3.0: "Aeroporto Newark",
        4.0: "Nassau ou Westchester",
        5.0: "Tarifa Negociada",
        6.0: "Corrida em Grupo",
    }
    df["ratecode_clean"] = df["RatecodeID"].map(ratecode_map).fillna("Padrão Inferido / App")
    df["RatecodeID"] = np.where(df["RatecodeID"].isin([1.0, 2.0, 3.0, 4.0, 5.0, 6.0]), df["RatecodeID"], 1.0).astype(int)

    valid_pass_median = float(df.loc[(df["passenger_count"] >= 1) & (df["passenger_count"] <= 6), "passenger_count"].median())
    df["passenger_count_raw"] = df["passenger_count"]
    df["passenger_count"] = np.where(
        df["passenger_count"].isna() | (df["passenger_count"] == 0),
        valid_pass_median,
        np.minimum(df["passenger_count"], 6.0),
    ).astype(int)

    trip_type_map = {1.0: "Street-hail (Rua)", 2.0: "Dispatch (Pré-agendado/App)"}
    df["trip_type_clean"] = df["trip_type"].map(trip_type_map).fillna("App / E-Dispatch")
    df["trip_type"] = df["trip_type"].fillna(2.0).astype(int)
    df["store_and_fwd_flag"] = df["store_and_fwd_flag"].fillna("N")
    df["congestion_surcharge"] = df["congestion_surcharge"].fillna(0.0)

    for b_col in ["PU_Borough", "DO_Borough"]:
        df[b_col] = df[b_col].fillna("Outside/Unknown").replace({"Unknown": "Outside/Unknown", "N/A": "Outside/Unknown", "EWR": "Outside/Unknown"})
    for z_col in ["PU_Zone", "DO_Zone"]:
        df[z_col] = df[z_col].fillna("Outside/Unknown")

    total_imputed = n_missing_meta + n_zero_pass + n_over_pass + n_rate99
    record_step(
        "08_Imputacao_e_Padronizacao_Dominio",
        (
            f"Missing estrutural App ({n_missing_meta}), passenger_count=0 ({n_zero_pass}) "
            f"ou >6 ({n_over_pass}) e RatecodeID=99 ({n_rate99})"
        ),
        (
            "Categorização explícita de App/E-Dispatch, imputação pela mediana (1 passageiro) "
            "para passenger_count=0/NaN, capping em 6 passageiros e reclassificação de RatecodeID=99"
        ),
        len(df),
        len(df),
        "Imputação e Padronização",
        affected_override=total_imputed,
    )

    # Linha totalizadora do funil de limpeza
    n_final = len(df)
    removed_total = n_initial - n_final
    retention_pct = (n_final / n_initial) * 100.0
    cleaning_log.append(
        {
            "Ordem": "TOTAL_RESUMO_LIMPEZA",
            "Problema_de_Qualidade": "Balanço Consolidado do Pipeline de Higienização (Etapas 01 a 08)",
            "Regra_ou_Procedimento_Aplicado": f"Retenção final de {retention_pct:.2f}% da base bruta ({n_final:,} registros válidos)".replace(",", "."),
            "Tipo_Ação": "Síntese do Funil",
            "Registros_Antes": n_initial,
            "Registros_Removidos": removed_total,
            "Registros_Tratados_Retidos": total_imputed,
            "Registros_Restantes": n_final,
            "Impacto_%_Base_Bruta": round((removed_total / n_initial) * 100.0, 4),
        }
    )

    # -------------------------------------------------------------------------
    # 9. Engenharia de Atributos de Negócio (Feature Engineering)
    # -------------------------------------------------------------------------
    df["pickup_hour"] = df["lpep_pickup_datetime"].dt.hour
    df["pickup_dayofweek_num"] = df["lpep_pickup_datetime"].dt.dayofweek
    dow_names = {
        0: "1_Segunda",
        1: "2_Terça",
        2: "3_Quarta",
        3: "4_Quinta",
        4: "5_Sexta",
        5: "6_Sábado",
        6: "7_Domingo",
    }
    df["pickup_dayofweek"] = df["pickup_dayofweek_num"].map(dow_names)
    df["is_weekend"] = df["pickup_dayofweek_num"].isin([5, 6])

    conditions_shift = [
        (df["pickup_hour"] >= 6) & (df["pickup_hour"] < 10),
        (df["pickup_hour"] >= 10) & (df["pickup_hour"] < 16),
        (df["pickup_hour"] >= 16) & (df["pickup_hour"] < 20),
        (df["pickup_hour"] >= 20) | (df["pickup_hour"] < 6),
    ]
    choices_shift = [
        "1_Manhã_Pico (06h-10h)",
        "2_Entrepico_Diurno (10h-16h)",
        "3_Tarde_Pico (16h-20h)",
        "4_Noturno_Madrugada (20h-06h)",
    ]
    df["time_of_day"] = np.select(conditions_shift, choices_shift, default="Outros")

    df["revenue_per_mile"] = df["total_amount"] / df["trip_distance"]
    df["revenue_per_minute"] = df["total_amount"] / df["duration_min"]
    df["tip_percentage"] = np.where(df["fare_amount"] > 0, (df["tip_amount"] / df["fare_amount"]) * 100.0, 0.0)

    # -------------------------------------------------------------------------
    # 10. Avaliação Quantitativa e Aplicação de Normalização/Transformação
    # -------------------------------------------------------------------------
    continuous_cols = ["trip_distance", "duration_min", "fare_amount", "total_amount", "tip_amount", "speed_mph"]
    df_norm_eval = evaluate_normalization(df, continuous_cols)
    norm_csv_path = TABLES_DIR / "04_avaliacao_normalizacao_metricas.csv"
    df_norm_eval.to_csv(norm_csv_path, index=False, encoding="utf-8-sig")

    for col in ["trip_distance", "duration_min", "fare_amount", "total_amount"]:
        df[f"log1p_{col}"] = np.log1p(np.maximum(df[col], 0.0))
        q25, med, q75 = np.percentile(df[col], [25, 50, 75])
        iqr = q75 - q25 if (q75 - q25) > 0 else 1.0
        df[f"robust_{col}"] = (df[col] - med) / iqr

    df_cleaning_log = pd.DataFrame(cleaning_log)
    cleaning_csv_path = TABLES_DIR / "03_auditoria_limpeza_e_qualidade.csv"
    df_cleaning_log.to_csv(cleaning_csv_path, index=False, encoding="utf-8-sig")

    clean_parquet_path = PROCESSED_DIR / "nyc_green_taxi_2024_h1_clean.parquet"
    df.to_parquet(clean_parquet_path, index=False)
    clean_bytes = clean_parquet_path.stat().st_size
    clean_ram_mb = df.memory_usage(deep=True).sum() / (1024 ** 2)

    print("\n" + "-" * 80)
    print("RESUMO DA PREPARAÇÃO E LIMPEZA DE DADOS:")
    print(f"• Registros na base bruta:              {n_initial:,}".replace(",", "."))
    print(f"• Registros removidos por anomalias:    {removed_total:,} ({100 - retention_pct:.2f}%)".replace(",", "."))
    print(f"• Registros tratados/imputados retidos: {total_imputed:,} ({(total_imputed / n_initial) * 100:.2f}%)".replace(",", "."))
    print(f"• Registros efetivamente processados:   {n_final:,} ({retention_pct:.2f}% retidos)".replace(",", "."))
    print(f"• Total de variáveis na base limpa:     {df.shape[1]}")
    print(f"• Tamanho do arquivo Parquet limpo:     {clean_bytes / (1024**2):.2f} MB (RAM: {clean_ram_mb:.2f} MB)")
    print("-" * 80)


if __name__ == "__main__":
    main()
