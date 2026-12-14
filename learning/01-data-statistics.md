# Dados financeiros e estatística

O limite é o valor disponibilizado. A fatura é um valor registrado em uma data. O pagamento é um fluxo observado. O evento-alvo pertence ao horizonte seguinte. Repare que uma pessoa pode aparecer em seis competências com status distintos e um único rótulo. Juntar a fato mensal com o alvo facilita estudos por competência, mas aplicar um teste a todas as linhas como se as pessoas fossem independentes produziria erros-padrão excessivamente otimistas.

A arquitetura Bronze/Silver/Gold separa interpretação da origem de preparação analítica. Parquet lê seletivamente colunas. DuckDB faz agregação vetorizada sem um banco remoto. dbt declara dependências por referências entre modelos, e seus testes inspecionam as restrições após materializar as tabelas. Use chaves físicas e reconcilie montantes em vez de inferir integridade pelo tamanho de uma tabela.

Em uma variável assimétrica como limite, mediana e IQR = Q75−Q25 descrevem o centro e a faixa central em unidades originais. Desvio padrão é sensível a extremos. Somar faturas entre datas pode contabilizar valores repetidos e esconder transições. Use LAG para calcular a variação por cliente e depois agregue.

Mann–Whitney mede a tendência de valores de uma classe excederem os da outra. O efeito rank-biserial 2U/n₁n₀−1 indica direção e magnitude. Um IC bootstrap da diferença de medianas responde a uma pergunta diferente. O teste qui-quadrado usa a tabela atraso × evento; V de Cramér mede o tamanho da associação. Spearman correlaciona postos e descreve relações monotônicas. Ajuste BH quando examinar uma família de hipóteses.

**Exercício.** Execute a consulta A em [analysis.sql](../sql/analysis.sql). Alterar a função de janela para particionar por mês produz qual tipo de linha precedente? Repita a pergunta com um bootstrap por cliente. Compare a mediana da fatura de clientes com e sem atraso recente.

**Entrevista.** Por que o atraso de setembro tem interpretação diferente do PAY_6? PAY_0 é setembro, PAY_6 é abril. O mesmo código pertence a momentos diferentes. Uma direção cronológica invertida muda o sinal da inclinação e altera a interpretação de recuperação.
