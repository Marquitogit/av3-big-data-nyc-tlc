"""
04_gerar_relatorio_pdf.py
-------------------------
Trabalho Avaliativo AV3 - Análises de Negócios com Uso de Big Data
Autor: Marcos Henrique Silva Castro dos Santos

Etapa 4: Geração Automatizada do Relatório Técnico Final em PDF.
Incorpora identificação da disciplina, autor único, links clicáveis (GitHub, Vídeo e Dataset),
6 tabelas numeradas e intituladas (Tabelas 1 a 6) e 8 painéis gráficos em alta resolução (300 DPI)
dispostos em ordem estritamente sequencial (Figuras 1 a 8).
"""

from pathlib import Path
from fpdf import FPDF

# ==============================================================================
# CONFIGURAÇÃO DA EQUIPE E LINKS DE ENTREGA
# ==============================================================================
CONFIG_EQUIPE = {
    "titulo_projeto": (
        "Eficiência Operacional, Dinâmica Tarifária e Qualidade de Dados no Transporte "
        "Urbano de Nova York: Uma Investigação Estatística com Big Data (NYC TLC 2024)"
    ),
    "disciplina": "Análises de Negócios com Uso de Big Data — Trabalho Avaliativo AV3",
    "data_entrega": "Novembro / Dezembro de 2026",
    "integrantes": [
        "1. Marcos Henrique Silva Castro dos Santos",
        "2. Henrique Bastos Gomes",
        "3. Marcelo Bastos Gomes",
    ],
    "link_github": "https://github.com/Marquitogit/av3-big-data-nyc-tlc",
    "link_video": "https://youtu.be/INSIRA-O-LINK-DO-SEU-VIDEO-AQUI",
    "link_dataset": "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page",
}

BASE_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = BASE_DIR / "results" / "figures"
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


