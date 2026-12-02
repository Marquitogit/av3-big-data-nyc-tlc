# Eficiência Operacional, Dinâmica Tarifária e Qualidade de Dados no Transporte Urbano de Nova York
### Uma Investigação Estatística com Big Data (NYC TLC Green Taxi – 1º Semestre de 2024)

**Disciplina:** Análises de Negócios com Uso de Big Data (AV3)  
**Relatório Técnico Completo (PDF):** [`docs/Relatorio_AV3_Big_Data.pdf`](docs/Relatorio_AV3_Big_Data.pdf)  
**Vídeo de Apresentação (YouTube):** https://youtu.be/IO-X9HIfhco

---

## 1. Equipe Responsável

* **Marcos Henrique Silva Castro dos Santos**
* **Henrique Bastos Gomes**
* **Marcelo Bastos Gomes**

---

## 2. Contextualização e Problema de Negócio

Operações de mobilidade urbana e órgãos reguladores de trânsito acumulam milhões de registros telemétricos provenientes de taxímetros digitais, sensores GPS e sistemas de despacho por aplicativo (*e-dispatch*). Entretanto, dados brutos gerados por sensores IoT e sistemas transacionais apresentam anomalias severas de qualidade — como falhas de odômetro, relógios embarcados descalibrados, estornos contábeis lançados em partida dobrada, testes de bancada abaixo da bandeirada mínima e metadados ausentes — que distorcem indicadores gerenciais caso não sejam higienizados antes da tomada de decisão.

Neste projeto, investigamos a operação oficial da frota de **Green Taxis (Boro Taxis)** da cidade de Nova York durante todo o **1º Semestre de 2024 (Janeiro a Junho de 2024)**, respondendo à seguinte questão central:

> *"Em que medida as anomalias de qualidade da base bruta distorcem as estimativas paramétricas da operação, e quais fatores espaciais (Boroughs de embarque), temporais (turnos horários e dias da semana) e tecnológicos (acionamento na rua via Street-Hail vs. Aplicativo/E-Dispatch) determinam estatisticamente a eficiência de faturamento (`total_amount`), a velocidade operacional (`speed_mph`) e a propensão ao pagamento de gorjetas (`tip_amount`)?"*

---

## 3. Fonte Oficial dos Dados e Auditoria Volumétrica

* **Instituição Provedora:** New York City Taxi & Limousine Commission (NYC TLC) – Portal Oficial de Dados Abertos da Prefeitura de Nova York (`nyc.gov`).
* **Identificação da Base:** *TLC Trip Record Data – Green Taxi Trip Records (2024 H1: January – June 2024)* + *Taxi Zone Lookup Table*.
* **Data de Acesso e Extração:** `23/11/2026`.
* **Página Oficial do Dataset:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
* **Dicionário de Dados Oficial (PDF):** https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_green.pdf

### Arquivos Originais Utilizados (Formato Nativo `.parquet`)

O volume total da base está distribuído em **6 arquivos mensais nativos no formato `.parquet`** acompanhados da tabela auxiliar oficial de zonas geográficas (`taxi_zone_lookup.csv`):

| Arquivo Original | Período | Registros Brutos | Variáveis Originais | Tamanho em Disco | Memória RAM | Link Direto Oficial |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `green_tripdata_2024-01.parquet` | Jan/2024 | 56.551 | 20 | 1.330,36 KB (1,30 MB) | 9,41 MB | [Parquet Jan/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-01.parquet) |
| `green_tripdata_2024-02.parquet` | Fev/2024 | 53.577 | 20 | 1.253,72 KB (1,22 MB) | 8,91 MB | [Parquet Fev/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-02.parquet) |
| `green_tripdata_2024-03.parquet` | Mar/2024 | 57.457 | 20 | 1.340,21 KB (1,31 MB) | 9,56 MB | [Parquet Mar/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-03.parquet) |
| `green_tripdata_2024-04.parquet` | Abr/2024 | 56.471 | 20 | 1.314,91 KB (1,28 MB) | 9,39 MB | [Parquet Abr/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-04.parquet) |
| `green_tripdata_2024-05.parquet` | Mai/2024 | 61.003 | 20 | 1.419,82 KB (1,39 MB) | 10,15 MB | [Parquet Mai/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-05.parquet) |
| `green_tripdata_2024-06.parquet` | Jun/2024 | 54.748 | 20 | 1.295,12 KB (1,26 MB) | 9,11 MB | [Parquet Jun/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-06.parquet) |
| `taxi_zone_lookup.csv` | Auxiliar | 265 zonas | 4 | 12,03 KB (0,01 MB) | 0,06 MB | [Zone Lookup CSV](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) |
| **TOTAL BRUTO CONSOLIDADO (+ zonas)** | **1º Sem/2024** | **339.807** | **20 originais (28 c/ zonas)** | **7,78 MB (arquivos) / 9,00 MB (unificado)** | **102,71 MB** | — |
| **TOTAL LIMPO PROCESSADO** | **1º Sem/2024** | **315.020 (92,71%)** | **50 (enriquecida)** | **19,02 MB** | **171,63 MB** | — |

