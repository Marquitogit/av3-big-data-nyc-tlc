# Eficiência Operacional, Dinâmica Tarifária e Qualidade de Dados no Transporte Urbano de Nova York: Uma Investigação Estatística com Big Data (NYC TLC Green Taxi – 1º Semestre de 2024)

> **Trabalho Avaliativo – AV3**  
> **Disciplina:** Análises de Negócios com Uso de Big Data  
> **Integrantes do Grupo:** Marcos Henrique Silva Castro dos Santos | Henrique Bastos Gomes | Marcelo Bastos Gomes  
> **Entrega Principal:** [Relatório Técnico em PDF (`docs/Relatorio_AV3_Big_Data.pdf`)](docs/Relatorio_AV3_Big_Data.pdf)

---

## 1. Integrantes do Grupo e Links de Entrega

* **Integrantes do Grupo:**
  1. **Marcos Henrique Silva Castro dos Santos**
  2. **Henrique Bastos Gomes**
  3. **Marcelo Bastos Gomes**
* **Repositório no GitHub (Acesso Público):** https://github.com/Marquitogit/av3-big-data-nyc-tlc
* **Link do Vídeo de Apresentação (10 a 15 min – Acesso Público):** *(Atualizar em `src/04_gerar_relatorio_pdf.py` após gravar o vídeo)*
* **Fonte Oficial do Dataset (NYC TLC):** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

---

## 2. Contextualização e Objetivo do Problema de Negócio

Empresas de mobilidade urbana e órgãos reguladores de trânsito acumulam milhões de registros telemétricos provenientes de taxímetros digitais e sistemas de despacho por aplicativo (*e-dispatch*). Entretanto, dados brutos gerados por sensores IoT e sistemas transacionais apresentam problemas severos de qualidade — como falhas de odômetro GPS, relógios embarcados descalibrados, estornos contábeis lançados em partida dobrada, testes de bancada abaixo da bandeirada mínima e metadados ausentes — que podem distorcer drasticamente indicadores gerenciais caso não sejam higienizados antes da tomada de decisão.

Neste projeto, investiga-se a operação da frota oficial de **Green Taxis (Boro Taxis)** da cidade de Nova York durante todo o **1º Semestre de 2024 (Janeiro a Junho de 2024)**.

### Problema Central de Investigação
> *"Em que medida os erros de qualidade da base bruta distorcem os indicadores operacionais da frota, e quais fatores espaciais (Boroughs de embarque), temporais (turnos horários e dias da semana) e tecnológicos (acionamento na rua via Street-Hail vs. Aplicativo/E-Dispatch) determinam estatisticamente a eficiência de faturamento (`total_amount`), a velocidade operacional (`speed_mph`) e a propensão ao pagamento de gorjetas (`tip_amount`)?"*

---

## 3. Fonte dos Dados e Auditoria Volumétrica (Exigência Obrigatória)

* **Instituição Provedora:** New York City Taxi & Limousine Commission (NYC TLC) – Portal Oficial de Dados Abertos do Governo da Cidade de Nova York (`nyc.gov`).
* **Identificação Oficial da Base:** *TLC Trip Record Data – Green Taxi Trip Records (2024 H1: January – June 2024)* + *Taxi Zone Lookup Table*.
* **Data de Acesso e Extração:** `23/11/2026`.
* **Página Oficial Específica do Dataset:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
* **Dicionário de Dados Oficial (PDF):** https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_green.pdf

### Arquivos Originais Utilizados (Formato Nativo `.parquet`)

O volume total da base selecionada está distribuído em **6 arquivos mensais nativos no formato `.parquet`** (1º semestre completo de 2024) acompanhados da tabela auxiliar oficial de zonas geográficas (`taxi_zone_lookup.csv`):