class RelatorioAV3PDF(FPDF):
    def __init__(self) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=15)
        self._setup_fonts()

    def _setup_fonts(self) -> None:
        win_fonts = Path("C:/Windows/Fonts")
        reg = win_fonts / "arial.ttf"
        bold = win_fonts / "arialbd.ttf"
        ital = win_fonts / "ariali.ttf"

        if reg.exists() and bold.exists() and ital.exists():
            self.add_font("ArialUni", "", str(reg))
            self.add_font("ArialUni", "B", str(bold))
            self.add_font("ArialUni", "I", str(ital))
            self.font_family_main = "ArialUni"
        else:
            self.font_family_main = "Helvetica"

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font(self.font_family_main, "I", 8.0)
        self.set_text_color(95, 95, 95)
        self.cell(
            0,
            5.5,
            "Trabalho Avaliativo AV3 — Análises de Negócios com Uso de Big Data | Marcos Santos, Henrique Gomes e Marcelo Gomes",
            align="L",
        )
        self.ln(5.5)
        self.set_draw_color(200, 200, 200)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(3.5)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font(self.font_family_main, "I", 8.2)
        self.set_text_color(110, 110, 110)
        self.cell(0, 7, f"Página {self.page_no()}/{{nb}}", align="C")

    def section_title(self, num_str: str, title: str) -> None:
        if self.get_y() > 242:
            self.add_page()
        self.ln(2.2)
        self.set_fill_color(24, 58, 90)
        self.set_text_color(255, 255, 255)
        self.set_font(self.font_family_main, "B", 11.0)
        self.cell(0, 7.5, f"  {num_str}. {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2.0)
        self.set_text_color(25, 25, 25)

    def subsection_title(self, title: str) -> None:
        if self.get_y() > 250:
            self.add_page()
        self.ln(1.2)
        self.set_text_color(24, 58, 90)
        self.set_font(self.font_family_main, "B", 10.0)
        self.cell(0, 5.8, title, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(25, 25, 25)
        self.ln(0.8)

    def body_text(self, text: str) -> None:
        self.set_font(self.font_family_main, "", 9.4)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 4.8, text)
        self.ln(1.4)

    def bullet_item(self, bold_prefix: str, text: str) -> None:
        self.set_font(self.font_family_main, "B", 9.2)
        self.set_text_color(24, 58, 90)
        self.write(4.7, f"  • {bold_prefix}: ")
        self.set_font(self.font_family_main, "", 9.2)
        self.set_text_color(30, 30, 30)
        self.write(4.7, text + "\n")
        self.ln(0.8)

    def render_table(
        self,
        caption: str,
        headers: list[str],
        rows: list[list[str]],
        col_widths: list[float],
        aligns: list[str] | None = None,
    ) -> None:
        if aligns is None:
            aligns = ["L"] + ["C"] * (len(headers) - 1)

        est_height = 11.5 + len(rows) * 5.3
        if self.get_y() + est_height > 276:
            self.add_page()

        # Legenda numerada acima da tabela
        self.set_font(self.font_family_main, "B", 8.6)
        self.set_text_color(24, 58, 90)
        self.cell(0, 5.2, caption, new_x="LMARGIN", new_y="NEXT")
        self.ln(0.5)

        self.set_fill_color(38, 78, 118)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(180, 180, 180)
        self.set_font(self.font_family_main, "B", 7.9)
        for h, w, al in zip(headers, col_widths, aligns):
            self.cell(w, 6.0, h, border=1, align=al, fill=True)
        self.ln()

        self.set_font(self.font_family_main, "", 7.7)
        self.set_text_color(25, 25, 25)
        for idx, row in enumerate(rows):
            fill = idx % 2 == 1
            if fill:
                self.set_fill_color(242, 246, 250)
            else:
                self.set_fill_color(255, 255, 255)
            if str(row[0]).upper().startswith("TOTAL"):
                self.set_font(self.font_family_main, "B", 7.7)
                self.set_fill_color(225, 236, 247)
                fill = True
            for val, w, al in zip(row, col_widths, aligns):
                self.cell(w, 5.3, str(val), border=1, align=al, fill=fill)
            self.ln()
            self.set_font(self.font_family_main, "", 7.7)
        self.ln(2.0)

    def add_figure(self, filename: str, caption: str, width: float = 172.0, est_h: float = 72.0) -> None:
        img_path = FIGURES_DIR / filename
        if not img_path.exists():
            return
        if self.get_y() + est_h > 274:
            self.add_page()
        x_pos = (210.0 - width) / 2.0
        self.image(str(img_path), x=x_pos, w=width)
        self.ln(1.2)
        self.set_font(self.font_family_main, "I", 8.0)
        self.set_text_color(75, 75, 75)
        self.multi_cell(0, 4.1, caption, align="C")
        self.set_text_color(25, 25, 25)
        self.ln(2.0)


def build_pdf() -> Path:
    pdf = RelatorioAV3PDF()
    pdf.alias_nb_pages()
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    # ==========================================================================
    # CAPA / CABEÇALHO EXECUTIVO E LINKS CLICÁVEIS OBRIGATÓRIOS
    # ==========================================================================
    pdf.set_fill_color(18, 43, 69)
    pdf.rect(15, 13, 180, 33, style="F")
    pdf.set_y(16.5)
    pdf.set_font(pdf.font_family_main, "B", 9.8)
    pdf.set_text_color(168, 218, 220)
    pdf.cell(0, 5.2, CONFIG_EQUIPE["disciplina"].upper(), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1.2)
    pdf.set_font(pdf.font_family_main, "B", 12.6)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(0, 6.0, CONFIG_EQUIPE["titulo_projeto"], align="C")

    pdf.set_y(49)
    pdf.set_fill_color(244, 247, 250)
    pdf.set_draw_color(190, 205, 220)
    pdf.rect(15, 48, 180, 30, style="DF")

    pdf.set_xy(18, 49.8)
    pdf.set_font(pdf.font_family_main, "B", 9.2)
    pdf.set_text_color(24, 58, 90)
    pdf.cell(0, 4.8, "Integrantes do Grupo:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(18)
    pdf.set_font(pdf.font_family_main, "B", 8.9)
    pdf.set_text_color(20, 20, 20)
    pdf.cell(0, 4.8, "  " + "   |   ".join(CONFIG_EQUIPE["integrantes"]), new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(18)
    pdf.set_font(pdf.font_family_main, "B", 9.0)
    pdf.set_text_color(24, 58, 90)
    pdf.write(4.8, "Repositório no GitHub (Link Clicável): ")
    pdf.set_font(pdf.font_family_main, "U", 9.0)
    pdf.set_text_color(0, 86, 179)
    pdf.write(4.8, CONFIG_EQUIPE["link_github"] + "\n", link=CONFIG_EQUIPE["link_github"])

    pdf.set_x(18)
    pdf.set_font(pdf.font_family_main, "B", 9.0)
    pdf.set_text_color(24, 58, 90)
    pdf.write(4.8, "Vídeo de Apresentação (Link Clicável): ")
    pdf.set_font(pdf.font_family_main, "U", 9.0)
    pdf.set_text_color(0, 86, 179)
    pdf.write(4.8, CONFIG_EQUIPE["link_video"] + "\n", link=CONFIG_EQUIPE["link_video"])

    pdf.set_x(18)
    pdf.set_font(pdf.font_family_main, "B", 9.0)
    pdf.set_text_color(24, 58, 90)
    pdf.write(4.8, "Fonte Oficial do Dataset (NYC TLC): ")
    pdf.set_font(pdf.font_family_main, "U", 9.0)
    pdf.set_text_color(0, 86, 179)
    pdf.write(4.8, CONFIG_EQUIPE["link_dataset"] + "\n", link=CONFIG_EQUIPE["link_dataset"])

    pdf.set_y(80)

    # ==========================================================================
    # SEÇÃO 1: CONTEXTUALIZAÇÃO, ORIGEM DOS DADOS E PROBLEMA DE NEGÓCIO
    # ==========================================================================
    pdf.section_title("1", "Contextualização, Origem da Base e Problema de Negócio")
    pdf.body_text(
        "A gestão moderna de frotas e mobilidade urbana baseia-se em grandes volumes de dados telemétricos "
        "capturados por taxímetros digitais, sensores GPS e plataformas de acionamento via aplicativo (e-dispatch). "
        "Contudo, bases transacionais reais sofrem com falhas severas de qualidade — como erros de odômetro, "
        "relógios embarcados descalibrados, estornos contábeis lançados em partida dobrada, testes de bancada "
        "abaixo da bandeirada mínima e metadados ausentes — que enviesam indicadores financeiros e operacionais "
        "quando analisados sem preparação rigorosa."
    )
    pdf.body_text(
        "Neste estudo, investiga-se a operação oficial da frota de Green Taxis (Boro Taxis) da cidade de Nova York "
        "durante todo o 1º Semestre de 2024 (Janeiro a Junho de 2024), disponibilizada pela New York City Taxi & "
        "Limousine Commission (NYC TLC). O problema central de negócio e gestão investigado consiste em: "
        "(i) quantificar como as anomalias da base bruta distorcem as estimativas paramétricas da operação; e "
        "(ii) determinar estatisticamente como a região geográfica (Borough), o turno horário, o canal de "
        "acionamento (Street-Hail na rua vs. App/E-Dispatch) e o meio de pagamento impactam o faturamento por "
        "corrida, a velocidade operacional da frota e a propensão ao pagamento de gorjetas."
    )

    pdf.subsection_title("1.1. Auditoria Volumétrica e Arquivos .parquet Utilizados")
    pdf.body_text(
        "Priorizou-se o formato nativo .parquet em grande volume (> 50.000 registros). Foram obtidos e "
        "consolidados os 6 arquivos mensais .parquet oficiais da NYC TLC (green_tripdata_2024-01.parquet a "
        "2024-06.parquet, acessados em 23/11/2026) acompanhados da tabela oficial de zonas geográficas "
        "(taxi_zone_lookup.csv, 265 zonas). A Tabela 1 detalha a volumetria bruta e o volume efetivamente processado."
    )

    vol_headers = ["Arquivo Oficial (.parquet)", "Período", "Registros", "Variáveis", "Disco (MB)", "RAM (MB)"]
    vol_rows = [
        ["green_tripdata_2024-01.parquet", "Jan/2024", "56.551", "20", "1,30 MB", "9,41 MB"],
        ["green_tripdata_2024-02.parquet", "Fev/2024", "53.577", "20", "1,22 MB", "8,91 MB"],
        ["green_tripdata_2024-03.parquet", "Mar/2024", "57.457", "20", "1,31 MB", "9,56 MB"],
        ["green_tripdata_2024-04.parquet", "Abr/2024", "56.471", "20", "1,28 MB", "9,39 MB"],
        ["green_tripdata_2024-05.parquet", "Mai/2024", "61.003", "20", "1,39 MB", "10,15 MB"],
        ["green_tripdata_2024-06.parquet", "Jun/2024", "54.748", "20", "1,26 MB", "9,11 MB"],
        ["TOTAL BRUTO (6 Parquets s/ join)", "1º Sem/2024", "339.807", "20 originais", "7,77 MB", "56,53 MB"],
        ["TOTAL BRUTO CONSOLIDADO (+ zonas)", "1º Sem/2024", "339.807", "28 (c/ zonas)", "9,00 MB", "102,71 MB"],
        ["TOTAL LIMPO EFETIVAMENTE PROCESSADO", "1º Sem/2024", "315.020 (92,71%)", "50 (final)", "19,02 MB", "171,63 MB"],
    ]
    pdf.render_table(
        "Tabela 1: Auditoria volumétrica dos arquivos .parquet originais, base bruta consolidada e volume final processado.",
        vol_headers,
        vol_rows,
        [66, 23, 29, 24, 19, 19],
    )

    # ==========================================================================
    # SEÇÃO 2: AUDITORIA DE QUALIDADE, LIMPEZA E PREPARAÇÃO DOS DADOS
    # ==========================================================================
    pdf.section_title("2", "Análise Exploratória de Qualidade, Limpeza e Preparação")
    pdf.body_text(
        "A auditoria diagnóstica da base bruta (339.807 registros) revelou 8 classes de problemas reais de qualidade. "
        "Na Tabela 2, separamos claramente os registros removidos por invalidez física/contábil (24.787 registros ou "
        "7,29% da base) dos registros tratados/imputados e retidos na base limpa (16.432 registros ou 4,84%):"
    )

    clean_headers = ["Etapa / Problema Identificado", "Procedimento Técnico Aplicado", "Removidos", "Tratados", "Restantes"]
    clean_rows = [
        ["1. Coluna ehail_fee 100% nula", "Exclusão vertical da coluna depreciada (variância zero)", "0 (1 col)", "339.807", "339.807"],
        ["2. Estornos (+/-) e tarifa < US$ 2,50", "Remoção dos pares de estorno e tarifas < US$ 2,50", "2.631", "0", "337.176"],
        ["3. Duplicatas exatas/lógicas", "Auditoria de chave composta (0 duplicatas pós-estorno)", "0", "0", "337.176"],
        ["4. Timestamps fora de Jan-Jun/24", "Filtro para 1º Sem/2024 (remove datas de 2008/2009)", "4", "0", "337.172"],
        ["5. Duração inválida (<1m ou >180m)", "Filtro operacional: 1,0 <= duration_min <= 180,0 min", "9.944", "0", "327.228"],
        ["6. Erro GPS distância (<0,1 ou >100m)", "Remoção de zeros e saltos GPS (até 201.421,68 milhas)", "11.955", "0", "315.273"],
        ["7. Velocidade inviável (<1 ou >80mph)", "Filtro físico urbano (1 a 80 mph) e tarifa <= US$ 500", "253", "0", "315.020"],
        ["8. Missing App (13.626) e domínio", "Categoria 'App/E-Dispatch', mediana=1 pass. e cap=6", "0", "16.432", "315.020"],
        ["TOTAL DO FUNIL DE PREPARAÇÃO", "Retenção de 92,71% dos registros (339.807 - 24.787)", "24.787", "16.432", "315.020"],
    ]
    pdf.render_table(
        "Tabela 2: Funil auditável de limpeza e preparação de dados (registros removidos vs. registros imputados/retidos).",
        clean_headers,
        clean_rows,
        [52, 74, 18, 18, 18],
        aligns=["L", "L", "C", "C", "C"],
    )

    pdf.body_text(
        "Duas prevenções de erro merecem destaque na Etapa 2: (1) a base bruta continha 1.168 pares (2.336 linhas) "
        "de estornos em partida dobrada (uma linha negativa de disputa/cancelamento e seu espelho positivo idêntico "
        "em data, hora, local e distância), além de 79 transações de teste técnico com tarifa entre US$ 0,01 e "
        "US$ 2,49 (abaixo da bandeirada mínima regulamentar da NYC TLC de US$ 2,50). Filtrar apenas valores > 0 "
        "manteria a perna positiva das corridas estornadas e os testes de 1 centavo. Nosso pipeline eliminou ambos."
    )

    pdf.add_figure(
        "fig01_auditoria_limpeza_funil.png",
        "Figura 1: (A) Funil de retenção de registros na preparação (315.020 retidos; 92,71%); (B) Redução drástica de viés na média (-83,3%) e no desvio-padrão (-99,7%) da distância após remoção de erros de telemetria GPS (gerado por src/03_analise_estatistica.py).",
    )

    pdf.subsection_title("2.1. Impacto Quantitativo da Limpeza nas Estimativas Estatísticas")
    pdf.body_text(
        "A Tabela 3 demonstra o impacto dos outliers de sensores sobre as medidas paramétricas da base bruta: em "
        "trip_distance, 141 registros corrompidos (chegando a 201.421,68 milhas) inflavam a média bruta para 17,20 "
        "milhas e o desvio-padrão para 963,20 milhas (curtose de 17.837,48). Após a limpeza, a média real cai para "
        "2,88 milhas (DP = 2,95 milhas) e o mínimo de tarifa base passa de -US$ 450,00 para US$ 2,58."
    )

    desc_headers = ["Variável", "Estágio da Base", "Média", "Desvio-Padrão", "Mediana", "IQR", "Mínimo", "Máximo", "Skewness"]
    desc_rows = [
        ["Distância (mi)", "Bruta (N=339.807)", "17,20", "963,20", "1,83", "2,08", "0,00", "201.421,68", "115,36"],
        ["Distância (mi)", "Limpa (N=315.020)", "2,88", "2,95", "1,95", "2,08", "0,10", "76,31", "3,81"],
        ["Duração (min)", "Bruta (N=339.807)", "18,86", "76,54", "11,77", "10,50", "0,00", "1.439,87", "17,01"],
        ["Duração (min)", "Limpa (N=315.020)", "14,55", "10,93", "11,95", "9,97", "1,00", "179,47", "3,52"],
        ["Tarifa Base (US$)", "Bruta (N=339.807)", "17,71", "15,69", "13,50", "11,20", "-450,00", "1.422,60", "9,33"],
        ["Tarifa Base (US$)", "Limpa (N=315.020)", "17,40", "13,47", "13,50", "9,80", "2,58", "327,00", "4,14"],
        ["Valor Total (US$)", "Bruta (N=339.807)", "23,47", "17,78", "19,00", "13,91", "-451,00", "1.424,10", "7,10"],
        ["Valor Total (US$)", "Limpa (N=315.020)", "23,34", "15,88", "18,96", "13,70", "3,80", "401,00", "3,59"],
        ["Gorjeta (US$)", "Bruta (N=339.807)", "2,47", "3,24", "2,00", "3,74", "-65,00", "343,24", "9,46"],
        ["Gorjeta (US$)", "Limpa (N=315.020)", "2,56", "3,14", "2,10", "3,83", "0,00", "343,24", "9,35"],
    ]
    pdf.render_table(
        "Tabela 3: Comparativo das estatísticas descritivas paramétricas e não-paramétricas antes e após a limpeza.",
        desc_headers,
        desc_rows,
        [27, 31, 16, 22, 16, 15, 17, 20, 16],
    )

    # ==========================================================================
    # SEÇÃO 3: AVALIAÇÃO DA NECESSIDADE DE NORMALIZAÇÃO E PADRONIZAÇÃO
    # ==========================================================================
    pdf.section_title("3", "Avaliação Matemática da Necessidade de Normalização")
    pdf.body_text(
        "Para avaliar rigorosamente a necessidade de normalização, testamos 5 formulações sobre as variáveis "
        "contínuas da base limpa (N = 315.020): (1) Escala Original; (2) Min-Max [0, 1]; (3) Padronização Z-Score; "
        "(4) RobustScaler baseado em Mediana e IQR; e (5) Transformação Não-Linear Logarítmica Log1p = ln(1 + X)."
    )

    norm_headers = ["Variável", "Técnica Aplicada", "Média", "DP", "Mediana", "IQR", "Assimetria", "Curtose", "Estat. KS"]
    norm_rows = [
        ["total_amount", "1. Escala Original (US$)", "23,3417", "15,8768", "18,9600", "13,7000", "3,5909", "26,9818", "0,1542"],
        ["total_amount", "2. Min-Max [0, 1]", "0,0492", "0,0400", "0,0382", "0,0345", "3,5909", "26,9818", "0,1542"],
        ["total_amount", "3. Z-Score ((X - μ)/σ)", "0,0000", "1,0000", "-0,2760", "0,8629", "3,5909", "26,9818", "0,1542"],
        ["total_amount", "4. RobustScaler ((X-Med)/IQR)", "0,3198", "1,1589", "0,0000", "1,0000", "3,5909", "26,9818", "0,1542"],
        ["total_amount", "5. Log1p = ln(1 + X)", "3,0520", "0,4999", "2,9937", "0,6553", "0,6494", "0,6420", "0,0486"],
        ["trip_distance", "1. Escala Original (milhas)", "2,8773", "2,9509", "1,9500", "2,0800", "3,8062", "26,4509", "0,1962"],
        ["trip_distance", "5. Log1p = ln(1 + X)", "1,1858", "0,5325", "1,0818", "0,6525", "0,9737", "1,0079", "0,0818"],
        ["duration_min", "1. Escala Original (minutos)", "14,5478", "10,9345", "11,9500", "9,9667", "3,5190", "25,4608", "0,1386"],
        ["duration_min", "5. Log1p = ln(1 + X)", "2,5669", "0,5833", "2,5611", "0,7513", "0,1458", "0,3623", "0,0156"],
    ]
    pdf.render_table(
        "Tabela 4: Avaliação quantitativa do efeito das técnicas de normalização e transformação sobre assimetria, curtose e KS.",
        norm_headers,
        norm_rows,
        [23, 45, 16, 15, 16, 15, 18, 17, 15],
        aligns=["L", "L", "C", "C", "C", "C", "C", "C", "C"],
    )

    pdf.body_text(
        "Conclusão Metodológica sobre Normalização: Conforme demonstrado na Tabela 4 e na Figura 2, transformações "
        "lineares (Min-Max, Z-Score e RobustScaler) alteram apenas a posição e a escala dos dados, mantendo "
        "exatamente a mesma assimetria (Skewness = 3,5909) e curtose (26,9818). Além disso, o Min-Max mostra-se "
        "inadequado por comprimir 75% das corridas no intervalo [0,00; 0,05] devido às viagens longas até US$ 401. "
        "Portanto: (a) para interpretação gerencial direta e testes não-paramétricos de postos (Mann-Whitney, "
        "Kruskal-Wallis e Spearman, que são invariantes a transformações monotônicas), preserva-se a Escala "
        "Original; (b) para padronização multivariada resistente a outliers, o RobustScaler (IQR) é superior ao "
        "Min-Max e ao Z-Score; e (c) quando o objetivo é reduzir a assimetria e estabilizar a variância para "
        "correlação linear paramétrica, a transformação não-linear Log1p é indispensável, reduzindo a assimetria "
        "de duration_min em 95,9% (de 3,52 para 0,15) e de total_amount em 81,9% (de 3,59 para 0,65)."
    )

    pdf.add_figure(
        "fig02_avaliacao_normalizacao_comparativo.png",
        "Figura 2: Comparação empírica das distribuições de total_amount sob Escala Original, Min-Max, RobustScaler (IQR) e Transformação Log1p (gerado por src/03_analise_estatistica.py).",
        width=162.0,
        est_h=116.0,
    )

    pdf.add_figure(
        "fig03_distribuicoes_variaveis_principais.png",
        "Figura 3: Distribuições empíricas pós-limpeza das 4 variáveis operacionais centrais, evidenciando a assimetria positiva (Média > Mediana) típica de processos logísticos urbanos (gerado por src/03_analise_estatistica.py).",
        width=162.0,
        est_h=116.0,
    )

    # ==========================================================================
    # SEÇÃO 4: ANÁLISES ESTATÍSTICAS, TESTES DE HIPÓTESES E INTERPRETAÇÃO
    # ==========================================================================
    pdf.section_title("4", "Análises Estatísticas, Testes de Hipóteses e Resultados")
    pdf.body_text(
        "Como os testes de aderência à normalidade (Kolmogorov-Smirnov e D'Agostino-Pearson na população limpa "
        "N = 315.020, bem como Shapiro-Wilk em amostra estratificada por mês de n = 5.000 registros, justificada "
        "pelo limite algorítmico de calibração de scipy.stats.shapiro para N > 5.000) rejeitaram a hipótese nula "
        "de normalidade estrita (p < 0,0001), adotou-se uma estratégia inferencial dupla: cada hipótese de negócio "
        "foi avaliada simultaneamente por um teste não-paramétrico de postos (Mann-Whitney U, Kruskal-Wallis H, "
        "Spearman ρ, Qui-Quadrado χ²) e por seu equivalente paramétrico amparado no Teorema Central do Limite "
        "(Teste t de Welch e ANOVA One-Way), reportando o tamanho de efeito (d de Cohen, Epsilon² e V de Cramér)."
    )

    hyp_headers = ["Hipótese Investigada", "Teste Não-Paramétrico", "Teste Paramétrico", "p-valor", "Tamanho de Efeito / Resultado"]
    hyp_rows = [
        ["H1. Normalidade (4 variáveis)", "KS / D'Agostino (N=315k)", "Shapiro Log1p (n=5k)", "< 0,0001", "Log1p reduz Skew de 3,52 para 0,15"],
        ["H2. Receita: App vs. Rua", "Mann-Whitney U = 2,73e9", "Welch t = 51,46", "< 0,0001", "d = 0,5366 (+US$ 8,47 / +36,9% no App)"],
        ["H3. Distância: App vs. Rua", "Mann-Whitney U = 2,68e9", "Welch t = 51,72", "< 0,0001", "d = 0,6829 (+2,00 mi / +71,5% no App)"],
        ["H4. Receita entre 5 Boroughs", "Kruskal-Wallis H = 4.586,1", "ANOVA F = 1.869,9", "< 0,0001", "Eps² = 0,0146 (Bronx/Brooklyn > Manh.)"],
        ["H5. Velocidade (4 Turnos)", "Kruskal-Wallis H = 13.510,2", "ANOVA F = 3.906,5", "< 0,0001", "Eps² = 0,0429 (Noturno 13,39 vs Pico 10,73)"],
        ["H6. Velocidade: FDS vs. Útil", "Mann-Whitney U = 1,06e10", "Welch t = 52,72", "< 0,0001", "d = 0,2295 (12,42 vs 11,21 mph; +10,8%)"],
        ["H7. Borough x Gorjeta (>0)", "Qui-Quadrado χ² = 12.249,1", "gl = 3 (N = 314.744)", "< 0,0001", "V Cramér = 0,1973 (Manh 70,7% vs Bx 28,1%)"],
    ]
    pdf.render_table(
        "Tabela 5: Síntese dos testes de hipóteses não-paramétricos e paramétricos executados sobre a base limpa (N = 315.020).",
        hyp_headers,
        hyp_rows,
        [37, 37, 32, 16, 58],
        aligns=["L", "C", "C", "C", "L"],
    )

    pdf.subsection_title("4.1. Estrutura de Correlação Multivariada: Pearson (r) vs. Spearman (ρ) vs. Log-Log")
    pdf.body_text(
        "A comparação entre as matrizes de Pearson e Spearman (Figura 4) revela que a relação entre Duração da "
        "viagem e Tarifa Base é substancialmente mais forte na correlação monotônica de postos de Spearman "
        "(ρ = 0,9340) do que na correlação linear de Pearson (r = 0,8351), pois o trânsito lento em horários de "
        "pico introduz não-linearidades que reduzem o coeficiente linear. Já entre Distância e Valor Total, ambas "
        "confirmam forte associação positiva (r = 0,8936; ρ = 0,8997; p < 0,0001), que sobe para r = 0,9086 quando "
        "linearizada na escala Log-Log via transformação Log1p (Figura 5). Por outro lado, o número de passageiros "
        "apresenta correlação praticamente nula com o valor da corrida (r = 0,0092; ρ = 0,0137), comprovando que "
        "a tarifa da NYC TLC independe da ocupação do veículo."
    )

    pdf.add_figure(
        "fig04_matriz_correlacao_pearson_spearman.png",
        "Figura 4: Matrizes de correlação paramétrica de Pearson (r) e não-paramétrica de Spearman (ρ) sobre os 315.020 registros válidos (gerado por src/03_analise_estatistica.py).",
    )

    pdf.add_figure(
        "fig05_relacao_distancia_tempo_receita.png",
        "Figura 5: Densidade conjunta Hexbin entre Distância e Valor Total na escala original (heterocedástica) vs. escala transformada Log1p (linearizada com r = 0,9086) (gerado por src/03_analise_estatistica.py).",
    )

    pdf.subsection_title("4.2. Assimetria Espacial entre os Boroughs e Dinâmica por Turno Horário")
    pdf.body_text(
        "A análise espacial (Tabela 6 e Figura 6) demonstra forte concentração do volume de embarques da frota "
        "Green Taxi em Manhattan (Upper Manhattan: 192.179 corridas ou 61,01% do total, gerando US$ 4,17 milhões), "
        "seguido por Queens (77.469 corridas; 24,59%; US$ 1,88 milhão), Brooklyn (41.876 corridas; 13,29%; US$ 1,20 "
        "milhão), Bronx (3.220 corridas; 1,02%; US$ 94,96 mil), Zonas Externas/Outros (264 corridas; 0,08%) e Staten "
        "Island (12 corridas; 0,004%). Todavia, o teste de Kruskal-Wallis (H = 4.586,13; p < 0,0001) comprova uma "
        "inversão estratégica entre volume e ticket unitário: embora Manhattan concentre 61% das viagens, possui o "
        "menor ticket médio (US$ 21,71; mediana US$ 18,48) por tratar-se de deslocamentos curtos (2,51 milhas). Em "
        "contrapartida, Bronx (média US$ 29,49; 4,62 milhas) e Brooklyn (média US$ 28,54; mediana US$ 22,00; 3,66 "
        "milhas) apresentam faturamento por corrida até 35,8% superior."
    )

    sp_headers = ["Recorte Analítico (Borough / Turno)", "Corridas", "% Volume", "Ticket Médio", "Mediana", "Dist. Média", "Velocidade", "% Gorjeta"]
    sp_rows = [
        ["Borough: Manhattan (Upper)", "192.179", "61,01%", "US$ 21,71", "US$ 18,48", "2,51 mi", "11,17 mph", "70,72%"],
        ["Borough: Queens", "77.469", "24,59%", "US$ 24,26", "US$ 18,84", "3,27 mi", "12,48 mph", "50,68%"],
        ["Borough: Brooklyn", "41.876", "13,29%", "US$ 28,54", "US$ 22,00", "3,66 mi", "11,05 mph", "70,45%"],
        ["Borough: Bronx", "3.220", "1,02%", "US$ 29,49", "US$ 20,60", "4,62 mi", "13,47 mph", "28,14%"],
        ["Borough: Outside NYC / Outros + SI", "276", "0,09%", "US$ 38,45", "US$ 24,20", "6,29 mi", "17,28 mph", "38,04%"],
        ["Turno: 1. Manhã Pico (06h-10h)", "47.660", "15,13%", "US$ 22,27", "US$ 17,68", "2,76 mi", "11,75 mph", "63,85%"],
        ["Turno: 2. Entrepico Diurno (10h-16h)", "109.692", "34,82%", "US$ 23,27", "US$ 18,84", "2,82 mi", "10,98 mph", "63,12%"],
        ["Turno: 3. Tarde Pico (16h-20h)", "94.155", "29,89%", "US$ 23,54", "US$ 20,10", "2,67 mi", "10,73 mph", "67,41%"],
        ["Turno: 4. Noturno/Madrugada (20h-06h)", "63.513", "20,16%", "US$ 23,98", "US$ 18,36", "3,37 mi", "13,39 mph", "66,98%"],
        ["TOTAL BASE LIMPA PROCESSADA", "315.020", "100,00%", "US$ 23,34", "US$ 18,96", "2,88 mi", "11,51 mph", "65,29%"],
    ]
    pdf.render_table(
        "Tabela 6: Desempenho operacional e financeiro consolidado por Borough de embarque e por Turno Horário (N = 315.020).",
        sp_headers,
        sp_rows,
        [54, 18, 16, 20, 19, 17, 19, 17],
        aligns=["L", "C", "C", "C", "C", "C", "C", "C"],
    )

    pdf.add_figure(
        "fig06_analise_espacial_boroughs.png",
        "Figura 6: (A) Concentração espacial de corridas por Borough de embarque; (B) Distribuição comparativa do ticket total em US$ evidenciando maior valor unitário fora de Manhattan (gerado por src/03_analise_estatistica.py).",
    )

    pdf.subsection_title("4.3. Dinâmica Temporal, Gargalos Viários e Efeito Fim de Semana")
    pdf.body_text(
        "A investigação temporal (Tabela 6 e Figura 7) comprova uma relação inversa severa entre demanda horária e "
        "fluidez viária (Kruskal-Wallis H = 13.510,17; p < 0,0001). Na comparação entre turnos, a velocidade média "
        "cai para 10,73 mph no Pico da Tarde (16h–20h) e 10,98 mph no Entrepico Diurno (10h–16h), enquanto sobe "
        "para 13,39 mph no turno Noturno/Madrugada (20h–06h). Na curva horária detalhada (Figura 7A), o pico de "
        "demanda ocorre entre 15h e 18h (25.792 corridas às 17h), quando a velocidade atinge seu mínimo diário de "
        "10,12 mph às 15h, contra 18,66 mph às 05h da manhã (+84,4%). Nos finais de semana, a velocidade média é de "
        "12,42 mph contra 11,21 mph nos dias úteis (+10,8%; Mann-Whitney p < 0,0001; d de Cohen = 0,2295)."
    )

    pdf.add_figure(
        "fig07_dinamica_temporal_horaria_semanal.png",
        "Figura 7: (A) Curva inversa entre volume horário de corridas e velocidade média operacional; (B) Mapa de calor Dia da Semana x Hora evidenciando o corredor de lentidão diurna de segunda a sexta-feira (gerado por src/03_analise_estatistica.py).",
    )

    pdf.subsection_title("4.4. Transformação Digital: Street-Hail (Rua) vs. App/E-Dispatch e Gorjetas")
    pdf.body_text(
        "A comparação entre canais de acionamento (Figura 8A) revela um achado estratégico para a gestão da frota: "
        "corridas originadas via Aplicativo/E-Dispatch (n = 13.626) apresentam ticket médio de US$ 31,44 (mediana "
        "US$ 25,04) contra US$ 22,98 (mediana US$ 18,80) nas corridas captadas na rua (Street-Hail, n = 301.394). "
        "O ganho de +US$ 8,47 por viagem (+36,9% na média e +33,2% na mediana) é altamente significativo "
        "(Mann-Whitney p < 0,0001; Welch t = 51,46; tamanho de efeito d = 0,5366) e decorre do uso de aplicativos "
        "para trajetos interbairros 71,5% mais longos (média de 4,79 milhas no App vs. 2,79 milhas na rua; d = "
        "0,6829). Quanto aos meios de pagamento (Figura 8B), 91,68% das corridas pagas com Cartão de Crédito "
        "registram gorjeta (média de US$ 3,55), enquanto pagamentos em Dinheiro possuem 0,0% de registro eletrônico."
    )

    pdf.add_figure(
        "fig08_comparativo_modalidades_pagamento_despacho.png",
        "Figura 8: (A) Violin plot comparativo de receita entre Street-Hail e App/E-Dispatch; (B) Ticket médio e percentual de corridas com gorjeta registrada por modalidade de pagamento (gerado por src/03_analise_estatistica.py).",
    )

    # ==========================================================================
    # SEÇÃO 5: CONCLUSÕES DE NEGÓCIO, RECOMENDAÇÕES E LIMITAÇÕES DO ESTUDO
    # ==========================================================================
    pdf.section_title("5", "Conclusões Fundamentadas e Limitações do Estudo")
    pdf.subsection_title("5.1. Síntese das Conclusões e Recomendações Gerenciais")
    pdf.bullet_item(
        "1. Governança e Higienização Obrigatória de Dados de Sensores",
        "Provou-se que 7,29% dos registros brutos apresentavam falhas críticas (odômetros travados em 201.421 "
        "milhas, pares de estorno contábil em partida dobrada e testes de bancada abaixo da bandeirada mínima de "
        "US$ 2,50). Sem o pipeline de limpeza implementado, o gestor superestimaria a distância média das viagens "
        "em +497% (17,20 mi vs. 2,88 mi reais) e inflaria o desvio-padrão em 326 vezes.",
    )
    pdf.bullet_item(
        "2. Priorização de Despacho Digital (App/E-Dispatch)",
        "Corridas via aplicativo geram faturamento unitário 36,9% superior (+US$ 8,47/corrida, d = 0,5366) por "
        "capturarem trajetos de média/longa distância (4,79 mi). Recomenda-se integrar 100% da frota Boro Taxi às "
        "plataformas de e-hail para elevar a receita por ciclo de trabalho.",
    )
    pdf.bullet_item(
        "3. Realocação Espacial e Horária da Frota",
        "Manhattan garante giro rápido em viagens curtas (61,01% do volume), mas Brooklyn e Queens combinam alto "
        "volume (37,88% somados) com tickets médios superiores (US$ 28,54 e US$ 24,26) e melhor fluidez fora do "
        "gargalo crítico das 14h–18h (quando a velocidade média cai para ~10,1 mph).",
    )

    pdf.subsection_title("5.2. Limitações Metodológicas e dos Dados (Análise Crítica)")
    pdf.bullet_item(
        "Subnotificação estrutural de gorjetas em dinheiro",
        "O taxímetro registra automaticamente gorjetas pagas via cartão/app (91,68% de incidência em cartão), mas "
        "gorjetas entregues em espécie ao motorista não são capturadas pelo sistema (0% nos 87.523 pagamentos em "
        "dinheiro), o que subestima a remuneração real do motorista nessa modalidade.",
    )
    pdf.bullet_item(
        "Omissão de metadados em despachos via aplicativo",
        "Nos 13.626 registros válidos oriundos de e-dispatch, atributos manuais como passenger_count e RatecodeID "
        "não são enviados pelo módulo de telemetria, exigindo categorização explícita e imputação pela mediana.",
    )
    pdf.bullet_item(
        "Agregação espacial por zonas (LocationID)",
        "Por proteção de privacidade da NYC TLC, embarques e desembarques são fornecidos em 265 zonas geográficas "
        "em vez de coordenadas GPS (latitude/longitude), impedindo análises de roteamento viário rua a rua.",
    )

    out_pdf_path = DOCS_DIR / "Relatorio_AV3_Big_Data.pdf"
    pdf.output(str(out_pdf_path))
    print(f"[SUCESSO] Relatório Técnico em PDF gerado com sucesso em: {out_pdf_path} ({out_pdf_path.stat().st_size / 1024:.1f} KB)")
    return out_pdf_path


if __name__ == "__main__":
    build_pdf()
