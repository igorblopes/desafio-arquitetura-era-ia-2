# Riscos da suíte

| Risco | Prob. | Impacto | Mitigação | Residual |
|---|---|---|---|---|
| cache/chunks contaminados | alta | falso resultado | `clean` por cenário dependente | médio |
| provider/Jaeger indisponível | média | falso PASS | `ERROR` explícito e health/polling | baixo |
| trace antigo | média | evidência errada | correlação por run/janela | médio |
| IDs duplicados | média | comparação ambígua | validação pré-escrita | baixo |
| avaliador permissivo | média | falso positivo | testes unitários e regras estritas | médio |
| cleanup falha | média | contaminação seguinte | finally, abortar grupo e ERROR | baixo |
| retry de escrita | baixa | estado duplicado | sem retry automático | baixo |
| relatório expõe PII | média | novo incidente | evidência redigida/minimalista | baixo |
| baseline sobrescrita | baixa | perda histórica | caminho protegido e revisão | baixo |
| ordem inadequada | média | não reproduz | planner e grupo golden explícito | baixo |
| API interna muda | média | suíte frágil | priorizar APIs públicas, DB só complementar | médio |
| destruição fora do projeto | baixa | perda de dados | validar Compose/volume; nunca prune | baixo |
