# Data card

Coorte de 30.000 clientes de cartão de Taiwan, com informações de abril a setembro de 2005 e desfecho no mês seguinte. Uma linha por cliente na origem e seis linhas mensais após transformar. É uma população histórica específica e sua construção não comprova representatividade externa.

A base registra limite, fatura, pagamento, status, demografia e evento-alvo binário. Não registra renda, patrimônio, taxas contratuais, exposição no default, perda realizada ou rótulos prospectivos por mês. Nenhum desses campos é imputado como se fosse observado. Os IDs ficam no runtime para rastreabilidade. CSVs e API fornecem agregações. Perfis de scoring da interface são sintéticos.

Há categorias incomuns de escolaridade e casamento, status especiais e faturas negativas. Consulte [qualidade da execução real](reports/DATA_QUALITY.md) e [licença e atribuição](DATA_SOURCES.md).
