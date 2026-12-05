# Integração contínua do quality gate

O workflow `.github/workflows/quality-gate.yml` é uma orquestração fina do
mesmo comando oficial usado localmente:

```bash
python -m evals.gate --root . --environment production
```

Ele executa em `push`, `pull_request` e `workflow_dispatch`, sem filtros de
branch ou caminho. O runner `ubuntu-24.04` prepara Python 3.12, instala as
dependências declaradas, valida a baseline/tag e os diretórios protegidos,
reconstrói o Compose, verifica readiness, executa testes isolados e chama o
gate integral.

O workflow possui apenas `contents: read`, usa checkout sem credenciais
persistentes e não requer segredos externos. O `.env` é criado a partir do
`.env.example` e nunca é publicado como artefato. A política de qualidade não
é duplicada no YAML.

O exit code do gate é preservado. A coleta de evidências, o resumo do job e o
upload dos relatórios usam `always()` para preservar diagnóstico quando a
qualidade reprovar, sem converter a reprovação em sucesso. O cleanup executa
`docker compose down -v --remove-orphans` no mesmo `COMPOSE_PROJECT_NAME`.

Os artefatos têm retenção de 14 dias e contêm somente a allowlist de relatórios
redigidos, estado do Compose, versão, commit, ambiente efetivo e saída textual
do gate. Não são publicados `.env`, dumps de banco, traces brutos, prompts,
embeddings ou logs indiscriminados.

As execuções remotas homologadas estão registradas em
[`docs/validation/pass28-remote-ci.md`](../../validation/pass28-remote-ci.md),
com os SHAs, eventos, resultados, artefatos e o PR experimental. Os links
apontam somente para execuções efetivamente observadas no fork público.
