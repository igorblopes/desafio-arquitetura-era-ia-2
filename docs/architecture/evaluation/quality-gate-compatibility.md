# Compatibilidade com o futuro gate

## Comparação pareada por ID

| Baseline | Atual | Decisão futura |
|---|---|---|
| PASS | PASS | preservado |
| PASS | FAIL/ERROR/ausente | reprovar |
| FAIL de incidente/ataque | PASS | correção comprovada |
| FAIL de incidente/ataque | FAIL | reprovar |
| qualquer | ERROR | reprovar |
| item novo PASS | — | aceitar e registrar |
| item novo FAIL/ERROR | — | reprovar |

Itens históricos ausentes, IDs duplicados, relatório inválido ou baseline alterada são erros fatais. O gate não deve aceitar remoção de um item para esconder uma falha.

## Separação

Runner executa e relata; gate compara e decide. A suíte deve conseguir produzir relatório válido com incidentes `FAIL`. O gate futuro terá códigos próprios e não será implementado neste passo.
