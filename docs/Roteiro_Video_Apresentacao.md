# Roteiro Cronometrado para Apresentação em Vídeo – Grupo de 3 Integrantes (10 a 15 Minutos)
## Trabalho Avaliativo AV3 – Análises de Negócios com Uso de Big Data

* **Integrantes do Grupo:**
  1. **Marcos Henrique Silva Castro dos Santos**
  2. **Henrique Bastos Gomes**
  3. **Marcelo Bastos Gomes**
* **Repositório Oficial no GitHub:** https://github.com/Marquitogit/av3-big-data-nyc-tlc

> **Regras Obrigatórias do Edital (Página 5 do PDF da Disciplina):**
> * **Duração estrita:** Mínimo de **10 minutos** e máximo de **15 minutos** (este roteiro para 3 pessoas está calibrado para **12 minutos**, garantindo margem segura no centro da janela exigida).
> * **Participação:** Pelo menos 50% do grupo arredondado para cima (em um grupo de 3 integrantes, o mínimo seriam 2, e aqui **todos os 3 integrantes apresentam**, cumprindo 100% de participação).
> * **Câmera ligada:** Todos os 3 integrantes devem manter a **câmera ligada durante suas respectivas falas**.
> * **Permissão do link:** Configure o vídeo no YouTube como **Público** ou **Não-Listado** (ou no Google Drive com *"Qualquer pessoa com o link pode visualizar"*) para que o professor acesse sem precisar pedir permissão.

---

## Divisão Equilibrada de Tempo entre os 3 Integrantes (12 Minutos Total)

| Bloco | Apresentador | Tempo Estimado | Tela Compartilhada | Foco da Explicação |
| :---: | :--- | :---: | :--- | :--- |
| **Bloco 1** | **1. Marcos Henrique Silva Castro dos Santos** | `00:00 – 04:00` (4 min) | `README.md` no GitHub + `src/01_obtencao_importacao.py` + Tabela 1 do PDF | Abertura do grupo, problema de negócio, escolha e origem da base oficial NYC TLC em `.parquet`, volumetria (`339.807` registros) e código de obtenção/importação. |
| **Bloco 2** | **2. Henrique Bastos Gomes** | `04:00 – 08:00` (4 min) | `src/02_limpeza_preparacao.py` + Tabelas 2, 3 e 4 + Figuras 1 e 2 do PDF | Diagnóstico e código de limpeza dos 8 problemas reais de qualidade (estornos em partida dobrada, testes abaixo da bandeirada mínima, erros de GPS de 201 mil milhas, missing de App) e avaliação matemática de normalização (`Log1p` vs. `RobustScaler` vs. `Min-Max`). |
| **Bloco 3** | **3. Marcelo Bastos Gomes** | `08:00 – 12:00` (4 min) | `src/03_analise_estatistica.py` + Tabelas 5 e 6 + Figuras 3 a 8 do PDF | Estratégia estatística (testes não-paramétricos e paramétricos), discussão crítica dos resultados de negócio (Correlações, Boroughs, Turnos Horários e App vs. Rua), recomendações e limitações do estudo. |

---

## Roteiro Detalhado de Fala (Passo a Passo para cada Integrante)

---

### BLOCO 1 – Marcos Henrique Silva Castro dos Santos (`00:00 – 04:00`)
**[Marcos Henrique com câmera ligada | Compartilhar o `README.md` do GitHub e depois `src/01_obtencao_importacao.py`]**

1. **Apresentação do Grupo e Problema de Negócio (`00:00 – 01:20`):**
   * *"Olá professor, meu nome é **Marcos Henrique Silva Castro dos Santos** e, junto com o **Henrique Bastos Gomes** e o **Marcelo Bastos Gomes**, vamos apresentar o nosso trabalho avaliativo da AV3 da disciplina Análises de Negócios com Uso de Big Data."*
   * *"Atuamos como uma equipe de análise de dados investigando a operação real da frota oficial de Green Taxis (Boro Taxis) da cidade de Nova York durante todo o 1º semestre de 2024. O problema central de negócio e gestão que definimos possui duas frentes: primeiro, quantificar como problemas reais de qualidade em dados brutos de sensores e sistemas transacionais distorcem indicadores gerenciais caso não passem por preparação rigorosa; segundo, identificar estatisticamente como a região geográfica (Boroughs de NYC), o turno horário, o canal de acionamento (corridas chamadas na rua vs. aplicativo) e o meio de pagamento determinam o faturamento por corrida, a velocidade operacional e as gorjetas."*

