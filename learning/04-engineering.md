# Operação e engenharia

A separação de aquisição, ingestão, materialização, treino, avaliação e serving permite rerodar partes sem recalcular outras. Os manifestos vinculam entrada, divisão e modelo por hash. O registro MLflow organiza execuções, hiperparâmetros, artefatos e versões de modelos. Registre a configuração antes de abrir o teste e não selecione artefatos pela visualização retrospectiva do teste.

Um monitor verifica mudanças de distribuição. PSI compara participações atuais e de referência por bins; quantis do treino e pseudocontagens estabilizam a estimativa. JS é simétrico. Wasserstein mede o deslocamento na escala física. KS mede a maior diferença das ECDFs. Atribuições pequenas de PSI não certificam estabilidade. Sem rótulos relevantes para a coorte pós-mudança, o ROC-AUC permanece indisponível.

FastAPI valida o formato de entrada e fornece OpenAPI. Consultas usam parâmetros quando recebem valores de filtro. React conserva estado de controle separado do dado científico carregado. Testes de navegador verificam transições, elementos acessíveis e a recuperação de 503. Docker fornece as mesmas dependências em ambientes distintos. CI usa a fixture determinística em vez de baixar a planilha ou treinar rotineiramente o perfil Full.

**Exercício.** Reduza pagamentos e inspecione mudança em PSI de pagamento, PSI de score e bins de ausência. Compare com o cenário de ausência. Por que duas perturbações com mesmo PSI de score podem exigir investigações distintas? Compare diferença de origem, qualidade e comportamento do pipeline.

**Entrevista.** Como investigar queda de desempenho após lançamento? Verifique primeiro qualidade, cobertura dos dados e mudança de população. Trate desempenho medido com rótulos maturados como evidência separada da mudança de entrada. Revise definição de desfecho, coorte, horizonte, calibrador e disponibilidade de atributos antes de retreinar.
