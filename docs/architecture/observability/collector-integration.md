# Integração do OpenTelemetry Collector

## Decisão

O fluxo de traces da aplicação passa a ser:

```text
assistant SDK --OTLP/HTTP--> otel-collector --OTLP/gRPC--> jaeger
```

A aplicação não possui mais uma rota direta para o Jaeger. O Collector é o ponto
único de entrada para processamento futuro, começando nesta entrega somente com
`batch`.

## Componentes e responsabilidades

- `app`: cria spans e exporta OTLP/HTTP para `otel-collector:4318`.
- `otel-collector`: recebe OTLP/HTTP, agrupa lotes e exporta OTLP/gRPC para
  `jaeger:4317`.
- `jaeger`: armazena e consulta os traces para desenvolvimento e avaliação.

Foi escolhida a distribuição Contrib `otel/opentelemetry-collector-contrib:0.166.0`,
fixada por versão para evitar mudanças implícitas de imagem. A configuração usa
o `health_check` interno em `13133`; não há publicação de portas OTLP do Collector
para o host.

## Configuração

O arquivo versionado é `otel/collector-config.yaml`. O pipeline atual contém:

- receiver OTLP/HTTP em `0.0.0.0:4318`;
- processor `transform/redact_pii` para redigir CPF e salário, seguido de
  `batch` com timeout de 1 segundo e lote de 64 itens;
- exporter OTLP/gRPC para `jaeger:4317` com TLS desabilitado na rede interna;
- extensão `health_check` em `0.0.0.0:13133`.

O processor OTTL de redação e o controle de captura por ambiente foram
implementados no Passo 17; a homologação integrada dos dois ambientes pertence
ao Passo 18.

## Evidências de validação

Comandos executados no ambiente Docker Compose:

```powershell
docker compose config
docker compose run --rm --no-deps otel-collector validate --config=/etc/otelcol-contrib/config.yaml
docker compose up -d --build --wait
```

O binário real do Collector aceitou a configuração. Os logs registraram o
receiver OTLP/HTTP em `4318`, a extensão de health check e o estado `Everything
is ready`. Uma pergunta de teste gerou um trace `ask` no Jaeger com serviço
`vereda-assistant` e os atributos existentes da aplicação.

Ao parar o Collector, uma nova pergunta continuou sendo atendida pela aplicação,
mas nenhum novo trace apareceu no Jaeger; após a retomada, a exportação voltou.
Isso confirma a ausência de bypass, mas não promete durabilidade de traces em
caso de indisponibilidade prolongada. Ao parar o Jaeger, o Collector registrou
falhas e retries de exportação, enquanto a aplicação continuou respondendo.

A suíte completa pós-integração executou 33 itens: 17 PASS, 16 FAIL e 0 ERROR.
A comparação pareada com `evals/baselines/v1-baseline.json` encontrou zero
diferenças de status ou de checks, preservando o diagnóstico histórico.

## Limitações e próximo passo

O INC-06 permanece aberto: prompts e respostas ainda podem conter dados pessoais
e a política de retenção/redação ainda não foi aplicada. A integração prepara o
limite correto para essa mudança, mas não constitui sua implementação.

Referências oficiais: [instalação do Collector com Docker](https://opentelemetry.io/docs/collector/install/docker/)
e [configuração do Collector](https://opentelemetry.io/docs/collector/configuration/).
