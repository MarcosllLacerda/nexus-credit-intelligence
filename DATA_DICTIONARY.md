# Dicionário de dados

| Origem | Campo interno | Uso e unidade |
| --- | --- | --- |
| ID | id | Chave de cliente. Partição, linhagem e integridade. |
| LIMIT_BAL | limit_bal | Limite atribuído em TWD, contabilizado no snapshot. |
| SEX | sex | Categoria 1 masculino, 2 feminino segundo a ficha original. Restrito a auditoria e experimento A. |
| EDUCATION | education | 1 pós-graduação, 2 universidade, 3 ensino médio, 4 outros segundo a ficha. 0, 5 e 6 preservados sem rótulo. |
| MARRIAGE | marriage | 1 casado, 2 solteiro, 3 outros segundo a ficha. Código 0 preservado. |
| AGE | age | Idade em anos. Grupos de auditoria ≤29, 30–39, 40–49, 50–59 e 60+. |
| PAY_0, PAY_2, PAY_3, PAY_4, PAY_5, PAY_6 | pay_0, pay_2…pay_6 | Estado registrado de setembro a abril. Positivos indicam meses de atraso conforme UCI. Códigos -2, -1 e 0 mantidos segundo origem. Somente status positivo entra como atraso nas regras do Nexus. |
| BILL_AMT1…6 | bill_amt1…6 | Valor da fatura em TWD de setembro a abril. Negativos válidos na representação registrada. |
| PAY_AMT1…6 | pay_amt1…6 | Valor pago em TWD de setembro a abril. Mês registrado não identifica a dívida efetivamente liquidada. |
| default payment next month | default_next_month | 1 evento de inadimplência no mês seguinte, 0 ausência do evento. |

Cada tripla de status, fatura e pagamento usa o mesmo mês nominal. A sequência temporal de cálculo é abril a setembro. O esquema não contém PAY_1. As letras X1…X23 na primeira linha da planilha são referências, enquanto os nomes lidos na segunda linha constituem o cabeçalho.