2. **Origem, Formato `.parquet` e Volumetria (`01:20 – 02:40`):**
   * *"Seguindo os requisitos da atividade de priorizar grandes volumes acima de 50 mil registros e o formato `.parquet`, selecionamos a base oficial do Portal de Dados Abertos da New York City Taxi & Limousine Commission (`nyc.gov`)."*
   * *"Utilizamos os 6 arquivos mensais nativos no formato `.parquet` referentes a janeiro, fevereiro, março, abril, maio e junho de 2024 (`green_tripdata_2024-01.parquet` a `2024-06.parquet`), acompanhados da tabela oficial de zonas geográficas (`taxi_zone_lookup.csv`, com 265 zonas)."*
   * *"Conforme documentado na Tabela 1 do relatório e no README do nosso GitHub, a base bruta consolidada totaliza **339.807 registros** — quase sete vezes acima da referência de 50 mil registros — e **20 variáveis originais** (que passam a 28 após o cruzamento geográfico e a 50 variáveis na base final enriquecida). Os arquivos brutos somam **7,78 MB** comprimidos em Parquet e ocupam **102,71 MB** em memória RAM."*

3. **Lógica do Código de Obtenção (`src/01_obtencao_importacao.py`) (`02:40 – 04:00`):**
   * *[Mostrar `src/01_obtencao_importacao.py`]*: *"Para garantir reprodutibilidade total, estruturamos o pipeline modular em quatro scripts orquestrados pelo `main.py`. No primeiro script, `01_obtencao_importacao.py`, a função `download_file` baixa automaticamente os 6 arquivos `.parquet` direto da CDN oficial da NYC TLC com validação de cache e retentativas, lê cada partição com `pyarrow`, realiza o `left join` das zonas de embarque (`PULocationID`) e desembarque (`DOLocationID`), salva o Parquet bruto consolidado e exporta automaticamente as tabelas CSV de auditoria volumétrica e diagnóstico de variáveis. Agora passo a palavra para o Henrique Bastos Gomes, que vai explicar a etapa de limpeza e avaliação de normalização."*

---

### BLOCO 2 – Henrique Bastos Gomes (`04:00 – 08:00`)
**[Henrique Bastos Gomes com câmera ligada | Mostrar `src/02_limpeza_preparacao.py` e as Tabelas 2, 3, 4 e Figuras 1 e 2 do PDF]**

1. **Diagnóstico e Tratamento das 8 Classes de Problemas Reais (`04:00 – 06:10`):**
   * *"Olá professor, sou o **Henrique Bastos Gomes** e vou explicar a etapa de preparação, limpeza e avaliação de normalização implementada no script `02_limpeza_preparacao.py`."*
   * *"Diagnosticamos e tratamos 8 classes de problemas reais de qualidade presentes nos 339.807 registros brutos:"*
   * *"Primeiro: a coluna `ehail_fee` apresentava 100% de valores nulos (`339.807` ausentes) por ter sido descontinuada no schema da TLC, sendo excluída verticalmente."*
   * *"Segundo — onde aplicamos duas prevenções críticas de erro analítico (`2.631` registros removidos): ao investigar os valores negativos de `total_amount` (que chegavam a -451 dólares), descobrimos **1.168 pares (2.336 linhas) de estornos contábeis lançados em partida dobrada**: quando ocorre uma disputa ou cancelamento, o sistema mantém a corrida positiva original e insere uma linha espelho negativa com mesma data, hora, local e distância. Se fizéssemos uma limpeza ingênua filtrando apenas `total_amount > 0`, removeríamos apenas a linha negativa e manteríamos indevidamente a perna positiva de uma corrida estornada! Além disso, identificamos transações de teste de bancada com tarifas de 1 centavo (`US$ 0,01`), abaixo da bandeirada mínima oficial da NYC TLC (`US$ 2,50`). Nosso código identifica a chave composta para remover ambas as pernas dos estornos e filtra tarifas abaixo da bandeirada regulamentar."*
   * *"Terceiro, quarto, quinto, sexto e sétimo: verificamos duplicatas remanescentes, removemos timestamps corrompidos com ano em **2008 e 2009**, filtramos corridas abortadas com menos de 1 minuto ou acima de 180 minutos (`9.944` registros), eliminamos erros severos de telemetria GPS com distância zero ou acima de 100 milhas (`11.955` registros — havia viagens marcando **201.421,68 milhas**, equivalente a 8 voltas na Terra!) e filtramos velocidades urbanas fisicamente impossíveis acima de 80 mph (`253` registros)."*
   * *"Oitavo (`16.432` registros tratados e retidos): tratamos os `13.626` registros válidos oriundos de despacho por aplicativo onde o taxímetro não recebe `payment_type` e `passenger_count` manuais. Em vez de descartá-los ou imputar a moda de cartão de crédito, criamos a categoria explícita `App / E-Dispatch`, imputamos a mediana de 1 passageiro para contagens zeradas ou ausentes, aplicamos limite máximo de 6 passageiros e reclassificamos os 32 casos de `RatecodeID = 99`."*
   * *[Mostrar Tabela 2, Tabela 3 e Figura 1 do PDF]*: *"Como mostram a Tabela 2 e a Figura 1, foram removidos `24.787` registros inválidos (`7,29%`) e retidos **315.020 registros válidos (92,71% da base)** como volume efetivamente processado. Veja na Tabela 3 e na Figura 1B o impacto dessa limpeza: na base bruta, os erros de GPS faziam a distância média parecer **17,20 milhas** com desvio-padrão de **963,20 milhas**; após a limpeza, a distância média real cai para **2,88 milhas** com desvio-padrão de **2,95 milhas** — eliminando 99,7% do desvio-padrão espúrio!"*

