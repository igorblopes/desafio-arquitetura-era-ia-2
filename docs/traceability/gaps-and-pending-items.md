# Lacunas, órfãos e pendências

| ID | Lacuna | Tipo | Criticidade | Tratamento/status |
|---|---|---|---|---|
| GAP-001 | Autenticação/autorização reais não foram exercitadas | experimental/arquitetural | média | residual do threat model; Passo 33+ |
| GAP-002 | ACL e retenção de Jaeger não são demonstradas | arquitetural | média | residual; exigir em produção |
| GAP-003 | Permission-aware vector store e embedding inversion não foram testados | segurança | média | residual LLM08; ampliar avaliações futuras |
| GAP-004 | Branch protection não foi comprovada | governança | média | Passo 33/34, não declarar como existente |
| GAP-005 | Novas formas de prompt injection não cobertas pelos quatro ataques | segurança | média | ampliar corpus adversarial no Passo 33+ |
| GAP-006 | Relatórios do CI têm retenção externa limitada | evidência | baixa | manter links e artefatos enquanto disponíveis |
| GAP-007 | `evals/reports/` contém múltiplas execuções históricas sem um manifesto de execução única | documental | baixa | catálogo identifica o escopo; Passo 32 pode selecionar referências |
| GAP-008 | Não há implementação de verificador automático de links/IDs global | automação | baixa | validação manual reproduzível neste passo |

## Órfãos investigados

Os datasets, reports, ADRs, incidentes, componentes protegidos e documentos de
observabilidade possuem ao menos um vínculo no catálogo ou nas matrizes. Os
relatórios históricos de tentativas e repetição são evidências de execução,
não novas fontes de requisito. Não foram criados vínculos artificiais para
eliminá-los.

## Pendências futuras

As lacunas acima não são falhas de integridade da entrega atual. Elas devem
ser reavaliadas na auditoria de restrições, no clone limpo e na homologação
final; não autorizam declarar segurança de produção ou bloqueio automático de
merge.
