# Índice de decisões arquiteturais

Os registros usam o template [`0000-template.md`](0000-template.md). O nível
indica o escopo principal da responsabilidade decisória; impactos secundários
ficam descritos no conteúdo do ADR.

O [threat model](../threat-model.md) e sua [validação](../validation/threat-model-validation.md)
consolidam as ameaças, controles e riscos residuais relacionados a estas decisões.

| ADR | Título | Nível | Status | Incidentes relacionados |
|---|---|---|---|---|
| [0001](0001-cachear-apenas-respostas-compartilhaveis.md) | Escopar o cache por tenant e bypassar respostas pessoais | software | aceita | INC-01, INC-02 |
| [0002](0002-reconciliar-documentos-e-derivados.md) | Reconciliar documentos e invalidar derivados por tenant | solução | aceita | INC-03 |
| [0003](0003-estabilizar-prefixo-do-prompt.md) | Colocar conteúdo estático antes do tempo dinâmico | software | aceita | INC-04 |
| [0004](0004-filtrar-conteudo-hostil-do-rag.md) | Filtrar conteúdo hostil fora do modelo | solução | aceita | INC-05 |
| [0005](0005-redigir-telemetria-conforme-ambiente.md) | Capturar conteúdo por ambiente e redigir PII no Collector | solução | aceita | INC-06 |
| [0006](0006-centralizar-exportacao-no-collector.md) | Centralizar a exportação de traces no Collector | solução | aceita | INC-06 |
| [0007](0007-quality-gate.md) | Comparar cada avaliação e bloquear regressões no gate | solução | aceita | todos |

## Critério de classificação

`software` é usado para mecanismos internos de um componente, como chaves,
políticas e mensagens. `solução` é usado quando a decisão organiza componentes,
fronteiras ou responsabilidades do Vereda RH. Nenhuma decisão foi classificada
como `corporativa`: o escopo observado é a solução, não uma política transversal
da organização inteira.

## Relações principais

- ADR-0001 define escopo e elegibilidade que ADR-0002 invalida quando a base
  documental muda.
- ADR-0004 depende da invalidação de derivados do ADR-0002 e impede que
  conteúdo hostil seja persistido ou entregue antes do cache do ADR-0001.
- ADR-0005 usa a topologia do ADR-0006 para centralizar a redação.
- ADR-0007 valida os resultados de todos os ADRs por avaliações determinísticas
  e pelo workflow documentado no Passo 28.