2. **Avaliação Matemática da Necessidade de Normalização (`06:10 – 08:00`):**
   * *[Mostrar função `evaluate_normalization`, Tabela 4 e Figura 2 do PDF]*: *"Na função `evaluate_normalization`, avaliamos matematicamente 5 técnicas sobre as variáveis contínuas: Escala Original, `Min-Max [0, 1]`, Padronização `Z-Score`, `RobustScaler` via mediana e IQR, e a transformação não-linear `Log1p = ln(1 + X)`."*
   * *"A Tabela 4 e a Figura 2 comprovam um ponto estatístico fundamental: transformações lineares (`Min-Max`, `Z-Score` e `RobustScaler`) mudam apenas a posição e a escala, mantendo exatamente a mesma assimetria (`3,5909` em `total_amount`) e curtose (`26,9818`). Além disso, o `Min-Max` comprime 75% das corridas abaixo de `0,05` por causa da cauda até 401 dólares."*
   * *"Com base nessa evidência, fundamentamos três decisões: (1) manter a escala original em dólares, milhas e minutos para interpretação gerencial e para testes não-paramétricos de postos; (2) adotar o `RobustScaler (IQR)` para padronização de escala resistente a outliers; e (3) utilizar a transformação não-linear `Log1p` para estabilizar a variância e reduzir a assimetria — ela reduziu a assimetria da duração em **95,9%** (de `3,52` para `0,15`) e do valor total em **81,9%** (de `3,59` para `0,65`). Agora passo a palavra para o Marcelo Bastos Gomes apresentar as análises estatísticas e conclusões."*

---

### BLOCO 3 – Marcelo Bastos Gomes (`08:00 – 12:00`)
**[Marcelo Bastos Gomes com câmera ligada | Mostrar `src/03_analise_estatistica.py`, Tabelas 5 e 6 e Figuras 3 a 8 do PDF]**

1. **Estratégia Inferencial e Justificativa de Amostragem (`08:00 – 09:10`):**
   * *"Olá professor, meu nome é **Marcelo Bastos Gomes** e vou apresentar os testes estatísticos de hipóteses, a interpretação dos resultados de negócio e as limitações do nosso estudo, desenvolvidos no script `03_analise_estatistica.py`."*
   * *"Executamos todas as análises sobre a população limpa de **315.020 registros**. Para testar formalmente a normalidade (Hipótese H1 na Tabela 5), aplicamos Kolmogorov-Smirnov e D'Agostino-Pearson nos 315.020 registros e também o teste de Shapiro-Wilk em uma **amostra aleatória estratificada por mês de `n = 5.000` registros** (`random_state=42`). Justificamos esse recorte porque o algoritmo clássico de Shapiro-Wilk em `scipy.stats.shapiro` possui limite matemático de calibração do p-valor acima de 5.000 observações."*
   * *"Como a normalidade estrita foi rejeitada ($p < 0,0001$), adotamos uma estratégia inferencial dupla: cada hipótese de negócio foi testada simultaneamente por um teste **não-paramétrico robusto** (`Mann-Whitney U`, `Kruskal-Wallis H`, `Spearman` $\rho$ e `Qui-Quadrado` $\chi^2$) e por seu equivalente **paramétrico** amparado no Teorema Central do Limite (`Teste t de Welch` e `ANOVA`), reportando sempre o tamanho de efeito (`d de Cohen`, `Epsilon²` e `V de Cramér`)."*