| Arquivo Original | Período | Registros Brutos | Variáveis Originais | Tamanho em Disco | Memória RAM | Link Direto Oficial do Arquivo |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `green_tripdata_2024-01.parquet` | Jan/2024 | 56.551 | 20 | 1.330,36 KB (1,30 MB) | 9,41 MB | [Download Parquet Jan/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-01.parquet) |
| `green_tripdata_2024-02.parquet` | Fev/2024 | 53.577 | 20 | 1.253,72 KB (1,22 MB) | 8,91 MB | [Download Parquet Fev/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-02.parquet) |
| `green_tripdata_2024-03.parquet` | Mar/2024 | 57.457 | 20 | 1.340,21 KB (1,31 MB) | 9,56 MB | [Download Parquet Mar/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-03.parquet) |
| `green_tripdata_2024-04.parquet` | Abr/2024 | 56.471 | 20 | 1.314,91 KB (1,28 MB) | 9,39 MB | [Download Parquet Abr/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-04.parquet) |
| `green_tripdata_2024-05.parquet` | Mai/2024 | 61.003 | 20 | 1.419,82 KB (1,39 MB) | 10,15 MB | [Download Parquet Mai/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-05.parquet) |
| `green_tripdata_2024-06.parquet` | Jun/2024 | 54.748 | 20 | 1.295,12 KB (1,26 MB) | 9,11 MB | [Download Parquet Jun/24](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-06.parquet) |
| `taxi_zone_lookup.csv` | Auxiliar | 265 zonas | 4 | 12,03 KB (0,01 MB) | 0,06 MB | [Download Zone Lookup CSV](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) |
| **TOTAL BRUTO CONSOLIDADO (+ zonas)** | **1º Sem/2024** | **339.807** | **20 originais (28 c/ zonas)** | **7,78 MB (arquivos) / 9,00 MB (unificado)** | **102,71 MB** | — |
| **TOTAL LIMPO PROCESSADO** | **1º Sem/2024** | **315.020 (92,71%)** | **50 (enriquecida)** | **19,02 MB** | **171,63 MB** | — |

### Resumo Volumétrico: Base Bruta vs. Volume Efetivamente Processado

