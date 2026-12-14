# Dicionário de atributos

Cada linha abaixo é um atributo produzido pela função de transformação usada na ingestão, treino e inferência. A janela é abril a setembro de 2005, t₁ = abril e t₆ = setembro. Conjuntos B e C preservam os 19 originais financeiros descritos no [dicionário de dados](DATA_DICTIONARY.md). Grupo C usa os 40 derivados, grupo D usa somente os derivados.

Valores negativos de fatura permanecem nas séries. Utilização é uma aproximação a partir da fatura e pode superar 100%. Limites não positivos ou denominadores zero tornam a respectiva razão ausente. O status bruto é categórico. Derivados de atraso usam o indicador de código positivo e os códigos especiais não recebem ordenação contínua. O proxy pagamento/fatura compara volumes agregados e não mede a liquidação de uma fatura específica. Ausências que impossibilitam uma fórmula são mantidas como NaN; no treinamento ou na inferência, a imputação usa os parâmetros ajustados exclusivamente no treino ou fold. Nenhuma fórmula usa alvo, demografia, ID ou informações posteriores à janela.

| Atributo | Definição | Origem | Unidade |
| --- | --- | --- | --- |
| util_latest | u₆ | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_over_80 | nº de meses com uₜ > 0,80 ÷ 6 | BILL_AMT1–6 e LIMIT_BAL | fração |
| bill_range | máximo bₜ − mínimo bₜ | BILL_AMT1–6 | TWD |
| bill_window_change | b₆ − b₁ | BILL_AMT1–6 | TWD |
| zero_pay_months | contagem de pₜ iguais a zero | PAY_AMT1–6 | meses |
| pay_bill_proxy | Σpₜ ÷ Σmax(bₜ,0), se denominador positivo | PAY_AMT1–6 e BILL_AMT1–6 | fração |
| late_months | Σ I(statusₜ > 0) | PAY_0, PAY_2–6 | meses |
| late_fraction | late_months ÷ 6 | PAY_0, PAY_2–6 | fração |
| late_max | máximo de max(statusₜ,0) | PAY_0, PAY_2–6 | meses de atraso declarados |
| late_latest | max(status₆,0) | PAY_0 | meses de atraso declarados |
| late_run_latest | comprimento da sequência positiva que termina em setembro | PAY_0, PAY_2–6 | meses |
| late_run_max | maior sequência de meses consecutivos com status positivo | PAY_0, PAY_2–6 | meses |
| months_since_late | distância desde o último mês positivo, 6 quando nenhum | PAY_0, PAY_2–6 | meses |
| late_change | fração positiva nos últimos três meses − fração nos primeiros três | PAY_0, PAY_2–6 | fração |
| late_transitions | contagem de mudanças no flag de atraso entre meses adjacentes | PAY_0, PAY_2–6 | transições |
| late_recoveries | contagem de transições positivo → não positivo | PAY_0, PAY_2–6 | transições |
| util_mean | uₜ = faturaₜ / limite positivo; média dos seis valores | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_median | uₜ = faturaₜ / limite positivo; mediana dos seis valores | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_sd | uₜ = faturaₜ / limite positivo; desvio padrão populacional dos seis valores | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_max | uₜ = faturaₜ / limite positivo; máximo dos seis valores | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_min | uₜ = faturaₜ / limite positivo; mínimo dos seis valores | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_trend | uₜ = faturaₜ / limite positivo; inclinação de mínimos quadrados em t = 0…5 | BILL_AMT1–6 e LIMIT_BAL | fração por mês |
| util_recent_change | uₜ = faturaₜ / limite positivo; setembro − agosto | BILL_AMT1–6 e LIMIT_BAL | fração |
| util_half_change | uₜ = faturaₜ / limite positivo; média jul–set − média abr–jun | BILL_AMT1–6 e LIMIT_BAL | fração |
| bill_mean | bₜ = fatura registrada; média dos seis valores | BILL_AMT1–6 | TWD |
| bill_median | bₜ = fatura registrada; mediana dos seis valores | BILL_AMT1–6 | TWD |
| bill_sd | bₜ = fatura registrada; desvio padrão populacional dos seis valores | BILL_AMT1–6 | TWD |
| bill_max | bₜ = fatura registrada; máximo dos seis valores | BILL_AMT1–6 | TWD |
| bill_min | bₜ = fatura registrada; mínimo dos seis valores | BILL_AMT1–6 | TWD |
| bill_trend | bₜ = fatura registrada; inclinação de mínimos quadrados em t = 0…5 | BILL_AMT1–6 | TWD por mês |
| bill_recent_change | bₜ = fatura registrada; setembro − agosto | BILL_AMT1–6 | TWD |
| bill_half_change | bₜ = fatura registrada; média jul–set − média abr–jun | BILL_AMT1–6 | TWD |
| pay_mean | pₜ = pagamento registrado; média dos seis valores | PAY_AMT1–6 | TWD |
| pay_median | pₜ = pagamento registrado; mediana dos seis valores | PAY_AMT1–6 | TWD |
| pay_sd | pₜ = pagamento registrado; desvio padrão populacional dos seis valores | PAY_AMT1–6 | TWD |
| pay_max | pₜ = pagamento registrado; máximo dos seis valores | PAY_AMT1–6 | TWD |
| pay_min | pₜ = pagamento registrado; mínimo dos seis valores | PAY_AMT1–6 | TWD |
| pay_trend | pₜ = pagamento registrado; inclinação de mínimos quadrados em t = 0…5 | PAY_AMT1–6 | TWD por mês |
| pay_recent_change | pₜ = pagamento registrado; setembro − agosto | PAY_AMT1–6 | TWD |
| pay_half_change | pₜ = pagamento registrado; média jul–set − média abr–jun | PAY_AMT1–6 | TWD |