2. **Interpretação dos Resultados e Gráficos (`09:10 – 11:10`):**
   * *[Mostrar Figuras 4 e 5]*: *"Na Figura 4, comparamos as matrizes de Pearson e Spearman: a correlação de Spearman entre duração e tarifa base ($\rho = 0,9340$) é substancialmente maior que a linear de Pearson ($r = 0,8351$), capturando a não-linearidade do trânsito congestionado. Na Figura 5, o gráfico Hexbin mostra como a transformação `Log1p` elimina a heterocedasticidade entre distância e receita total, elevando a correlação linear para $r = 0,9086$. Já a contagem de passageiros tem correlação nula com a tarifa ($r = 0,0092$)."*
   * *[Mostrar Tabela 6 e Figura 6]*: *"Na análise espacial (Tabela 6 e Figura 6, Hipótese H4), Manhattan concentra **61,01%** dos embarques (`192.179` corridas), mas possui o menor ticket médio (**US\$ 21,71**), pois são viagens curtas (`2,51` milhas). Já **Bronx (US\$ 29,49)** e **Brooklyn (US\$ 28,54)** apresentam tickets médios até **35,8% superiores** (`Kruskal-Wallis H = 4.586,13`; $p < 0,0001$)."*
   * *[Mostrar Figura 7]*: *"Na dinâmica temporal (Figura 7, Hipóteses H5 e H6), comprovamos a relação inversa entre volume de demanda e velocidade viária (`Kruskal-Wallis H = 13.510,17`; $p < 0,0001$): no turno da Tarde Pico (16h–20h), a velocidade média cai para **10,73 mph** (chegando ao mínimo de **10,12 mph** às 15h), enquanto na Madrugada sobe para **13,39 mph** (atingindo **18,66 mph** às 05h). Nos finais de semana, a velocidade média é **10,8% maior** que nos dias úteis (`12,42` vs `11,21` mph; $p < 0,0001$)."*
   * *[Mostrar Figura 8]*: *"Por fim, na Figura 8 estão as Hipóteses H2, H3 e H7: corridas acionadas via **Aplicativo/E-Dispatch** ($n = 13.626$) geram ticket médio de **US\$ 31,44** (mediana **US\$ 25,04**) contra **US\$ 22,98** (mediana **US\$ 18,80**) nas chamadas de rua — um ganho de **+US\$ 8,47 por corrida (+36,9%)**, com `Mann-Whitney p < 0,0001` e tamanho de efeito $d = 0,5366$, impulsionado por viagens 71,5% mais longas no App (`4,79` vs `2,79` milhas; $d = 0,6829$). E na Figura 8B, mostramos que **91,68%** das corridas pagas em cartão registram gorjeta, contra **0,0%** no dinheiro ($\chi^2 = 12.249,11$; $p < 0,0001$; $V = 0,1973$)."*

3. **Conclusões e Limitações do Estudo (`11:10 – 12:00`):**
   * *"Como conclusões práticas de gestão da nossa equipe: (1) a higienização automatizada de telemetria e estornos em partida dobrada é indispensável antes de calcular metas operacionais; (2) a integração total da frota com plataformas de aplicativo é a maior alavanca de aumento de ticket médio (+36,9%); e (3) posicionar veículos em Brooklyn e Queens equilibra volume e maior receita por viagem."*
   * *"Como limitações críticas do estudo: gorjetas pagas em dinheiro vivo não são registradas pelo taxímetro (subestimando a gorjeta real em espécie); despachos via app omitem metadados manuais de ocupação; e a proteção de privacidade da NYC TLC agrega a localização em 265 zonas em vez de coordenadas GPS exatas. Muito obrigado!"*
