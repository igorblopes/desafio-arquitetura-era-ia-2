# Referência original e integridade

## Identificação

| Campo | Valor |
|---|---|
| Repositório original | https://github.com/devfullcycle/desafio-arquitetura-era-ia-2 |
| Fork | https://github.com/igorblopes/desafio-arquitetura-era-ia-2 |
| Branch | `main` |
| SHA original adotado | `465b4efc19c37871ea71ff9b55c522fb255d4180` |
| SHA atual verificado | `ea0fc9d` (commit completo publicado após a documentação) |
| Data da verificação | 2026-12-05 (America/Sao_Paulo) |
| Tag `v1-baseline` | ainda não criada, conforme exigência do Passo 2 |

O SHA original foi obtido de `upstream/main` após `git fetch upstream`. Ele é a referência fixa para comparações futuras; não se deve depender somente da referência dinâmica do upstream.

## Remotes

`origin` aponta para `https://github.com/igorblopes/desafio-arquitetura-era-ia-2.git` e `upstream` aponta para `https://github.com/devfullcycle/desafio-arquitetura-era-ia-2.git`.

`origin/main` aponta para `ea0fc9d`; `upstream/main` aponta para `465b4ef`. A diferença entre eles é exclusivamente documentação auxiliar dos Passos 1 e 2. O commit do Passo 1 foi `487bca0 Criação de documentação e brief`; os commits deste passo são `3835ff9 docs: document environment setup and original reference` e `ea0fc9d docs: finalize original reference metadata`.

## Integridade verificada

O diff entre `upstream/main` e `HEAD` contém apenas os seis arquivos de `docs/planning/` produzidos no Passo 1. Não há alteração em `app/`, `compose.yaml`, `.env.example`, `evals/golden.jsonl` ou nos diretórios protegidos.

## Diretórios protegidos

Os seguintes paths permanecem idênticos à referência original: `app/`, `provider-fake/`, `hr-fake/`, `edge/`, `incidents/`, `app/knowledge_base/`, `evals/golden.jsonl`, `compose.yaml` e `.env.example`.

O golden dataset original continua intacto e os seis relatos e o anexo do INC-05 continuam presentes.

## Procedimento de comparação futura

Após `git fetch upstream`, comparar o SHA fixo com `git diff --exit-code 465b4efc19c37871ea71ff9b55c522fb255d4180 -- app/`; repetir para os diretórios protegidos, `evals/golden.jsonl`, `compose.yaml` e `.env.example`. Antes de qualquer baseline, verificar que `app/` ainda coincide com esse SHA.

A tag `v1-baseline` só poderá ser criada no Passo 14, após a suíte e o relatório histórico.

## Estado de trabalho

O ambiente operacional foi validado com o conteúdo original mais os documentos auxiliares. Nenhuma correção funcional ou arquitetural foi realizada. Os documentos deste Passo 2 foram registrados nos commits `3835ff9` e `ea0fc9d` e enviados ao `origin/main`.
