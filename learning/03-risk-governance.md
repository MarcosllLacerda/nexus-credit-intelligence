# Score, explicabilidade e governança

A probabilidade modelada está condicionada aos dados históricos até setembro. Odds bons:maus = (1−p)/p. O score soma 50 pontos quando as boas odds dobram antes da saturação em 300–850. A PD de 20% equivale a odds 4:1 e score 600. O score é uma forma de apresentar probabilidades e não modifica a qualidade do modelo.

SHAP divide a saída original entre um valor-base e contribuições por atributo. Em LightGBM a demonstração explica log-odds. Para retornar à probabilidade original, aplique a função logística à soma completa. Depois da calibração, o efeito não equivale a uma decomposição direta de probabilidade. Permutação quebra a informação associada a uma coluna e mede a mudança de AUC. Atributos correlacionados podem substituir informação uns dos outros. PDP/ICE variam apenas uma coluna; contrafactuais financeiros exigiriam coerência adicional.

Uma auditoria de equidade compara métricas agregadas. Taxa de seleção mede a fração abaixo do corte de PD. TPR mede detecção entre os eventos reais. Quando prevalências diferem, medidas podem entrar em tensão. Um IC de Wilson reporta a incerteza da proporção de seleção. A inferência de scoring não aceita demografia. Atributos financeiros ainda podem servir como proxies, e o histórico de uma coorte não representa uma população universal.

EL = PD × LGD × EAD. Suponha PD 0,2, LGD 0,45 e EAD hipotética NT$ 50.000. EL simulada = NT$ 4.500. Subir o corte permite mais perfis e pode aumentar os riscos e as perdas simuladas. FP corresponde a bloquear um não evento e FN a selecionar um evento na política de laboratório. Alterar custos significa alterar a hipótese econômica, não inferi-la dos dados.

**Exercício.** Simule dois cortes e fixe os resultados lado a lado. Depois mude apenas a LGD. A perda esperada muda, mas a taxa de aceitação permanece idêntica. Descreva o cálculo que permite isso.

**Entrevista.** Se o SHAP de atraso recente é positivo, por que não seria válido orientar o cliente a mudar esse campo? O atributo representa uma observação histórica. A contribuição não estima o efeito causal de uma intervenção e a alteração artificial quebraria a rastreabilidade.
