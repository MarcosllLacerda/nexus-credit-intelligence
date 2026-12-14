# Auditoria técnica

Escopo: execução Full com 30.000 clientes UCI, fixture separada, implementação, testes locais e evidências da interface. A avaliação usa a partição e o modelo congelados.

| Achado | Relevância | Evidência e tratamento |
| --- | --- | --- |
| Cabeçalho deslocado na planilha | Alta | O leitor identifica o esquema na segunda linha e preserva 30.000 registros. CRC, SHA-256, único membro ZIP e tipos verificados. |
| Risco de inversão temporal | Alta | Ordem abril → setembro, PAY_6…PAY_0, com testes de ordem, inclinação e sequências. Dois testes dbt verificam relacionamentos de linhas mensais e a reconciliação compara status, fatura, pagamento e indicadores por cliente nos seis meses, com uma projeção independente das colunas UCI. |
| Limite repetido na projeção mensal | Alta | Snapshot com um limite por cliente. Limite total reconciliado em NT$ 5.024.529.680. Agregações mensais somam faturas e pagamentos por competência com TWD. |
| Perfis coincidentes em partições | Média | Nenhum ID compartilhado. Foram encontrados 28 perfis originais exatos em mais de uma partição, com IDs distintos. Quinze clientes do teste coincidiram com atributos de outro conjunto. AUC descritiva sem essas linhas foi 0,779574 ante 0,779568 original. O teste oficial permanece congelado. Igualdade de atributos não identifica uma mesma pessoa. |
| Potencial vazamento de alvo e ajuste global | Alta | Separação antes do ajuste. ID e alvo excluídos. Imputação e codificação dentro de cada fold. Escolha em validação, calibração separada e teste congelado depois do registro. Testes confirmam hashes e conjuntos. |
| Demografia e representatividade | Alta | A excluído da seleção, entrada extra rejeitada via Pydantic. Fairness com limiar de amostra, taxas agregadas e IC de seleção. Ausência de amostras contemporâneas limita extrapolação. |
| Atribuições e escala | Média | Teste numérico compara a soma SHAP com a saída original. Log-odds, PD e score rotulados separadamente. Interpretabilidade não é causalidade. |
| Política e drift | Alta | Política calculada na validação. Perturbações não reutilizam o rótulo na performance. Ausência induzida usa a quantidade de clientes mais próxima da fração solicitada por coluna, inclusive na fixture pequena. Valores de exposição e custos são hipóteses explícitas. |
| Exposição de dados e consultas | Alta | API agrega dados e limita exportação a uma lista de marts. Filtros são parâmetros SQL e os identificadores de ordenação vêm de enumeração. O ZIP e a linha histórica individual não são servidos. |
| Dependências e confiança TLS | Média | Vite atualizado para 6.4.6 após alerta do npm audit. Auditoria npm após a atualização retornou zero alertas. Build Docker usa o certificado fornecido pelo proxy como secret temporário para pip e urllib, preservando verificação. |
| Validação de interface | Média | Chromium exercitou os oito módulos, navegação móvel, paginação, filtros, scoring, política, drift e recuperação de erro. As capturas usam dados UCI e cenários de scoring sintéticos rotulados. |

## Escopo científico e pendências

- Uma coorte de Taiwan de 2005 permite teste aleatório estratificado, não validação temporal independente. As seis observações anteriores pertencem ao mesmo cliente. PSI observado é um contraste entre partições e não um histórico em produção.
- A busca foi restrita e comparável. Diagnósticos adicionaram subamostragem e sobreamostragem de linhas existentes dentro dos folds, sem interpolar perfis financeiros. A estabilidade da importância e o VIF foram examinados no treino. Esses diagnósticos não mudaram a seleção congelada.
- A comparação de calibradores, a estimação de IC por bootstrap e a auditoria de equidade são limitadas por uma partição e pela representatividade da coorte. Os casos demográficos raros não sustentam conclusões robustas.
- A referência visual mencionada na especificação não foi anexada. A interface segue as diretrizes textuais.
- Power BI Desktop não é suportado pelo ambiente Linux. Há CSVs, Power Query, medidas, relacionamentos e especificação das páginas para validação nativa. O fluxo local de reprodução está no README. Nenhuma publicação externa da aplicação foi autorizada.

## Auditoria da continuação

| Lacuna confirmada | Correção e verificação |
| --- | --- |
| A checagem de contagem mensal podia aceitar uma troca entre colunas de abril a agosto. | O teste dbt usa uma projeção explícita independente das 18 colunas mensais de origem. A checagem de snapshot cobre cliente, evento, limite e últimos valores. |
| O manifesto do modelo era comparado com o de ingestão, sem verificar as atribuições em disco. | A leitura valida identificadores, nomes das partições e SHA-256 recalculado. Um teste troca os conjuntos de dois clientes e confirma rejeição. |
| O IC de validação podia ser exibido ao lado de probabilidades calibradas diferentes daquelas usadas para calculá-lo. | O intervalo do painel de validação agora usa exatamente as PDs finais exibidas. O IC pareado original permanece separado no artefato de seleção. |
| A auditoria de grupos com poucos clientes podia expor proporções instáveis. | Grupos abaixo de dez pessoas mostram só contagens. Viés de calibração e taxas de erro têm ICs nos grupos com suporte. |
| O recorte no painel de carteira não era aplicado ao CSV. | A tabela e o CSV passam pela mesma consulta parametrizada. A exportação inclui o recorte inteiro antes da paginação. |

[Verificação e resultados da continuação](CONTINUATION.md)
