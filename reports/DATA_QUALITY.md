# Qualidade dos dados

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

O pipeline verificou CRC, formato e nome exato do membro ZIP, tipagem inteira, domínio do alvo,
unicidade de ID, seis meses por cliente e reconciliação de setembro. Ausentes 0,
IDs duplicados 0, perfis financeiros/demográficos idênticos sem ID/alvo
56, limites não positivos 0, idade fora de
18–100 0. Valores incomuns preservados: 3,932 faturas
negativas e 36,897 pagamentos iguais a zero no total das seis colunas.
Perfis iguais podem pertencer a clientes distintos.

| Campo | Ausentes | Distintos | Mín. | Máx. | Negativos | Zeros |
| --- | --- | --- | --- | --- | --- | --- |
| id | 0 | 30000 | 1 | 30000 | 0 | 0 |
| limit_bal | 0 | 81 | 10000 | 1000000 | 0 | 0 |
| sex | 0 | 2 | 1 | 2 | 0 | 0 |
| education | 0 | 7 | 0 | 6 | 0 | 14 |
| marriage | 0 | 4 | 0 | 3 | 0 | 54 |
| age | 0 | 56 | 21 | 79 | 0 | 0 |
| pay_0 | 0 | 11 | -2 | 8 | 8445 | 14737 |
| pay_2 | 0 | 11 | -2 | 8 | 9832 | 15730 |
| pay_3 | 0 | 11 | -2 | 8 | 10023 | 15764 |
| pay_4 | 0 | 11 | -2 | 8 | 10035 | 16455 |
| pay_5 | 0 | 10 | -2 | 8 | 10085 | 16947 |
| pay_6 | 0 | 10 | -2 | 8 | 10635 | 16286 |
| bill_amt1 | 0 | 22723 | -165580 | 964511 | 590 | 2008 |
| bill_amt2 | 0 | 22346 | -69777 | 983931 | 669 | 2506 |
| bill_amt3 | 0 | 22026 | -157264 | 1664089 | 655 | 2870 |
| bill_amt4 | 0 | 21548 | -170000 | 891586 | 675 | 3195 |
| bill_amt5 | 0 | 21010 | -81334 | 927171 | 655 | 3506 |
| bill_amt6 | 0 | 20604 | -339603 | 961664 | 688 | 4020 |
| pay_amt1 | 0 | 7943 | 0 | 873552 | 0 | 5249 |
| pay_amt2 | 0 | 7899 | 0 | 1684259 | 0 | 5396 |
| pay_amt3 | 0 | 7518 | 0 | 896040 | 0 | 5968 |
| pay_amt4 | 0 | 6937 | 0 | 621000 | 0 | 6408 |
| pay_amt5 | 0 | 6897 | 0 | 426529 | 0 | 6703 |
| pay_amt6 | 0 | 6939 | 0 | 528666 | 0 | 7173 |
| default_next_month | 0 | 2 | 0 | 1 | 0 | 23364 |

Escolaridade por código: {'0': 14, '1': 10585, '2': 14030, '3': 4917, '4': 123, '5': 280, '6': 51}. Estado civil por código:
{'0': 54, '1': 13659, '2': 15964, '3': 323}. Códigos de status de setembro: {'-2': 2759, '-1': 5686, '0': 14737, '1': 3688, '2': 2667, '3': 322, '4': 76, '5': 26, '6': 11, '7': 9, '8': 19}.
A rotulagem de códigos ambíguos permanece numérica.