* **Quantidade total de registros brutos importados:** `339.807` registros.
* **Quantidade de variáveis originais:** `20` variáveis (expandidas para `28` após *join* geográfico e para `50` variáveis na base final após engenharia de atributos e colunas normalizadas/transformadas).
* **Tamanho total dos arquivos brutos originais em disco:** `7,78 MB` (nos 6 arquivos `.parquet` originais + `.csv`), `9,00 MB` no `.parquet` bruto consolidado e `19,02 MB` no `.parquet` limpo enriquecido (`171,63 MB` em memória RAM).
* **Registros removidos por problemas severos de integridade física/contábil:** `24.787` registros (`7,29%` da base bruta).
* **Registros com dados ausentes/códigos fora de domínio tratados e retidos:** `16.432` registros (`4,84%` da base bruta).
* **Volume efetivamente processado nas análises estatísticas e gráficas:** **`315.020` registros válidos (`92,71%` da base original)**.
* **Justificativa sobre Amostragem Pontual (`n = 5.000`):** Todas as análises descritivas, correlações (Pearson e Spearman) e testes de hipóteses (Mann-Whitney U, Welch $t$, Kruskal-Wallis $H$, ANOVA, Qui-Quadrado e Kolmogorov-Smirnov / D'Agostino-Pearson) foram executados sobre o **volume total limpo de `315.020` registros**. Adicionalmente, para o teste clássico de normalidade de **Shapiro-Wilk** (cujo algoritmo em `scipy.stats.shapiro` possui limitação matemática de calibração do p-valor para $N > 5.000$), utilizou-se uma **amostra aleatória estratificada por mês de `n = 5.000` registros** (`random_state=42`), documentando seu tamanho e a limitação conhecida de hipersensibilidade do p-valor em grandes amostras.

---

## 4. Organização dos Arquivos do Repositório

```text
av3-big-data-nyc-tlc/
├── AV3_Big_Data.pdf                                  # Enunciado oficial do Trabalho Avaliativo AV3
├── README.md                                         # Documentação principal do repositório (este arquivo)
├── requirements.txt                                  # Dependências do projeto com versões exatas
├── .gitignore                                        # Regras de exclusão de cache e ambientes virtuais
├── main.py                                           # Orquestrador que executa todo o pipeline (etapas 01 a 04)
├── data/
│   ├── raw/                                          # 6 arquivos .parquet originais da NYC TLC + taxi_zone_lookup.csv
│   └── processed/
│       ├── nyc_green_taxi_2024_h1_raw_consolidated.parquet  # Base bruta unificada (339.807 registros)
│       └── nyc_green_taxi_2024_h1_clean.parquet             # Base limpa, tratada e normalizada (315.020 registros)
├── src/
│   ├── 01_obtencao_importacao.py                     # Download automatizado, validação Parquet e auditoria de volume
│   ├── 02_limpeza_preparacao.py                      # Tratamento de 8 classes de problemas e avaliação de normalização
│   ├── 03_analise_estatistica.py                     # EDA, testes de hipóteses, correlações e geração de 8 figuras 300 DPI
│   └── 04_gerar_relatorio_pdf.py                     # Geração automatizada do Relatório Técnico em PDF
├── notebooks/
│   └── analise_completa_av3.ipynb                    # Jupyter Notebook interativo com todo o código e resultados
├── results/
│   ├── figures/                                      # 8 painéis gráficos sequenciais em alta resolução (300 DPI)
│   └── tables/                                       # 12 tabelas analíticas e estatísticas em formato CSV
└── docs/
    ├── Relatorio_AV3_Big_Data.pdf                    # Relatório Técnico Final em PDF pronto para entrega no Canvas
    ├── Relatorio_AV3_Big_Data.md                     # Versão em Markdown do relatório técnico
    └── Roteiro_Video_Apresentacao.md                 # Roteiro individual estruturado (10-15 min) para gravação do vídeo
```

---

## 5. Ambiente de Execução e Tecnologias Utilizadas

O projeto foi desenvolvido e validado utilizando as seguintes ferramentas e versões:

* **Linguagem:** `Python 3.14.6` (compatível com Python `>= 3.10`)
* **Manipulação de Big Data e Parquet:** `pandas 3.0.6`, `pyarrow 26.0.1`, `numpy 2.5.3`
* **Inferência Estatística:** `scipy 1.18.1` (`scipy.stats`)
* **Visualização de Dados:** `matplotlib 3.11.2`, `seaborn 0.13.2`, `pillow 12.3.0`
* **Geração Automatizada de Relatório PDF:** `fpdf2 2.8.7`

---

## 6. Instruções para Obter os Dados e Executar o Projeto (Ordem de Execução)

### Passo 1: Clonar o repositório e instalar as dependências
```bash
git clone https://github.com/Marquitogit/av3-big-data-nyc-tlc.git
cd av3-big-data-nyc-tlc
pip install -r requirements.txt
```

### Passo 2: Execução Completa Automatizada (Recomendado)
Para baixar automaticamente os 6 arquivos `.parquet` oficiais diretamente da CDN da NYC TLC (caso ainda não estejam na pasta `data/raw/`), processar a limpeza, avaliar a normalização, rodar todos os testes estatísticos, gerar os 8 gráficos e compilar o PDF final, execute o orquestrador:

```bash
python main.py
```

### Passo 3: Ordem de Execução Individual dos Scripts (Passo a Passo)
Caso deseje executar cada etapa separadamente, siga estritamente a ordem numérica abaixo:

1. **Etapa 1 – Obtenção, Importação e Auditoria Volumétrica:**
   ```bash
   python src/01_obtencao_importacao.py
   ```
   *Baixa os 6 arquivos `.parquet` (`2024-01` a `2024-06`) e `taxi_zone_lookup.csv` em `data/raw/`, consolida os `339.807` registros brutos em `data/processed/nyc_green_taxi_2024_h1_raw_consolidated.parquet` e gera as tabelas `01` e `02`.*

2. **Etapa 2 – Limpeza, Preparação e Avaliação de Normalização:**
   ```bash
   python src/02_limpeza_preparacao.py
   ```
   *Aplica as 8 regras de tratamento de qualidade, gera o dataset limpo `data/processed/nyc_green_taxi_2024_h1_clean.parquet` (`315.020` registros) e salva as tabelas `03` (funil de limpeza) e `04` (métricas comparativas de normalização).*

3. **Etapa 3 – Análise Exploratória, Testes Estatísticos e Gráficos:**
   ```bash
   python src/03_analise_estatistica.py
   ```
   *Calcula o comparativo pré/pós-limpeza, executa os testes de hipóteses paramétricos e não-paramétricos, gera as tabelas `05` a `12` em `results/tables/` e renderiza as 8 figuras sequenciais (`fig01` a `fig08`) em `results/figures/`.*

4. **Etapa 4 – Geração do Relatório Técnico em PDF:**
   ```bash
   python src/04_gerar_relatorio_pdf.py
   ```
   *Compila o relatório completo formatado em `docs/Relatorio_AV3_Big_Data.pdf` incorporando as 6 tabelas numeradas, os resultados estatísticos e os 8 gráficos em alta definição.*

---

## 7. Mapeamento dos Resultados e Relação com o Código

Todas as tabelas e figuras que fundamentam o relatório técnico estão armazenadas na pasta `results/` e possuem rastreabilidade direta com os scripts em `src/`:

### Tabelas Geradas (`results/tables/`)

| Arquivo de Saída (`.csv`) | Script Gerador | Função / Bloco no Código | Conteúdo e Papel na Análise |
| :--- | :--- | :--- | :--- |
| [`01_auditoria_volumetria_arquivos.csv`](results/tables/01_auditoria_volumetria_arquivos.csv) | `src/01_obtencao_importacao.py` | `main()` (bloco 5) | Quantidade de registros, variáveis e tamanho (KB/MB/RAM) de cada um dos 6 `.parquet`. |
| [`02_diagnostico_variaveis_brutas.csv`](results/tables/02_diagnostico_variaveis_brutas.csv) | `src/01_obtencao_importacao.py` | `main()` (bloco 6) | Tipos de dados, contagem e percentual de valores nulos e cardinalidade das 28 colunas brutas. |
| [`03_auditoria_limpeza_e_qualidade.csv`](results/tables/03_auditoria_limpeza_e_qualidade.csv) | `src/02_limpeza_preparacao.py` | `record_step()` / `main()` | Funil auditável das 8 etapas de limpeza (registros antes, removidos, tratados/retidos e balanço total). |
| [`04_avaliacao_normalizacao_metricas.csv`](results/tables/04_avaliacao_normalizacao_metricas.csv) | `src/02_limpeza_preparacao.py` | `evaluate_normalization()` | Comparação matemática entre Original, Min-Max, Z-Score, RobustScaler e Log1p (Skewness, Curtose e KS). |
| [`05_estatisticas_descritivas_pre_pos_limpeza.csv`](results/tables/05_estatisticas_descritivas_pre_pos_limpeza.csv) | `src/03_analise_estatistica.py` | `compute_descriptive_comparison()` | Média, DP, IC 95%, Quartis, IQR, Skewness e Curtose antes ($N=339.807$) vs. depois ($N=315.020$) da limpeza. |
| [`06_resultados_testes_hipoteses.csv`](results/tables/06_resultados_testes_hipoteses.csv) | `src/03_analise_estatistica.py` | `run_hypothesis_tests()` | Resultados completos de Shapiro-Wilk, D'Agostino $K^2$, Mann-Whitney U, Welch $t$, Kruskal-Wallis $H$, ANOVA e Qui-Quadrado ($\chi^2$). |
| [`07_matriz_correlacao_pearson.csv`](results/tables/07_matriz_correlacao_pearson.csv) | `src/03_analise_estatistica.py` | `generate_figures()` (Fig 4) | Matriz de correlação linear paramétrica ($r$ de Pearson) entre as 7 variáveis quantitativas. |
| [`08_matriz_correlacao_spearman.csv`](results/tables/08_matriz_correlacao_spearman.csv) | `src/03_analise_estatistica.py` | `generate_figures()` (Fig 4) | Matriz de correlação monotônica não-paramétrica ($\rho$ de Spearman) entre as 7 variáveis quantitativas. |
| [`09_desempenho_espacial_boroughs.csv`](results/tables/09_desempenho_espacial_boroughs.csv) | `src/03_analise_estatistica.py` | `generate_figures()` (Fig 6) | Indicadores de volume, receita total, ticket médio/mediano, velocidade e gorjetas por *Borough*. |
| [`10_sazonalidade_horaria.csv`](results/tables/10_sazonalidade_horaria.csv) | `src/03_analise_estatistica.py` | `generate_figures()` (Fig 7) | Série horária (0h–23h) de volume de corridas, velocidade média, duração e ticket médio. |
| [`11_analise_meios_pagamento_gorjetas.csv`](results/tables/11_analise_meios_pagamento_gorjetas.csv) | `src/03_analise_estatistica.py` | `generate_figures()` (Fig 8) | Comparativo financeiro e de propensão a gorjetas por modalidade de pagamento. |
| [`12_desempenho_turnos_horarios.csv`](results/tables/12_desempenho_turnos_horarios.csv) | `src/03_analise_estatistica.py` | `run_hypothesis_tests()` (H5) | Indicadores de velocidade, duração, ticket médio/mediano e receita por minuto nos 4 turnos do dia. |

### Gráficos Gerados (`results/figures/`)

| Figura (`.png` – 300 DPI) | Script Gerador | Evidência Visual Produzida (Ordem Sequencial no Relatório) |
| :--- | :--- | :--- |
| [`fig01_auditoria_limpeza_funil.png`](results/figures/fig01_auditoria_limpeza_funil.png) | `src/03_analise_estatistica.py` | **Figura 1:** Funil de retenção (`339.807` → `315.020`) e redução de 99,7% no viés do desvio-padrão de distância. |
| [`fig02_avaliacao_normalizacao_comparativo.png`](results/figures/fig02_avaliacao_normalizacao_comparativo.png) | `src/03_analise_estatistica.py` | **Figura 2:** Efeito comparativo de Escala Original, Min-Max, RobustScaler (IQR) e Transformação `Log1p`. |
| [`fig03_distribuicoes_variaveis_principais.png`](results/figures/fig03_distribuicoes_variaveis_principais.png) | `src/03_analise_estatistica.py` | **Figura 3:** Histogramas + KDE + Média vs. Mediana para distância, duração, valor total e velocidade. |
| [`fig04_matriz_correlacao_pearson_spearman.png`](results/figures/fig04_matriz_correlacao_pearson_spearman.png) | `src/03_analise_estatistica.py` | **Figura 4:** Heatmaps comparativos das matrizes de correlação de Pearson ($r$) e Spearman ($\rho$). |
| [`fig05_relacao_distancia_tempo_receita.png`](results/figures/fig05_relacao_distancia_tempo_receita.png) | `src/03_analise_estatistica.py` | **Figura 5:** Densidade conjunta Hexbin Distância × Receita original e linearização Log-Log ($r = 0,9086$). |
| [`fig06_analise_espacial_boroughs.png`](results/figures/fig06_analise_espacial_boroughs.png) | `src/03_analise_estatistica.py` | **Figura 6:** Concentração espacial de demanda por *Borough* e boxplots do ticket total ($p < 0,0001$). |
| [`fig07_dinamica_temporal_horaria_semanal.png`](results/figures/fig07_dinamica_temporal_horaria_semanal.png) | `src/03_analise_estatistica.py` | **Figura 7:** Curva inversa Volume Horário vs. Velocidade Viária e Heatmap Dia da Semana × Hora. |
| [`fig08_comparativo_modalidades_pagamento_despacho.png`](results/figures/fig08_comparativo_modalidades_pagamento_despacho.png) | `src/03_analise_estatistica.py` | **Figura 8:** Violin plot *Street-Hail* vs. *App/E-Dispatch* (+36,9% no App) e gorjetas por meio de pagamento. |
