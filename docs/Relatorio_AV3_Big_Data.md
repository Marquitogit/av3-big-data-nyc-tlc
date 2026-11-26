# Relatório Técnico – Trabalho Avaliativo AV3
**Disciplina:** Análises de Negócios com Uso de Big Data  
**Título do Projeto:** Eficiência Operacional, Dinâmica Tarifária e Qualidade de Dados no Transporte Urbano de Nova York: Uma Investigação Estatística com Big Data (NYC TLC 2024)

---

## Identificação do Grupo e Links Obrigatórios
* **Integrantes do Grupo:**
  1. Marcos Henrique Silva Castro dos Santos
  2. Henrique Bastos Gomes
  3. Marcelo Bastos Gomes
* **Repositório no GitHub:** [https://github.com/Marquitogit/av3-big-data-nyc-tlc](https://github.com/Marquitogit/av3-big-data-nyc-tlc)
* **Vídeo de Apresentação (10–15 min):** [https://youtu.be/INSIRA-O-LINK-DO-SEU-VIDEO-AQUI](https://youtu.be/INSIRA-O-LINK-DO-SEU-VIDEO-AQUI)
* **Fonte Oficial do Dataset (NYC TLC):** [https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

---

## 1. Contextualização, Origem da Base e Problema de Negócio

A gestão de frotas e mobilidade urbana apoia-se em grandes volumes de dados telemétricos capturados por taxímetros digitais, sensores GPS e plataformas de acionamento via aplicativo (*e-dispatch*). Entretanto, bases transacionais reais apresentam falhas severas de qualidade — como erros de odômetro, relógios embarcados descalibrados, estornos contábeis lançados em partida dobrada, testes de bancada abaixo da bandeirada mínima e metadados ausentes — que enviesam indicadores financeiros e operacionais quando analisados sem preparação rigorosa.

Neste trabalho, investiga-se a operação oficial da frota de **Green Taxis (Boro Taxis)** da cidade de Nova York durante todo o **1º Semestre de 2024 (Janeiro a Junho de 2024)**, disponibilizada pela *New York City Taxi & Limousine Commission (NYC TLC)*. O problema de negócio investigado consiste em:
1. Quantificar como as anomalias da base bruta distorcem as estimativas paramétricas da operação;
2. Determinar estatisticamente como a região geográfica (*Borough*), o turno horário, o canal de acionamento (*Street-Hail* na rua vs. *App/E-Dispatch*) e o meio de pagamento impactam o faturamento por corrida (`total_amount`), a velocidade operacional (`speed_mph`) e a propensão ao pagamento de gorjetas (`tip_amount`).

### 1.1. Auditoria Volumétrica e Arquivos `.parquet` Utilizados
Foram obtidos e consolidados **6 arquivos mensais nativos no formato `.parquet`** (`green_tripdata_2024-01.parquet` a `2024-06.parquet`, acessados em `23/11/2026`) acompanhados da tabela oficial de zonas geográficas (`taxi_zone_lookup.csv`, 265 zonas):

* **Volume Bruto Importado:** `339.807` registros e `20` variáveis originais (`28` após cruzamento espacial), totalizando `7,78 MB` comprimidos nos arquivos originais (`9,00 MB` no Parquet bruto unificado e `102,71 MB` em RAM).
* **Volume Efetivamente Processado (Pós-Limpeza):** `315.020` registros válidos (`92,71%` retidos) e `50` variáveis enriquecidas (`19,02 MB` em arquivo `.parquet` limpo e `171,63 MB` em RAM).

---

## 2. Análise Exploratória de Qualidade, Limpeza e Preparação

A inspeção diagnóstica da base bruta (`339.807` registros) revelou **8 classes de problemas reais de qualidade**, separadas entre registros removidos (`24.787` registros ou `7,29%`) e registros tratados/imputados retidos (`16.432` registros ou `4,84%`):

1. **Coluna 100% nula (`ehail_fee`):** `339.807` valores ausentes (atributo depreciado no schema oficial), removida verticalmente.
2. **Pares de Estorno Contábil em Partida Dobrada (`+/-`), Tarifas Abaixo da Bandeirada (`< US$ 2,50`) e Gorjetas Negativas (`2.631` registros removidos):** Identificou-se que `1.168` pares de registros (`2.336` linhas) compartilhavam exatamente os mesmos `VendorID`, `pickup_datetime`, `dropoff_datetime`, `PULocationID` e `DOLocationID`, sendo uma linha positiva e outra negativa (`payment_type` 3 ou 4), além de transações de teste técnico com tarifa entre `US$ 0,01` e `US$ 2,49` (abaixo da bandeirada mínima oficial da NYC TLC de `US$ 2,50`). O pipeline eliminou ambas as pernas dos pares de estorno e registros com `fare_amount < 2,50`, `total_amount < 2,50` ou `tip_amount < 0`.
3. **Duplicatas exatas/lógicas (`0` registros removidos após etapa 2):** Verificação confirmou que todas as duplicidades de chave decorriam dos pares de estorno já eliminados.
4. **Timestamps fora do 1º Semestre de 2024 (`4` registros removidos):** Viagens com relógio do taxímetro descalibrado marcando anos como `2008` ou `2009`.
5. **Duração de corrida inválida (`9.944` registros removidos):** Viagens com duração negativa/zero (`dropoff <= pickup`), corridas abortadas com menos de `1,0` minuto ou taxímetros esquecidos ligados por mais de `180,0` minutos.
6. **Erros severos de telemetria GPS/odômetro (`11.955` registros removidos):** Corridas com `trip_distance < 0,1` milha ou saltos de odômetro acima de `100` milhas (chegando a **`201.421,68` milhas** em uma única viagem).
7. **Velocidade média fisicamente inviável (`253` registros removidos):** Filtro operacional urbano de `1,0 <= speed_mph <= 80,0` mph e `total_amount <= US$ 500`.
8. **Valores ausentes estruturais de App/E-Dispatch e códigos fora de domínio (`16.432` registros tratados e retidos):** `13.626` corridas acionadas via aplicativo (onde o taxímetro não recebe `payment_type` manual) foram categorizadas explicitamente como `"App / E-Dispatch"`; `passenger_count == 0` (`2.758` casos) foram imputados pela mediana (`1` passageiro); `passenger_count > 6` (`16` casos) foram truncados em `6`; e `RatecodeID == 99` (`32` casos) foram reclassificados para tarifa padrão inferida.

---

## 3. Avaliação Matemática da Necessidade de Normalização

Testamos 5 formulações sobre as variáveis contínuas da base limpa ($N = 315.020$):
1. **Escala Original**
2. **Normalização Min-Max $[0, 1]$**
3. **Padronização Z-Score $((X - \mu)/\sigma)$**
4. **Escalonamento Robusto por Quartis (`RobustScaler`: $(X - \text{Mediana})/\text{IQR}$)**
5. **Transformação Não-Linear Logarítmica (`Log1p`: $\ln(1 + X)$)**

**Conclusão Metodológica:** Transformações lineares (`Min-Max`, `Z-Score` e `RobustScaler`) alteram apenas a escala e a posição, preservando exatamente a mesma assimetria (`Skewness = 3,5909` em `total_amount`) e curtose (`26,9818`). Além disso, o `Min-Max` comprime 75% das corridas no intervalo $[0,00; 0,05]$ devido aos valores de cauda até US\$ 401. Assim:
* Para interpretação direta de negócio e testes não-paramétricos baseados em postos (`Mann-Whitney U`, `Kruskal-Wallis` e `Spearman`), preserva-se a **Escala Original**;
* Para padronização de escala resistente a outliers, o **`RobustScaler (IQR)`** supera o `Min-Max` e o `Z-Score`;
* Para redução de assimetria e linearização paramétrica, a transformação **`Log1p`** reduz a assimetria de `duration_min` em **95,9%** (`3,5190` → `0,1458`), de `total_amount` em **81,9%** (`3,5909` → `0,6494`) e de `trip_distance` em **74,4%** (`3,8062` → `0,9737`).

---

## 4. Principais Resultados Estatísticos e Conclusões de Negócio

* **Impacto da Limpeza:** Na base bruta, os erros de GPS inflavam a distância média para `17,20` milhas (`DP = 963,20`). Na base limpa, a distância média real é de **`2,88` milhas (`DP = 2,95`)**, eliminando 99,7% do desvio-padrão espúrio.
* **Canal de Atendimento (App/E-Dispatch vs. Street-Hail):** Corridas via aplicativo ($n = 13.626$) possuem ticket médio de **US\$ 31,44** (mediana **US\$ 25,04**) contra **US\$ 22,98** (mediana **US\$ 18,80**) nas corridas de rua ($n = 301.394$) — um ganho de **+US\$ 8,47 por corrida (+36,9% na média e +33,2% na mediana)**, altamente significativo (`Mann-Whitney U = 2,73e9`, $p < 0,0001$; `Welch t = 51,46`, $d = 0,5366$), impulsionado por trajetos 71,5% mais longos (`4,79` vs. `2,79` milhas; $d = 0,6829$).
* **Assimetria Espacial entre Boroughs:** Manhattan concentra **61,01%** das viagens (`192.179` corridas), mas apresenta o menor ticket médio (**US\$ 21,71**), enquanto **Bronx (US\$ 29,49)** e **Brooklyn (US\$ 28,54)** geram faturamento por corrida até **35,8% maior** (`Kruskal-Wallis H = 4.586,13`, $p < 0,0001$).
* **Gargalo Temporal de Velocidade:** Entre os 4 turnos, a velocidade média cai para **10,73 mph** no Pico da Tarde (16h–20h) e **10,98 mph** no Entrepico Diurno (10h–16h), subindo para **13,39 mph** no turno Noturno/Madrugada (20h–06h) (`Kruskal-Wallis H = 13.510,17`, $p < 0,0001$). No detalhe horário, atinge o mínimo de **10,12 mph** às 15h contra **18,66 mph** às 05h. Aos finais de semana, a velocidade média é **10,8% superior** à dos dias úteis (`12,42` vs. `11,21` mph; $p < 0,0001$, $d = 0,2295$).
* **Meios de Pagamento e Gorjetas:** **91,68%** das corridas pagas com Cartão de Crédito registram gorjeta (média de US\$ 3,55), contra **0,0%** nos pagamentos em Dinheiro (`Qui-Quadrado` $\chi^2 = 12.249,11$, $p < 0,0001$, $V \text{ de Cramér} = 0,1973$), evidenciando a subnotificação estrutural de gorjetas pagas em espécie.
