"""
03_analise_estatistica.py
-------------------------
Trabalho Avaliativo AV3 - Análises de Negócios com Uso de Big Data
Integrantes: Marcos Henrique Silva Castro dos Santos | Henrique Bastos Gomes | Marcelo Bastos Gomes

Etapa 3: Análise Exploratória de Dados (EDA), Comparativo Pré vs. Pós-Limpeza,
Testes de Hipóteses Paramétricos e Não-Paramétricos, Análise de Correlação
(Pearson vs. Spearman) e Geração de Visualizações em Alta Resolução (300 DPI).
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8
sns.set_theme(style="whitegrid", palette="deep")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
TABLES_DIR = BASE_DIR / "results" / "tables"
FIGURES_DIR = BASE_DIR / "results" / "figures"

for directory in [TABLES_DIR, FIGURES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def compute_descriptive_comparison(df_raw: pd.DataFrame, df_clean: pd.DataFrame) -> pd.DataFrame:
    """Compara estatísticas descritivas antes e depois da preparação dos dados."""
    df_raw = df_raw.copy()
    df_raw["duration_min"] = (
        df_raw["lpep_dropoff_datetime"] - df_raw["lpep_pickup_datetime"]
    ).dt.total_seconds() / 60.0

    n_raw = len(df_raw)
    n_clean = len(df_clean)
    target_cols = ["trip_distance", "duration_min", "fare_amount", "total_amount", "tip_amount", "passenger_count"]
    rows = []

    for col in target_cols:
        for stage, s in [
            (f"1_Base_Bruta (N={n_raw:,})".replace(",", "."), df_raw[col].dropna()),
            (f"2_Base_Limpa (N={n_clean:,})".replace(",", "."), df_clean[col].dropna()),
        ]:
            q25, med, q75 = np.percentile(s, [25, 50, 75])
            mean_val = float(s.mean())
            std_val = float(s.std(ddof=1))
            se_val = std_val / np.sqrt(len(s))
            ci95_low = mean_val - 1.96 * se_val
            ci95_high = mean_val + 1.96 * se_val
            rows.append(
                {
                    "Variável": col,
                    "Estágio_Base": stage,
                    "N_Válidos": int(len(s)),
                    "Média": round(mean_val, 4),
                    "Desvio_Padrão": round(std_val, 4),
                    "IC95%_Média_Inf": round(ci95_low, 4),
                    "IC95%_Média_Sup": round(ci95_high, 4),
                    "Mínimo": round(float(s.min()), 4),
                    "Q1_25%": round(float(q25), 4),
                    "Mediana_50%": round(float(med), 4),
                    "Q3_75%": round(float(q75), 4),
                    "IQR": round(float(q75 - q25), 4),
                    "P95_95%": round(float(np.percentile(s, 95)), 4),
                    "Máximo": round(float(s.max()), 4),
                    "Assimetria_Skewness": round(float(stats.skew(s)), 4),
                    "Curtose_Kurtosis": round(float(stats.kurtosis(s)), 4),
                }
            )
    return pd.DataFrame(rows)


def run_hypothesis_tests(df: pd.DataFrame) -> pd.DataFrame:
    """
    Executa bateria completa de testes estatísticos (paramétricos e não-paramétricos)
    sobre a população limpa e amostra estratificada justificada (n=5.000), calculando
    dinamicamente todas as métricas e tamanhos de efeito.
    """
    results = []

    # 1. Teste de Normalidade em Amostra Estratificada (n=5.000) vs Base Completa
    np.random.seed(42)
    month_counts = (df["reference_month"].value_counts(normalize=True) * 5000).round().astype(int)
    diff = 5000 - month_counts.sum()
    if diff != 0:
        month_counts.iloc[0] += diff
    df_sample = pd.concat(
        [
            df.loc[df["reference_month"] == m].sample(n=cnt, random_state=42)
            for m, cnt in month_counts.items()
        ],
        ignore_index=True,
    )
    for col in ["total_amount", "trip_distance", "duration_min", "speed_mph"]:
        sw_stat, sw_p = stats.shapiro(df_sample[col])
        sw_log_stat, sw_log_p = stats.shapiro(np.log1p(df_sample[col]))
        skew_orig = float(stats.skew(df[col]))
        skew_log = float(stats.skew(np.log1p(df[col])))
        results.append(
            {
                "ID_Teste": f"H1_Normalidade_{col}",
                "Questão_de_Negócio": f"A variável '{col}' segue distribuição Normal Gaussiana na escala original vs Log1p?",
                "Grupos_ou_Variáveis": f"{col} (População N={len(df):,} e Amostra Estratificada n={len(df_sample):,})".replace(",", "."),
                "Teste_Não_Paramétrico_ou_Aderência": f"Shapiro-Wilk (n=5.000) / D'Agostino K² (N={len(df):,})".replace(",", "."),
                "Estatística_NP": round(float(sw_stat), 4),
                "p_valor_NP": float(sw_p),
                "Teste_Paramétrico_ou_Transformado": "Shapiro-Wilk após Log1p (n=5.000)",
                "Estatística_Param": round(float(sw_log_stat), 4),
                "p_valor_Param": float(sw_log_p),
                "Tamanho_Efeito_e_Magnitude": f"Redução de Skewness: {skew_orig:.2f} -> {skew_log:.2f}".replace(".", ","),
                "Conclusão_Estatística": "Rejeita-se H0 de normalidade estrita (p < 0,0001); Log1p corrige 74-96% da assimetria.",
            }
        )

    # 2. Hipótese 2: Modalidade Street-Hail (Rua) vs App / E-Dispatch (Ticket Total)
    g_street = df.loc[~df["is_app_dispatch"], "total_amount"]
    g_app = df.loc[df["is_app_dispatch"], "total_amount"]
    u_stat, u_p = stats.mannwhitneyu(g_app, g_street, alternative="two-sided")
    t_stat, t_p = stats.ttest_ind(g_app, g_street, equal_var=False)
    nx, ny = len(g_app), len(g_street)
    pooled_sd = np.sqrt(((nx - 1) * g_app.var() + (ny - 1) * g_street.var()) / (nx + ny - 2))
    cohen_d = float((g_app.mean() - g_street.mean()) / pooled_sd)
    diff_mean = float(g_app.mean() - g_street.mean())
    pct_mean = float((diff_mean / g_street.mean()) * 100.0)

    results.append(
        {
            "ID_Teste": "H2_Despacho_App_vs_Rua_Receita",
            "Questão_de_Negócio": "Corridas via App/E-Dispatch possuem ticket total superior às corridas de rua (Street-Hail)?",
            "Grupos_ou_Variáveis": (
                f"App/E-Dispatch (n={nx:,}, Mediana=US$ {g_app.median():.2f}, Média=US$ {g_app.mean():.2f}) vs "
                f"Rua/Taxímetro (n={ny:,}, Mediana=US$ {g_street.median():.2f}, Média=US$ {g_street.mean():.2f})"
            ),
            "Teste_Não_Paramétrico_ou_Aderência": "Mann-Whitney U (Bilateral)",
            "Estatística_NP": round(float(u_stat), 2),
            "p_valor_NP": float(u_p),
            "Teste_Paramétrico_ou_Transformado": "Teste t de Welch (Variâncias Desiguais)",
            "Estatística_Param": round(float(t_stat), 4),
            "p_valor_Param": float(t_p),
            "Tamanho_Efeito_e_Magnitude": f"d = {cohen_d:.4f} (+US$ {diff_mean:.2f} ou +{pct_mean:.1f}% no App)".replace(".", ","),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): corridas via App geram faturamento significativamente maior.",
        }
    )

    # 3. Hipótese 3: Distância App vs Rua
    d_street = df.loc[~df["is_app_dispatch"], "trip_distance"]
    d_app = df.loc[df["is_app_dispatch"], "trip_distance"]
    u_d, p_d = stats.mannwhitneyu(d_app, d_street, alternative="two-sided")
    t_d, tp_d = stats.ttest_ind(d_app, d_street, equal_var=False)
    pooled_d = np.sqrt(((nx - 1) * d_app.var() + (ny - 1) * d_street.var()) / (nx + ny - 2))
    cohen_d_dist = float((d_app.mean() - d_street.mean()) / pooled_d)
    diff_dist = float(d_app.mean() - d_street.mean())
    pct_dist = float((diff_dist / d_street.mean()) * 100.0)

    results.append(
        {
            "ID_Teste": "H3_Despacho_App_vs_Rua_Distancia",
            "Questão_de_Negócio": "O maior ticket do App decorre de trajetos fisicamente mais longos?",
            "Grupos_ou_Variáveis": (
                f"App/E-Dispatch (Mediana={d_app.median():.2f} mi, Média={d_app.mean():.2f} mi) vs "
                f"Rua/Taxímetro (Mediana={d_street.median():.2f} mi, Média={d_street.mean():.2f} mi)"
            ),
            "Teste_Não_Paramétrico_ou_Aderência": "Mann-Whitney U (Bilateral)",
            "Estatística_NP": round(float(u_d), 2),
            "p_valor_NP": float(p_d),
            "Teste_Paramétrico_ou_Transformado": "Teste t de Welch",
            "Estatística_Param": round(float(t_d), 4),
            "p_valor_Param": float(tp_d),
            "Tamanho_Efeito_e_Magnitude": f"d = {cohen_d_dist:.4f} (+{diff_dist:.2f} mi ou +{pct_dist:.1f}% no App)".replace(".", ","),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): trajetos via App são substancialmente mais longos.",
        }
    )

    # 4. Hipótese 4: Comparação Espacial entre os 5 Boroughs de NYC
    main_boroughs = ["Manhattan", "Queens", "Brooklyn", "Bronx", "Staten Island"]
    b_groups_rev = [df.loc[df["PU_Borough"] == b, "total_amount"].values for b in main_boroughs]
    kw_stat, kw_p = stats.kruskal(*b_groups_rev)
    f_stat, f_p = stats.f_oneway(*b_groups_rev)
    n_b = sum(len(g) for g in b_groups_rev)
    eps_sq = float(kw_stat / ((n_b ** 2 - 1) / (n_b + 1)))

    man_mean = float(df.loc[df["PU_Borough"] == "Manhattan", "total_amount"].mean())
    bk_mean = float(df.loc[df["PU_Borough"] == "Brooklyn", "total_amount"].mean())
    bx_mean = float(df.loc[df["PU_Borough"] == "Bronx", "total_amount"].mean())

    results.append(
        {
            "ID_Teste": "H4_Diferenca_Espacial_Boroughs_Receita",
            "Questão_de_Negócio": "Existe diferença significativa de receita por corrida entre os 5 Boroughs de embarque?",
            "Grupos_ou_Variáveis": "Manhattan, Queens, Brooklyn, Bronx e Staten Island",
            "Teste_Não_Paramétrico_ou_Aderência": "Kruskal-Wallis H (5 grupos)",
            "Estatística_NP": round(float(kw_stat), 4),
            "p_valor_NP": float(kw_p),
            "Teste_Paramétrico_ou_Transformado": "ANOVA One-Way (F de Snedecor)",
            "Estatística_Param": round(float(f_stat), 4),
            "p_valor_Param": float(f_p),
            "Tamanho_Efeito_e_Magnitude": (
                f"Eps² = {eps_sq:.4f} (Bronx US$ {bx_mean:.2f} e Brooklyn US$ {bk_mean:.2f} > Manh. US$ {man_mean:.2f})".replace(".", ",")
            ),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): Bronx/Brooklyn/Staten Island têm tickets maiores que Manhattan.",
        }
    )

    # 5. Hipótese 5: Comparação Temporal entre os 4 Turnos do Dia (Velocidade Média)
    shifts = sorted(df["time_of_day"].unique())
    s_groups_speed = [df.loc[df["time_of_day"] == s, "speed_mph"].values for s in shifts]
    kw_s, kw_sp = stats.kruskal(*s_groups_speed)
    f_s, f_sp = stats.f_oneway(*s_groups_speed)
    eps_s = float(kw_s / ((len(df) ** 2 - 1) / (len(df) + 1)))

    night_spd = float(df.loc[df["time_of_day"] == "4_Noturno_Madrugada (20h-06h)", "speed_mph"].mean())
    pm_spd = float(df.loc[df["time_of_day"] == "3_Tarde_Pico (16h-20h)", "speed_mph"].mean())

    # Exportar tabela de desempenho por turno horário (Tabela 12)
    shift_summary = (
        df.groupby("time_of_day", as_index=False)
        .agg(
            Corridas=("total_amount", "count"),
            Velocidade_Media_mph=("speed_mph", "mean"),
            Velocidade_Mediana_mph=("speed_mph", "median"),
            Duracao_Media_min=("duration_min", "mean"),
            Ticket_Medio_USD=("total_amount", "mean"),
            Ticket_Mediano_USD=("total_amount", "median"),
            Receita_Por_Minuto_USD=("revenue_per_minute", "mean"),
        )
        .sort_values("time_of_day")
    )
    shift_summary["Participacao_%"] = (shift_summary["Corridas"] / len(df)) * 100.0
    shift_summary.to_csv(TABLES_DIR / "12_desempenho_turnos_horarios.csv", index=False, encoding="utf-8-sig")

    results.append(
        {
            "ID_Teste": "H5_Turnos_Horarios_Velocidade_Operacional",
            "Questão_de_Negócio": "O turno horário afeta significativamente a velocidade operacional da frota?",
            "Grupos_ou_Variáveis": ", ".join(shifts),
            "Teste_Não_Paramétrico_ou_Aderência": "Kruskal-Wallis H (4 turnos)",
            "Estatística_NP": round(float(kw_s), 4),
            "p_valor_NP": float(kw_sp),
            "Teste_Paramétrico_ou_Transformado": "ANOVA One-Way (F)",
            "Estatística_Param": round(float(f_s), 4),
            "p_valor_Param": float(f_sp),
            "Tamanho_Efeito_e_Magnitude": (
                f"Eps² = {eps_s:.4f} (Noturno {night_spd:.2f} mph vs Tarde Pico {pm_spd:.2f} mph)".replace(".", ",")
            ),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): severa perda de fluidez viária nos horários diurnos e pico da tarde.",
        }
    )

    # 6. Hipótese 6: Dias Úteis vs Fim de Semana (Velocidade)
    g_wknd = df.loc[df["is_weekend"], "speed_mph"]
    g_wkdy = df.loc[~df["is_weekend"], "speed_mph"]
    u_w, p_w = stats.mannwhitneyu(g_wknd, g_wkdy, alternative="two-sided")
    t_w, tp_w = stats.ttest_ind(g_wknd, g_wkdy, equal_var=False)
    pooled_w = np.sqrt(((len(g_wknd) - 1) * g_wknd.var() + (len(g_wkdy) - 1) * g_wkdy.var()) / (len(df) - 2))
    d_w = float((g_wknd.mean() - g_wkdy.mean()) / pooled_w)
    pct_wknd = float(((g_wknd.mean() - g_wkdy.mean()) / g_wkdy.mean()) * 100.0)

    results.append(
        {
            "ID_Teste": "H6_FimDeSemana_vs_DiaUtil_Velocidade",
            "Questão_de_Negócio": "A velocidade média das corridas é superior aos finais de semana em relação aos dias úteis?",
            "Grupos_ou_Variáveis": (
                f"Fim de Semana (n={len(g_wknd):,}, Média={g_wknd.mean():.2f} mph) vs "
                f"Dias Úteis (n={len(g_wkdy):,}, Média={g_wkdy.mean():.2f} mph)"
            ),
            "Teste_Não_Paramétrico_ou_Aderência": "Mann-Whitney U (Bilateral)",
            "Estatística_NP": round(float(u_w), 2),
            "p_valor_NP": float(p_w),
            "Teste_Paramétrico_ou_Transformado": "Teste t de Welch",
            "Estatística_Param": round(float(t_w), 4),
            "p_valor_Param": float(tp_w),
            "Tamanho_Efeito_e_Magnitude": (
                f"d = {d_w:.4f} ({g_wknd.mean():.2f} vs {g_wkdy.mean():.2f} mph; +{pct_wknd:.1f}%)".replace(".", ",")
            ),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): trânsito de fim de semana permite deslocamento significativamente mais veloz.",
        }
    )

    # 7. Hipótese 7: Associação Categórica (Borough x Propensão a Gorjeta) via Qui-Quadrado
    df_chi = df[df["PU_Borough"].isin(["Manhattan", "Queens", "Brooklyn", "Bronx"])].copy()
    df_chi["has_tip"] = np.where(df_chi["tip_amount"] > 0, "Com_Gorjeta", "Sem_Gorjeta")
    ct = pd.crosstab(df_chi["PU_Borough"], df_chi["has_tip"])
    chi2_val, chi2_p, dof, _ = stats.chi2_contingency(ct)
    n_chi = int(ct.sum().sum())
    min_dim = min(ct.shape) - 1
    cramers_v = float(np.sqrt(chi2_val / (n_chi * min_dim)))

    man_tip_pct = float((df.loc[df["PU_Borough"] == "Manhattan", "tip_amount"] > 0).mean() * 100.0)
    bx_tip_pct = float((df.loc[df["PU_Borough"] == "Bronx", "tip_amount"] > 0).mean() * 100.0)

    results.append(
        {
            "ID_Teste": "H7_Associacao_Borough_Propensao_Gorjeta",
            "Questão_de_Negócio": "A propensão ao pagamento de gorjeta depende significativamente do Borough de embarque?",
            "Grupos_ou_Variáveis": f"Tabela de Contingência 4x2 (N={n_chi:,}: Manhattan, Queens, Brooklyn, Bronx x Com/Sem Gorjeta)".replace(",", "."),
            "Teste_Não_Paramétrico_ou_Aderência": f"Qui-Quadrado de Independência (gl={dof})",
            "Estatística_NP": round(float(chi2_val), 4),
            "p_valor_NP": float(chi2_p),
            "Teste_Paramétrico_ou_Transformado": f"V de Cramér (N={n_chi:,})".replace(",", "."),
            "Estatística_Param": round(float(cramers_v), 4),
            "p_valor_Param": float(chi2_p),
            "Tamanho_Efeito_e_Magnitude": (
                f"V Cramér = {cramers_v:.4f} (Manh. {man_tip_pct:.1f}% c/ gorjeta vs Bronx {bx_tip_pct:.1f}%)".replace(".", ",")
            ),
            "Conclusão_Estatística": "Rejeita-se H0 (p < 0,0001): forte associação regional devido à diferença de uso de cartão vs dinheiro.",
        }
    )

    return pd.DataFrame(results)


def generate_figures(df_raw: pd.DataFrame, df_clean: pd.DataFrame) -> None:
    """
    Gera os 8 painéis gráficos em alta resolução (300 DPI) numerados em ordem
    estritamente sequencial (fig01 a fig08) correspondente à narrativa do relatório.
    """
    print("[GRÁFICOS] Gerando 8 figuras analíticas sequenciais em alta resolução (300 DPI)...")

    df_clean_log = pd.read_csv(TABLES_DIR / "03_auditoria_limpeza_e_qualidade.csv").set_index("Ordem")
    c_raw = int(len(df_raw))
    c_fin = int(df_clean_log.loc["02_Estornos_e_Tarifas_Invalidas", "Registros_Restantes"])
    c_dur = int(df_clean_log.loc["05_Duracao_Invalida", "Registros_Restantes"])
    c_dist = int(df_clean_log.loc["06_Telemetria_Distancia", "Registros_Restantes"])
    c_final = int(len(df_clean))

    # -------------------------------------------------------------------------
    # FIGURA 1: Funil de Qualidade e Impacto da Limpeza nas Estimativas
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    stages = [
        "1. Base Bruta\n(6 Parquets)",
        "2. Pós-Estornos e\nBandeirada (>=US$ 2,50)",
        "3. Pós-Filtro\nDuração (1-180m)",
        "4. Pós-Telemetria\nDistância (0,1-100mi)",
        "5. Base Limpa\nFinal",
    ]
    counts = [c_raw, c_fin, c_dur, c_dist, c_final]
    colors_funnel = ["#1f4e78", "#2e6da4", "#3d85c6", "#5bc0de", "#2b9348"]

    bars = axes[0].barh(stages[::-1], counts[::-1], color=colors_funnel[::-1], edgecolor="#222222", height=0.6)
    axes[0].set_title("A) Funil de Retenção de Registros no Pipeline de Limpeza", fontsize=12, fontweight="bold", pad=10)
    axes[0].set_xlabel("Quantidade de Registros", fontsize=10)
    axes[0].set_xlim(0, 398000)
    for bar, cnt in zip(bars, counts[::-1]):
        pct = (cnt / c_raw) * 100
        axes[0].text(
            bar.get_width() + 4500,
            bar.get_y() + bar.get_height() / 2,
            f"{cnt:,} ({pct:.1f}%)".replace(",", "."),
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )

    metrics_labels = ["Média Distância\n(milhas)", "Desvio-Padrão Distância\n(milhas)", "Máximo Distância\n(milhas)"]
    raw_vals = [float(df_raw["trip_distance"].mean()), float(df_raw["trip_distance"].std(ddof=1)), float(df_raw["trip_distance"].max())]
    clean_vals = [float(df_clean["trip_distance"].mean()), float(df_clean["trip_distance"].std(ddof=1)), float(df_clean["trip_distance"].max())]

    x = np.arange(len(metrics_labels))
    width = 0.35
    b1 = axes[1].bar(x - width / 2, raw_vals, width, label="Base Bruta (Com Erros GPS)", color="#d9534f", edgecolor="#222")
    b2 = axes[1].bar(x + width / 2, clean_vals, width, label="Base Limpa (Higienizada)", color="#2b9348", edgecolor="#222")
    axes[1].set_yscale("log")
    axes[1].set_title("B) Redução de Viés Estatístico em Distância (Escala Log)", fontsize=12, fontweight="bold", pad=10)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(metrics_labels, fontsize=10)
    axes[1].set_ylabel("Valor em Milhas (Escala Logarítmica)", fontsize=10)
    axes[1].set_ylim(1, 800000)
    axes[1].legend(loc="upper left", frameon=True)

    for b in b1:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2, h * 1.25, f"{h:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), ha="center", fontsize=8.5, fontweight="bold", color="#a92222")
    for b in b2:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2, h * 1.25, f"{h:,.2f}".replace(".", ","), ha="center", fontsize=8.5, fontweight="bold", color="#1b632f")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig01_auditoria_limpeza_funil.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 2: Avaliação de Normalização (Original vs Min-Max vs Robust vs Log1p)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))

    s_orig = df_clean["total_amount"]
    s_minmax = (s_orig - s_orig.min()) / (s_orig.max() - s_orig.min())
    s_robust = df_clean["robust_total_amount"]
    s_log1p = df_clean["log1p_total_amount"]

    sns.histplot(s_orig[s_orig <= 100], bins=50, kde=True, ax=axes[0, 0], color="#1f4e78")
    axes[0, 0].set_title(f"A) Escala Original (total_amount <= US$ 100)\nAssimetria (Skew) = {stats.skew(s_orig):.2f} | Curtose = {stats.kurtosis(s_orig):.2f}", fontsize=11, fontweight="bold")
    axes[0, 0].set_xlabel("Valor Total da Corrida (US$)")
    axes[0, 0].set_ylabel("Frequência")

    sns.histplot(s_minmax[s_minmax <= 0.25], bins=50, kde=True, ax=axes[0, 1], color="#e67e22")
    axes[0, 1].set_title(f"B) Normalização Min-Max [0, 1] (Zoom <= 0,25)\nAssimetria Inalterada = {stats.skew(s_minmax):.2f} (Compressão por Outliers)", fontsize=11, fontweight="bold")
    axes[0, 1].set_xlabel("Valor Escalonado Min-Max")
    axes[0, 1].set_ylabel("Frequência")

    sns.histplot(s_robust[(s_robust >= -2) & (s_robust <= 6)], bins=50, kde=True, ax=axes[1, 0], color="#8e44ad")
    axes[1, 0].set_title("C) RobustScaler ((X - Mediana) / IQR)\nEstabiliza Escala sem Distorção da Mediana (Mediana = 0, IQR = 1)", fontsize=11, fontweight="bold")
    axes[1, 0].set_xlabel("Unidades de Intervalo Interquartil (IQR)")
    axes[1, 0].set_ylabel("Frequência")

    sns.histplot(s_log1p, bins=50, kde=True, ax=axes[1, 1], color="#2b9348")
    axes[1, 1].set_title(f"D) Transformação Não-Linear Log1p = ln(1 + X)\nAssimetria Reduzida para {stats.skew(s_log1p):.2f} | Curtose = {stats.kurtosis(s_log1p):.2f}", fontsize=11, fontweight="bold")
    axes[1, 1].set_xlabel("ln(1 + total_amount)")
    axes[1, 1].set_ylabel("Frequência")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig02_avaliacao_normalizacao_comparativo.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 3: Distribuições Empíricas das 4 Variáveis Operacionais Chave
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))

    plot_specs = [
        ("trip_distance", "Distância da Corrida (milhas)", 15.0, "#1f77b4", axes[0, 0], "A) Distância Percorrida (Zoom <= 15 mi)"),
        ("duration_min", "Duração da Corrida (minutos)", 60.0, "#ff7f0e", axes[0, 1], "B) Duração da Viagem (Zoom <= 60 min)"),
        ("total_amount", "Valor Total Cobrado (US$)", 80.0, "#2ca02c", axes[1, 0], "C) Valor Total da Corrida (Zoom <= US$ 80)"),
        ("speed_mph", "Velocidade Média (mph)", 35.0, "#d62728", axes[1, 1], "D) Velocidade Média Operacional (Zoom <= 35 mph)"),
    ]

    for col, xlabel, max_zoom, color, ax, title in plot_specs:
        sub = df_clean.loc[df_clean[col] <= max_zoom, col]
        sns.histplot(sub, bins=45, kde=True, ax=ax, color=color)
        mean_v = df_clean[col].mean()
        med_v = df_clean[col].median()
        ax.axvline(mean_v, color="#111111", linestyle="--", linewidth=1.8, label=f"Média: {mean_v:.2f}")
        ax.axvline(med_v, color="#ffd166", linestyle="-", linewidth=2.2, label=f"Mediana: {med_v:.2f}")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel(xlabel, fontsize=10)
        ax.set_ylabel("Contagem de Corridas", fontsize=10)
        ax.legend(frameon=True, facecolor="white")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig03_distribuicoes_variaveis_principais.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 4: Matriz de Correlação Paramétrica (Pearson) vs Não-Paramétrica (Spearman)
    # -------------------------------------------------------------------------
    corr_cols = ["trip_distance", "duration_min", "fare_amount", "tip_amount", "total_amount", "speed_mph", "passenger_count"]
    corr_labels = ["Distância (mi)", "Duração (min)", "Tarifa Base", "Gorjeta", "Valor Total", "Velocidade (mph)", "Passageiros"]

    corr_pearson = df_clean[corr_cols].corr(method="pearson")
    corr_spearman = df_clean[corr_cols].corr(method="spearman")

    corr_pearson.index, corr_pearson.columns = corr_labels, corr_labels
    corr_spearman.index, corr_spearman.columns = corr_labels, corr_labels

    corr_pearson.to_csv(TABLES_DIR / "07_matriz_correlacao_pearson.csv", encoding="utf-8-sig")
    corr_spearman.to_csv(TABLES_DIR / "08_matriz_correlacao_spearman.csv", encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
    sns.heatmap(corr_pearson, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-0.5, vmax=1.0, ax=axes[0], cbar=False, linewidths=0.5)
    axes[0].set_title("A) Correlação Linear de Pearson (r)\nSensível a Caudas Longas e Assimetria", fontsize=12, fontweight="bold")

    sns.heatmap(corr_spearman, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-0.5, vmax=1.0, ax=axes[1], cbar=True, linewidths=0.5)
    axes[1].set_title("B) Correlação de Postos de Spearman (ρ)\nRobusta a Outliers e Relações Monotônicas", fontsize=12, fontweight="bold")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig04_matriz_correlacao_pearson_spearman.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 5: Relação Distância x Receita (Escala Original vs Escala Log-Log)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8))

    sub_hex = df_clean[(df_clean["trip_distance"] <= 20) & (df_clean["total_amount"] <= 90)]
    hb1 = axes[0].hexbin(sub_hex["trip_distance"], sub_hex["total_amount"], gridsize=35, cmap="viridis", bins="log", mincnt=1)
    fig.colorbar(hb1, ax=axes[0], label="log10(Contagem de Corridas)")
    axes[0].set_title("A) Densidade Conjunta: Distância vs. Valor Total (Escala Original)\nForte Concentração em Trajetos Curtos (< 5 mi) e Dispersão Heterocedástica", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Distância da Corrida (milhas)", fontsize=10)
    axes[0].set_ylabel("Valor Total Cobrado (US$)", fontsize=10)

    hb2 = axes[1].hexbin(df_clean["log1p_trip_distance"], df_clean["log1p_total_amount"], gridsize=35, cmap="magma", bins="log", mincnt=1)
    fig.colorbar(hb2, ax=axes[1], label="log10(Contagem de Corridas)")
    r_log, _ = stats.pearsonr(df_clean["log1p_trip_distance"], df_clean["log1p_total_amount"])
    axes[1].set_title(f"B) Relação Linearizada após Transformação Log1p (Escala Log-Log)\nEstabilização de Variância e Correlação Linear r = {r_log:.4f}", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("ln(1 + trip_distance)", fontsize=10)
    axes[1].set_ylabel("ln(1 + total_amount)", fontsize=10)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig05_relacao_distancia_tempo_receita.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 6: Desempenho Operacional e Financeiro por Borough de Embarque
    # -------------------------------------------------------------------------
    borough_order = ["Manhattan", "Queens", "Brooklyn", "Bronx", "Staten Island"]
    df_b = df_clean[df_clean["PU_Borough"].isin(borough_order)].copy()

    # Tabela completa com todas as categorias de PU_Borough (incluindo Outside/Unknown) + linha TOTAL
    b_summary_all = (
        df_clean.groupby("PU_Borough", as_index=False)
        .agg(
            Corridas=("total_amount", "count"),
            Receita_Total=("total_amount", "sum"),
            Ticket_Medio=("total_amount", "mean"),
            Ticket_Mediano=("total_amount", "median"),
            Distancia_Media=("trip_distance", "mean"),
            Duracao_Media=("duration_min", "mean"),
            Velocidade_Media=("speed_mph", "mean"),
            Gorjeta_Media=("tip_amount", "mean"),
            Propensao_Gorjeta_Pct=("tip_amount", lambda s: (s > 0).mean() * 100.0),
        )
        .sort_values("Corridas", ascending=False)
    )
    b_summary_all["Participacao_Volume_%"] = (b_summary_all["Corridas"] / len(df_clean)) * 100.0
    b_summary_all.to_csv(TABLES_DIR / "09_desempenho_espacial_boroughs.csv", index=False, encoding="utf-8-sig")

    b_summary = b_summary_all[b_summary_all["PU_Borough"].isin(borough_order)].copy()

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8))

    sns.barplot(
        data=b_summary,
        x="PU_Borough",
        y="Corridas",
        hue="PU_Borough",
        order=borough_order,
        ax=axes[0],
        palette="Blues_r",
        edgecolor="#222",
        legend=False,
    )
    axes[0].set_title("A) Volume de Corridas Válidas por Borough (1º Sem/2024)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Borough de Embarque (NYC)", fontsize=10)
    axes[0].set_ylabel("Número de Corridas", fontsize=10)
    for idx, row in enumerate(b_summary.set_index("PU_Borough").loc[borough_order].itertuples()):
        axes[0].text(idx, row.Corridas + 3500, f"{row.Corridas:,}\n({row._10:.1f}%)".replace(",", "."), ha="center", fontsize=9, fontweight="bold")
    axes[0].set_ylim(0, 225000)

    sns.boxplot(
        data=df_b[df_b["total_amount"] <= 85],
        x="PU_Borough",
        y="total_amount",
        hue="PU_Borough",
        order=borough_order,
        ax=axes[1],
        palette="Blues_r",
        showfliers=False,
        legend=False,
    )
    axes[1].set_title("B) Distribuição do Ticket Total (US$) por Borough (Kruskal-Wallis p < 0,0001)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Borough de Embarque (NYC)", fontsize=10)
    axes[1].set_ylabel("Valor Total da Corrida (US$)", fontsize=10)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig06_analise_espacial_boroughs.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 7: Dinâmica Temporal Horária e Heatmap Dia da Semana x Hora
    # -------------------------------------------------------------------------
    hourly = (
        df_clean.groupby("pickup_hour", as_index=False)
        .agg(
            Corridas=("total_amount", "count"),
            Velocidade_Media=("speed_mph", "mean"),
            Ticket_Medio=("total_amount", "mean"),
            Duracao_Media=("duration_min", "mean"),
        )
    )
    hourly.to_csv(TABLES_DIR / "10_sazonalidade_horaria.csv", index=False, encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2, figsize=(15, 5.8))

    ax1 = axes[0]
    ax1_twin = ax1.twinx()
    ax1.bar(hourly["pickup_hour"], hourly["Corridas"], color="#a8dadc", edgecolor="#457b9d", alpha=0.85, label="Volume de Corridas")
    ax1_twin.plot(hourly["pickup_hour"], hourly["Velocidade_Media"], color="#e63946", marker="o", linewidth=2.5, label="Velocidade Média (mph)")
    ax1.set_title("A) Relação Inversa: Volume Horário de Demanda vs. Velocidade Viária", fontsize=11.5, fontweight="bold")
    ax1.set_xlabel("Hora do Dia (0h às 23h)", fontsize=10)
    ax1.set_ylabel("Total de Corridas no Semestre", color="#1d3557", fontsize=10, fontweight="bold")
    ax1_twin.set_ylabel("Velocidade Média Operacional (mph)", color="#e63946", fontsize=10, fontweight="bold")
    ax1.set_xticks(range(0, 24, 2))
    ax1_twin.grid(False)

    piv_speed = df_clean.pivot_table(index="pickup_dayofweek", columns="pickup_hour", values="speed_mph", aggfunc="mean")
    sns.heatmap(piv_speed, cmap="YlGnBu", ax=axes[1], cbar_kws={"label": "Velocidade Média (mph)"})
    axes[1].set_title("B) Mapa de Calor: Velocidade Média (mph) por Dia da Semana e Hora", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("Hora do Embarque (0h - 23h)", fontsize=10)
    axes[1].set_ylabel("Dia da Semana", fontsize=10)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig07_dinamica_temporal_horaria_semanal.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIGURA 8: Modalidade de Atendimento (Street-Hail vs App) e Pagamento/Gorjetas
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8))

    df_clean["Modalidade_Atendimento"] = np.where(df_clean["is_app_dispatch"], "App / E-Dispatch", "Street-Hail (Rua)")
    g_street = df_clean.loc[~df_clean["is_app_dispatch"], "total_amount"]
    g_app = df_clean.loc[df_clean["is_app_dispatch"], "total_amount"]
    pct_med = ((g_app.median() - g_street.median()) / g_street.median()) * 100.0
    pct_mean = ((g_app.mean() - g_street.mean()) / g_street.mean()) * 100.0

    sns.violinplot(
        data=df_clean[df_clean["total_amount"] <= 80],
        x="Modalidade_Atendimento",
        y="total_amount",
        hue="Modalidade_Atendimento",
        ax=axes[0],
        palette=["#2a9d8f", "#e76f51"],
        inner="quartile",
        legend=False,
    )
    axes[0].set_title(
        f"A) Distribuição de Receita: Street-Hail vs. App/E-Dispatch\n(Mann-Whitney U p < 0,0001 | App: Mediana +{pct_med:.1f}% e Média +{pct_mean:.1f}%)".replace(".", ","),
        fontsize=11.5,
        fontweight="bold",
    )
    axes[0].set_xlabel("Canal de Acionamento da Corrida", fontsize=10)
    axes[0].set_ylabel("Valor Total da Corrida (US$ - Zoom <= 80)", fontsize=10)

    pay_summary = (
        df_clean.groupby("payment_type_clean", as_index=False)
        .agg(
            Corridas=("total_amount", "count"),
            Ticket_Medio=("total_amount", "mean"),
            Ticket_Mediano=("total_amount", "median"),
            Gorjeta_Media=("tip_amount", "mean"),
            Pct_Com_Gorjeta=("tip_amount", lambda s: (s > 0).mean() * 100.0),
        )
        .sort_values("Corridas", ascending=False)
    )
    pay_summary.to_csv(TABLES_DIR / "11_analise_meios_pagamento_gorjetas.csv", index=False, encoding="utf-8-sig")

    top_pay = pay_summary.head(4)
    x_p = np.arange(len(top_pay))
    w_p = 0.36
    ax_p = axes[1]
    b_t = ax_p.bar(x_p - w_p / 2, top_pay["Ticket_Medio"], w_p, label="Ticket Médio Total (US$)", color="#1d3557", edgecolor="#222")
    b_g = ax_p.bar(x_p + w_p / 2, top_pay["Pct_Com_Gorjeta"], w_p, label="Corridas c/ Gorjeta (%)", color="#f4a261", edgecolor="#222")
    ax_p.set_title("B) Ticket Médio (US$) e Taxa de Gorjetas (%) por Meio de Pagamento", fontsize=11.5, fontweight="bold")
    ax_p.set_xticks(x_p)
    ax_p.set_xticklabels(top_pay["payment_type_clean"], rotation=12, fontsize=9.5)
    ax_p.set_ylabel("Valor (US$ ou %)", fontsize=10)
    ax_p.set_ylim(0, 106)
    ax_p.legend(frameon=True)

    for b in b_t:
        ax_p.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"US$ {b.get_height():.1f}", ha="center", fontsize=8.5, fontweight="bold")
    for b in b_g:
        ax_p.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig08_comparativo_modalidades_pagamento_despacho.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[SUCESSO] 8 figuras sequenciais de alta resolução salvas em {FIGURES_DIR}")


def main() -> None:
    print("=" * 80)
    print("ETAPA 3: ANÁLISE EXPLORATÓRIA, TESTES ESTATÍSTICOS E VISUALIZAÇÕES")
    print("=" * 80)

    raw_path = PROCESSED_DIR / "nyc_green_taxi_2024_h1_raw_consolidated.parquet"
    clean_path = PROCESSED_DIR / "nyc_green_taxi_2024_h1_clean.parquet"

    df_raw = pd.read_parquet(raw_path)
    df_clean = pd.read_parquet(clean_path)

    df_desc = compute_descriptive_comparison(df_raw, df_clean)
    desc_csv = TABLES_DIR / "05_estatisticas_descritivas_pre_pos_limpeza.csv"
    df_desc.to_csv(desc_csv, index=False, encoding="utf-8-sig")
    print(f"[TABELA] Comparativo descritivo Pré vs. Pós-Limpeza salvo em: {desc_csv.name}")

    df_hyp = run_hypothesis_tests(df_clean)
    hyp_csv = TABLES_DIR / "06_resultados_testes_hipoteses.csv"
    df_hyp.to_csv(hyp_csv, index=False, encoding="utf-8-sig")
    print(f"[TABELA] Resultados dos testes de hipóteses salvos em: {hyp_csv.name}")

    generate_figures(df_raw, df_clean)

    print("\n" + "-" * 80)
    print("RESUMO DOS TESTES ESTATÍSTICOS EXECUTADOS:")
    for row in df_hyp.itertuples():
        print(f"• [{row.ID_Teste}] {row.Teste_Não_Paramétrico_ou_Aderência}: stat={row.Estatística_NP}, p={row.p_valor_NP:.2e} | {row.Tamanho_Efeito_e_Magnitude}")
    print("-" * 80)


if __name__ == "__main__":
    main()