### Síntese Volumétrica e Metodológica

* **Registros brutos importados:** `339.807` registros e `20` variáveis originais (`28` após *join* espacial e `50` na base processada final).
* **Tamanho total em disco:** `7,78 MB` nos arquivos brutos originais, `9,00 MB` no Parquet bruto consolidado e `19,02 MB` no Parquet limpo enriquecido (`171,63 MB` em RAM).
* **Registros removidos por falhas críticas de integridade física/contábil:** `24.787` registros (`7,29%` da base bruta).
* **Registros com valores ausentes ou códigos fora de domínio tratados e retidos:** `16.432` registros (`4,84%` da base bruta).
* **Volume efetivamente processado nas análises estatísticas:** **`315.020` registros válidos (`92,71%` da base original)**.
* **Política de Amostragem:** Todas as estatísticas descritivas, matrizes de correlação (Pearson e Spearman) e testes inferenciais (Mann-Whitney U, Welch $t$, Kruskal-Wallis $H$, ANOVA, Qui-Quadrado e Kolmogorov-Smirnov / D'Agostino-Pearson) foram executados sobre a **população limpa integral de `315.020` registros**. Complementarmente, para o teste de **Shapiro-Wilk** (cujo algoritmo em `scipy.stats.shapiro` possui limite de calibração de p-valor para $N > 5.000$), utilizou-se uma **amostra aleatória estratificada por mês de `n = 5.000` registros** (`random_state=42`), documentando seu tamanho e a hipersensibilidade do teste em grandes amostras.

---

## 4. Principais Resultados Obtidos

1. **Redução de Viés pela Limpeza de Dados:** Na base bruta, `141` registros com falhas severas de GPS (distâncias de até `201.421,68` milhas) distorciam a distância média para `17,20` milhas (`DP = 963,20` milhas). Após o pipeline de preparação, a média real estabilizou-se em **`2,88` milhas (`DP = 2,95` milhas)** — eliminando **99,7%** do desvio-padrão espúrio.
2. **Avaliação de Normalização:** Transformações lineares (`Min-Max`, `Z-Score`, `RobustScaler`) alteram apenas posição e escala, preservando a assimetria original (`Skewness = 3,5909` em `total_amount`). Enquanto o `RobustScaler (IQR)` é o mais indicado para padronização resistente a outliers, a transformação não-linear **`Log1p = ln(1 + X)`** reduziu a assimetria de `duration_min` em **95,9%** (`3,5190` → `0,1458`) e de `total_amount` em **81,9%** (`3,5909` → `0,6494`), linearizando a correlação entre distância e receita para $r = 0,9086$.
3. **Despacho via Aplicativo vs. Chamada de Rua (*Street-Hail*):** Viagens acionadas via *App/E-Dispatch* ($n = 13.626$) apresentam ticket médio de **US\$ 31,44** (mediana **US\$ 25,04**) contra **US\$ 22,98** (mediana **US\$ 18,80**) nas corridas de rua ($n = 301.394$) — ganho de **+US\$ 8,47 por corrida (+36,9%)**, estatisticamente significativo (`Mann-Whitney U = 2,73e9`, $p < 0,0001$; `Welch t = 51,46`, $d = 0,5366$), impulsionado por trajetos 71,5% mais longos (`4,79` vs. `2,79` milhas; $d = 0,6829$).
4. **Assimetria Espacial entre Boroughs:** Manhattan concentra **61,01%** do volume (`192.179` viagens), porém apresenta o menor ticket médio (**US\$ 21,71**), enquanto **Bronx (US\$ 29,49)** e **Brooklyn (US\$ 28,54)** registram faturamento unitário até **35,8% superior** (`Kruskal-Wallis H = 4.586,13`, $p < 0,0001$).
5. **Sazonalidade Horária e Fluidez Viária:** A velocidade média operacional cai para **10,73 mph** no Pico da Tarde (16h–20h, atingindo o mínimo de **10,12 mph** às 15h) e sobe para **13,39 mph** na Madrugada (atingindo **18,66 mph** às 05h; `Kruskal-Wallis H = 13.510,17`, $p < 0,0001$). Nos finais de semana, a velocidade média supera a dos dias úteis em **10,8%** (`12,42` vs. `11,21` mph; $p < 0,0001$).

---

## 5. Arquitetura do Repositório

```text
av3-big-data-nyc-tlc/
├── README.md                                         # Documentação técnica do projeto
├── requirements.txt                                  # Dependências com versões exatas
├── .gitignore                                        # Regras de exclusão de cache e arquivos locais
├── main.py                                           # Orquestrador de execução completa do pipeline (etapas 01 a 04)
├── data/
│   ├── raw/                                          # 6 arquivos .parquet originais da NYC TLC + taxi_zone_lookup.csv
│   └── processed/
│       ├── nyc_green_taxi_2024_h1_raw_consolidated.parquet  # Base bruta unificada (339.807 registros)
│       └── nyc_green_taxi_2024_h1_clean.parquet             # Base limpa, tratada e normalizada (315.020 registros)
├── src/
│   ├── 01_obtencao_importacao.py                     # Download automatizado, validação Parquet e auditoria de volume
│   ├── 02_limpeza_preparacao.py                      # Tratamento de 8 classes de anomalias e avaliação de normalização
│   ├── 03_analise_estatistica.py                     # EDA, testes de hipóteses, correlações e geração de 8 figuras 300 DPI
│   └── 04_gerar_relatorio_pdf.py                     # Compilação automatizada do Relatório Técnico em PDF
├── notebooks/
│   └── analise_completa_av3.ipynb                    # Jupyter Notebook interativo com código e resultados executados
├── results/
│   ├── figures/                                      # 8 painéis gráficos sequenciais em alta resolução (300 DPI)
│   └── tables/                                       # 12 tabelas analíticas e estatísticas em formato CSV
└── docs/
    ├── Relatorio_AV3_Big_Data.pdf                    # Relatório Técnico Final em PDF
    └── Relatorio_AV3_Big_Data.md                     # Versão em Markdown do relatório técnico
```

---

## 6. Ambiente de Execução e Como Reproduzir o Projeto

### Tecnologias e Versões Utilizadas
* **Python:** `3.14.6` (compatível com Python `>= 3.10`)
* **Processamento Colunar e Parquet:** `pandas 3.0.6`, `pyarrow 26.0.1`, `numpy 2.5.3`
* **Análise Estatística:** `scipy 1.18.1` (`scipy.stats`)
* **Visualização e Relatório:** `matplotlib 3.11.2`, `seaborn 0.13.2`, `pillow 12.3.0`, `fpdf2 2.8.7`

### Passo 1: Instalação das Dependências
```bash
git clone https://github.com/Marquitogit/av3-big-data-nyc-tlc.git
cd av3-big-data-nyc-tlc
pip install -r requirements.txt
```

### Passo 2: Execução Integrada do Pipeline
O script `main.py` executa sequencialmente todas as etapas do projeto:
```bash
python main.py
```

### Passo 3: Ordem de Execução Modular (Individual)
1. **Obtenção e Auditoria Volumétrica:** `python src/01_obtencao_importacao.py`
2. **Limpeza, Preparação e Normalização:** `python src/02_limpeza_preparacao.py`
3. **Análise Exploratória, Testes Estatísticos e Gráficos:** `python src/03_analise_estatistica.py`
4. **Compilação do Relatório em PDF:** `python src/04_gerar_relatorio_pdf.py`

---

## 7. Rastreabilidade entre Código e Resultados (`results/`)

### Tabelas Analíticas (`results/tables/`)

| Arquivo (`.csv`) | Script Gerador | Função Responsável | Descrição |
| :--- | :--- | :--- | :--- |
| [`01_auditoria_volumetria_arquivos.csv`](results/tables/01_auditoria_volumetria_arquivos.csv) | `src/01_obtencao_importacao.py` | `main()` | Registros, variáveis e tamanho (KB/MB/RAM) de cada arquivo `.parquet`. |
| [`02_diagnostico_variaveis_brutas.csv`](results/tables/02_diagnostico_variaveis_brutas.csv) | `src/01_obtencao_importacao.py` | `main()` | Tipos de dados, contagem/percentual de nulos e cardinalidade bruta. |
| [`03_auditoria_limpeza_e_qualidade.csv`](results/tables/03_auditoria_limpeza_e_qualidade.csv) | `src/02_limpeza_preparacao.py` | `record_step()` | Funil auditável das 8 etapas de limpeza (`339.807` → `315.020`). |
| [`04_avaliacao_normalizacao_metricas.csv`](results/tables/04_avaliacao_normalizacao_metricas.csv) | `src/02_limpeza_preparacao.py` | `evaluate_normalization()` | Métricas de Original, Min-Max, Z-Score, RobustScaler e Log1p. |
| [`05_estatisticas_descritivas_pre_pos_limpeza.csv`](results/tables/05_estatisticas_descritivas_pre_pos_limpeza.csv) | `src/03_analise_estatistica.py` | `compute_descriptive_comparison()` | Estatísticas paramétricas e não-paramétricas pré vs. pós-limpeza. |
| [`06_resultados_testes_hipoteses.csv`](results/tables/06_resultados_testes_hipoteses.csv) | `src/03_analise_estatistica.py` | `run_hypothesis_tests()` | Testes de Shapiro-Wilk, D'Agostino $K^2$, Mann-Whitney, Welch $t$, Kruskal-Wallis, ANOVA e $\chi^2$. |
| [`07_matriz_correlacao_pearson.csv`](results/tables/07_matriz_correlacao_pearson.csv) | `src/03_analise_estatistica.py` | `generate_figures()` | Matriz de correlação linear paramétrica ($r$ de Pearson). |
| [`08_matriz_correlacao_spearman.csv`](results/tables/08_matriz_correlacao_spearman.csv) | `src/03_analise_estatistica.py` | `generate_figures()` | Matriz de correlação de postos não-paramétrica ($\rho$ de Spearman). |
| [`09_desempenho_espacial_boroughs.csv`](results/tables/09_desempenho_espacial_boroughs.csv) | `src/03_analise_estatistica.py` | `generate_figures()` | Volume, receita, ticket médio/mediano, velocidade e gorjetas por *Borough*. |
| [`10_sazonalidade_horaria.csv`](results/tables/10_sazonalidade_horaria.csv) | `src/03_analise_estatistica.py` | `generate_figures()` | Série horária (0h–23h) de demanda, velocidade, duração e ticket. |
| [`11_analise_meios_pagamento_gorjetas.csv`](results/tables/11_analise_meios_pagamento_gorjetas.csv) | `src/03_analise_estatistica.py` | `generate_figures()` | Ticket médio/mediano e incidência de gorjetas por meio de pagamento. |
| [`12_desempenho_turnos_horarios.csv`](results/tables/12_desempenho_turnos_horarios.csv) | `src/03_analise_estatistica.py` | `run_hypothesis_tests()` | Desempenho operacional e financeiro consolidado nos 4 turnos do dia. |

### Painéis Gráficos (`results/figures/`)

| Figura (`.png` – 300 DPI) | Script Gerador | Evidência Visual Produzida |
| :--- | :--- | :--- |
| [`fig01_auditoria_limpeza_funil.png`](results/figures/fig01_auditoria_limpeza_funil.png) | `src/03_analise_estatistica.py` | **Figura 1:** Funil de retenção (`339.807` → `315.020`) e redução de 99,7% no viés do desvio-padrão de distância. |
| [`fig02_avaliacao_normalizacao_comparativo.png`](results/figures/fig02_avaliacao_normalizacao_comparativo.png) | `src/03_analise_estatistica.py` | **Figura 2:** Comparação empírica entre Escala Original, Min-Max, RobustScaler (IQR) e Transformação `Log1p`. |
| [`fig03_distribuicoes_variaveis_principais.png`](results/figures/fig03_distribuicoes_variaveis_principais.png) | `src/03_analise_estatistica.py` | **Figura 3:** Histogramas, curvas KDE e comparação Média vs. Mediana das variáveis operacionais. |
| [`fig04_matriz_correlacao_pearson_spearman.png`](results/figures/fig04_matriz_correlacao_pearson_spearman.png) | `src/03_analise_estatistica.py` | **Figura 4:** Heatmaps comparativos das matrizes de correlação de Pearson ($r$) e Spearman ($\rho$). |
| [`fig05_relacao_distancia_tempo_receita.png`](results/figures/fig05_relacao_distancia_tempo_receita.png) | `src/03_analise_estatistica.py` | **Figura 5:** Densidade conjunta Hexbin Distância × Receita na escala original e na escala Log-Log ($r = 0,9086$). |
| [`fig06_analise_espacial_boroughs.png`](results/figures/fig06_analise_espacial_boroughs.png) | `src/03_analise_estatistica.py` | **Figura 6:** Volume de corridas e distribuição de ticket por *Borough* de embarque ($p < 0,0001$). |
| [`fig07_dinamica_temporal_horaria_semanal.png`](results/figures/fig07_dinamica_temporal_horaria_semanal.png) | `src/03_analise_estatistica.py` | **Figura 7:** Relação inversa Volume Horário vs. Velocidade Viária e Heatmap Dia da Semana × Hora. |
| [`fig08_comparativo_modalidades_pagamento_despacho.png`](results/figures/fig08_comparativo_modalidades_pagamento_despacho.png) | `src/03_analise_estatistica.py` | **Figura 8:** Distribuição de receita *Street-Hail* vs. *App/E-Dispatch* (+36,9% no App) e gorjetas por pagamento. |
