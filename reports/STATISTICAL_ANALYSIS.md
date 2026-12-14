# Análise estatística

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Treinamento apenas. H0 de Mann–Whitney: distribuições de postos equivalentes entre grupos com
e sem evento. H1 bilateral. A unidade independente é o cliente. Efeito rank-biserial
2U/(n₁n₀)−1. Os intervalos da diferença de medianas usam percentis do bootstrap por grupo,
180 reamostragens, seed 42. O IC refere-se à diferença de medianas; o teste refere-se à ordem
dos valores. Benjamini–Hochberg controla a família dos seis testes. Dependência entre medidas e
empates limitam a interpretação. Nenhum resultado identifica causalidade.

| Atributo | Com evento | Sem evento | U | p | q | Efeito | Δ mediana | IC 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| limit_bal | 3981 | 14019 | 21098967.50000 | 1.22e-122 | 2.44e-122 | -0.24390 | -60000.00000 | -70000.00000 a -50000.00000 |
| util_latest | 3981 | 14019 | 30804373.50000 | 1.21e-23 | 1.45e-23 | 0.10391 | 0.21769 | 0.19071 a 0.24513 |
| bill_sd | 3981 | 14019 | 22190703.00000 | 8.14e-87 | 1.22e-86 | -0.20477 | -2662.97651 | -2857.23001 a -2476.75480 |
| pay_half_change | 3981 | 14019 | 25416081.50000 | 7.81e-18 | 7.81e-18 | -0.08919 | -203.00000 | -250.87500 a -147.61667 |
| late_months | 3981 | 14019 | 40774141.00000 | 0.00000 | 0.00000 | 0.46119 | 1.00000 | 1.00000 a 1.00000 |
| late_latest | 3981 | 14019 | 39073176.00000 | 0.00000 | 0.00000 | 0.40023 | 1.00000 | 1.00000 a 1.00000 |

Para cada mês, o qui-quadrado testa independência entre atraso positivo e evento por cliente.
V de Cramér acompanha o efeito. Valores exibidos como 0 na coluna p ou q
chegaram ao limite da representação numérica e indicam um valor extremamente pequeno.
Cada teste usa uma linha por cliente. As seis comparações
reutilizam os clientes e formam uma família BH distinta.

| Mês | Qui-quadrado | p | q | V de Cramér | Menor frequência esperada |
| --- | --- | --- | --- | --- | --- |
| 2005-04 | 1074.69343 | 1.05e-235 | 1.05e-235 | 0.24435 | 407.61017 |
| 2005-05 | 1312.24836 | 2.46e-287 | 2.96e-287 | 0.27000 | 387.26283 |
| 2005-06 | 1374.68891 | 6.65e-301 | 9.97e-301 | 0.27635 | 465.55583 |
| 2005-07 | 1603.93673 | 0.00000 | 0.00000 | 0.29851 | 564.85967 |
| 2005-08 | 2081.04784 | 0.00000 | 0.00000 | 0.34002 | 590.29383 |
| 2005-09 | 2441.31950 | 0.00000 | 0.00000 | 0.36828 | 917.39933 |

| Variável | Evento | n | Média | Mediana | DP | Q25 | Q75 | Assimetria | Curtose |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| limit_bal | 0 | 14019 | 178076.61031 | 150000.00000 | 131524.75487 | 70000.00000 | 250000.00000 | 0.93175 | 0.47456 |
| limit_bal | 1 | 3981 | 127874.90580 | 90000.00000 | 112267.20381 | 50000.00000 | 190000.00000 | 1.40438 | 1.95108 |
| util_latest | 0 | 14019 | 0.40139 | 0.26139 | 0.40983 | 0.02014 | 0.79096 | 1.09104 | 5.22629 |
| util_latest | 1 | 3981 | 0.48534 | 0.47908 | 0.41241 | 0.02963 | 0.88757 | 0.30606 | -0.47110 |
| bill_sd | 0 | 14019 | 11766.58936 | 4865.21033 | 18628.19304 | 1616.87051 | 14036.75761 | 3.65420 | 18.51097 |
| bill_sd | 1 | 3981 | 7960.00751 | 2202.23382 | 15223.20168 | 1033.18311 | 8725.16956 | 4.96373 | 37.30374 |
| pay_half_change | 0 | 14019 | 832.14285 | 457.66667 | 14511.93839 | -332.33333 | 1742.33333 | 10.29138 | 488.51153 |
| pay_half_change | 1 | 3981 | 85.83631 | 254.66667 | 8758.34113 | -293.66667 | 1000.00000 | -1.42409 | 81.16927 |
| late_months | 0 | 14019 | 0.50524 | 0.00000 | 1.15030 | 0.00000 | 0.00000 | 2.97325 | 9.34652 |
| late_months | 1 | 3981 | 2.00628 | 1.00000 | 2.10985 | 0.00000 | 4.00000 | 0.77512 | -0.76470 |
| late_latest | 0 | 14019 | 0.19880 | 0.00000 | 0.54860 | 0.00000 | 0.00000 | 4.08032 | 28.59514 |
| late_latest | 1 | 3981 | 0.92113 | 1.00000 | 1.06818 | 0.00000 | 2.00000 | 1.35271 | 3.95771 |
