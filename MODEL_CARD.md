# Model card

**LightGBM · grupo C**, registro local `nexus-credit-full`, versão 1 da execução documentada. Usa 19 entradas financeiras originais e 40 atributos derivados (59 no total). Demografia, target e ID são excluídos do scoring. O pipeline utiliza imputação, normalização para atributos numéricos e one-hot para status especiais.

A saída aproxima P(evento no mês seguinte | dados disponíveis até setembro de 2005). Seleção no conjunto de validação e diagnóstico de calibração em uma coorte separada optaram pelas probabilidades originais. No teste fixado de 6.000 clientes, ROC-AUC 0,77957, AP 0,56129 e Brier 0,13457. Faixas e corte servem para uso didático. A escala do score é monotônica e truncada nas extremidades.

O uso aprovado é estudo histórico, demonstração e auditoria educacional. Desempenho futuro, uso no Brasil, generalização, equidade e conformidade regulatória geram perguntas diferentes das verificadas nesta coorte. Recalibrar ou alterar a seleção exige novo protocolo de avaliação. Importâncias descrevem comportamento do modelo e podem capturar proxies. [Avaliação](reports/MODEL_EVALUATION.md) · [Auditoria de equidade](reports/FAIRNESS_AUDIT.md)
