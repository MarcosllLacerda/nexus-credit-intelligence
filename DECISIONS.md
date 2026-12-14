# Decisões técnicas e científicas

- **Partição por cliente.** Estratificamos 60/10/10/20 com a seed 42 antes das análises que influenciam decisões. O alvo observado é a classe positiva. CV é estratificada no treino, cinco folds na base real e três na fixture.
- **Seleção pré-definida.** Excluímos A da elegibilidade e preferimos Brier entre candidatos a até 0,002 AUC do melhor elegível. A quantidade de entradas e o nome desempataram a ordenação. As quatro classes de algoritmo foram treinadas nos mesmos grupos. A busca restrita foi manual e registrada.
- **Mensalização.** PAY_0 é setembro. Status especiais ficam categóricos no modelo e valores positivos geram flags de atraso. Faturas negativas permanecem nos dados. Somente a proxy de EAD por fatura usa o piso zero.
- **Corte e escala.** Corte demonstrativo de PD de 25% pré-fixado. Faixas separadas por 12%, 25% e 45%, parâmetros didáticos. Score = 600 + (50/ln 2) × ln(odds bons:maus / 4), limitado a [300,850], com p limitado internamente a [10⁻⁶,1−10⁻⁶].
- **Calibração.** Original, sigmoide e isotônica comparadas fora dos folds na coorte reservada de calibração. A probabilidade original foi selecionada no perfil Full. Esse resultado é válido para esta comparação.
- **Stack.** Recharts oferece interação suficiente e mantém o frontend em React com tipagem. O modelo dimensional usa dbt/DuckDB e a versão do modelo usa MLflow local. A exportação Power BI é complementar. Nenhuma chave de API ou serviço pago é requisito.
- **Referência visual.** A especificação e o ZIP chegaram sem uma imagem de referência. A composição foi desenvolvida a partir da paleta, tipografia e densidade indicadas no texto.
- **Perfis.** Demo é uma fixture de 400 clientes. Development e Full usam 30.000 clientes, com variação na quantidade de árvores, busca ponderada e orçamento de bootstrap.
