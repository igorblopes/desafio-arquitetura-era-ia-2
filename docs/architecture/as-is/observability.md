# Observabilidade AS-IS

`telemetry.py:12-21` cria `TracerProvider` com `service.name=vereda-assistant` e `deployment.environment.name=APP_ENV`, usa `OTLPSpanExporter` para `{OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces` e `BatchSpanProcessor`. No Compose, o endpoint é Jaeger diretamente.

`main.py:54-91` cria um único span raiz `ask`; atribui tenant, employee e question no início. Em cache hits registra origin e retorna. No caminho do modelo, registra origin, prompt, answer e total_tokens. Não há spans explícitos por cache, retrieval ou chamada HTTP do provider no código da aplicação, nem atributos GenAI padronizados visíveis.

`APP_ENV` existe em config, mas Compose fixa `production`. Não existe política de captura por ambiente ou redaction no pipeline original. A aplicação inclui dados de HR no prompt e os coloca em atributos de span no caminho do modelo; CPF/salário são, portanto, superfícies de exposição documentadas, não corrigidas nesta etapa.

No runtime limpo do Passo 2, a API do Jaeger listou `vereda-assistant` após o smoke test (`RUNTIME`). A ausência de conteúdo ou a composição completa do trace não foi usada como prova de correção.
