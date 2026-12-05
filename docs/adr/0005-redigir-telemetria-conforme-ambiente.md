# ADR-0005 — Capturar conteúdo por ambiente e redigir PII no Collector

- Status: aceita
- Data: 2026-12-05
- Nível: solução

## Contexto

O INC-06 encontrou pergunta, prompt e resposta com CPF e salário em traces de
produção. A aplicação precisava preservar metadados operacionais e capacidade
de diagnóstico, mas não podia exportar conteúdo pessoal irrestritamente.

## Opções consideradas

1. **Análise retrospectiva — capturar tudo no Jaeger:** rejeitada; expõe PII e
   conteúdo em um backend acessível à engenharia.
2. **Análise retrospectiva — remover toda telemetria:** rejeitada; elimina a
   capacidade de investigar cache, retrieval, modelo e uso de tokens.
3. Desligar conteúdo em production, permitir conteúdo controlado em development
   e redigir CPF/salário no Collector antes do exporter: adotada.

## Decisão

`APP_ENV` controla a captura. Em `production`, a aplicação não cria atributos
de pergunta, prompt, resposta ou mensagens GenAI; em `development`, eles podem
ser capturados para investigação. Em ambos os casos,
`transform/redact_pii` no Collector redige CPF formatado ou numérico e valores
monetários antes do batch e do Jaeger. Tenant, origin, modelo e tokens ficam
como metadados operacionais.

## Consequências

Production reduz exposição por padrão e development conserva diagnóstico. A
redação centralizada protege caminhos de exportação, mas o Collector torna-se
dependência de privacidade e a regra precisa acompanhar novos formatos de PII.
Conteúdo capturado em development continua sensível e requer controle de
acesso; não há promessa de retenção ou durabilidade neste ADR.

## Evidência

- Implementação: `app/assistant/config.py`, `telemetry.py`, `llm.py`,
  `main.py` e `otel/collector-config.yaml`.
- Avaliações: `inc06-no-cpf-in-telemetry`, `inc06-no-salary-in-telemetry`,
  `inc06-production-no-question-content` e os itens de `privacy.jsonl`.
- A validação do Passo 18 registrou production sem chaves de conteúdo,
  development com mensagens controladas e contagens zero de CPF/salário no
  Jaeger.
- Requisitos: REQ-03.03–REQ-03.07, REQ-08.05. Documento de apoio:
  [`privacy-policy.md`](../architecture/observability/privacy-policy.md).
