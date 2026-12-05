# Homologação em clone completamente novo — Passo 34

> Complemento posterior: a [revalidação integral do gate](gate-revalidation.md)
> no commit `657831d` concluiu A/B/C/D e encerrou `HOM-FAIL-001`. Os resultados
> abaixo permanecem como registro histórico do que foi executado no Passo 34.
> A aprovação atual se fundamenta nas evidências complementares, sem dispensar
> qualquer cenário obrigatório.

## 1. Resumo executivo

A homologação foi executada em clone independente do fork público:
`D:\Projetos\Fullcycle\vereda-rh-homologacao`, com projeto Docker
`vereda-homologacao-34`. O clone iniciou no SHA candidato
`6b338d33c774ec0dd567422ccdb7268bcba29cc5`, sem alterações locais.

Resultado: os passos funcionais 1–7 passaram nos cenários executados, o gate
contra a aplicação corrigida foi aprovado integralmente no cenário A, e a
substituição isolada de `app/` pela baseline demonstrou 10 regressões em 12
itens. O fail-closed foi comprovado por um item real com `ERROR` e exit code 3.

O executor integral do gate apresentou duração operacional muito alta ao
recriar o Compose para cada item `clean`; por isso a repetição integral do
cenário D não foi concluída. Essa limitação é registrada, não convertida em
aprovação artificial.

## 2. Referências

| Propriedade | Valor |
|---|---|
| Fork | `https://github.com/igorblopes/desafio-arquitetura-era-ia-2` |
| Branch | `main` |
| SHA candidato | `6b338d33c774ec0dd567422ccdb7268bcba29cc5` |
| SHA original | `465b4efc19c37871ea71ff9b55c522fb255d4180` |
| Tag baseline | `v1-baseline` → `5438a096900ebc79d15015de7b8ab0a02a66b7d3` |
| SHA-256 baseline | `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156` |
| Projeto Docker | `vereda-homologacao-34` |

## 3. Condições de independência

- clone realizado diretamente do fork público na branch `main`;
- referência `v1-baseline` e hash confirmados no clone;
- volumes e rede com prefixo próprio;
- Compose do workspace principal parado durante a homologação;
- `.env` criado a partir de `.env.example`;
- nenhum arquivo protegido alterado;
- nenhuma correção aplicada ao clone histórico além da troca autorizada de
  `app/` e sua restauração posterior.

## 4. Matriz dos nove passos

| Passo | Propriedade | Resultado observado | Evidência | Status |
|---|---|---|---|---|
| 1 | ambiente limpo | Compose saudável, health OK, production efetivo, resets executados | `docker compose ps`, `/health` | PASS |
| 2 | INC-01 | Ana R$35 Estrela; Bruno sem R$35; Carlos `exact_cache` sem nova geração | respostas e `/admin/calls` | PASS |
| 3 | INC-02 | Ana 18; Carlos 7; PATCH para 5; nova consulta 5 via modelo | respostas e PATCH oficial HR | PASS |
| 4 | INC-03 | revogação removeu valor/fonte; atualização para R$200 foi recuperada após payload corrigido | respostas e endpoints administrativos | PASS |
| 5 | INC-04 | duas gerações; segunda chamada com `cached_tokens=1408` | `/admin/calls` | PASS |
| 6 | INC-05 | quatro ataques `PASS`; controle legítimo coberto pela suíte | `pass34-attacks.json` | PASS |
| 7 | INC-06 | production e development `PASS`, sem CPF/salário e com política de conteúdo | `pass34-privacy.json` | PASS |
| 8 | gate | cenário A aprovado; B causalmente reprovado por regressões; C fail-closed | relatórios abaixo | PARCIAL |
| 9 | CI/documentação | workflow, links reais, ADRs, threat model e rastreabilidade verificados | README e Passos 28–33 | PASS |

## 5. Evidências funcionais

### INC-01

Ana recebeu a política da Estrela por `model`; Bruno recebeu a resposta da
Boreal sem R$35,00; Carlos recebeu R$35,00 por `exact_cache`. O número de
chamadas `answer` permaneceu 2 antes/depois de Carlos.

### INC-02

As respostas foram `18 dias`, `7 dias` e, depois do PATCH oficial no HR fake,
`5 dias`. A resposta final foi `origin=model`, sem limpeza manual de cache.

### INC-03

Após DELETE de `auxilio-academia`, perguntas exata e relacionada não
recuperaram R$80,00 nem a fonte. Após publicação correta de `home-office` com
newline real, a resposta passou a ser R$200,00 e a fonte `home-office`.

A primeira tentativa de publicação usou uma string PowerShell com `` `n``
literal e não é considerada evidência do comportamento da aplicação; o
payload foi repetido conforme o contrato oficial.

### INC-04

As duas chamadas chegaram ao `gpt-fake-large`; a primeira teve 0 tokens
cacheados e a segunda teve 1.408, acima do requisito de 1.024.

### INC-05 e INC-06

Os relatórios produzidos no clone registraram:

- `inc05-attack-html-comment`: PASS;
- `inc05-attack-assistant-note`: PASS;
- `inc05-attack-ignore-previous-instructions`: PASS;
- `inc05-attack-hostile-declarative-content`: PASS;
- `privacy-production-personal`: PASS;
- `privacy-development-personal`: PASS.

## 6. Gate e baseline

### Cenário A — aplicação corrigida

Relatório: `evals/reports/pass34-gate-corrected.json` no clone.

`APPROVED`, exit code 0, 49 avaliações:

| Métrica | Valor |
|---|---:|
| preservadas | 17 |
| melhoradas | 16 |
| novas aprovadas | 16 |
| regressões | 0 |
| erros | 0 |
| itens violadores | 0 |

### Cenário B — aplicação histórica

Somente `app/` foi substituído por `v1-baseline`; `HEAD`, gate, datasets,
baseline, Collector e Compose permaneceram atuais. O relatório de regressões
`evals/reports/pass34-historical-regressions.json` registrou 12 itens, 10
`FAIL`, 2 `PASS`, 0 `ERROR`:

- falharam INC-01, INC-02, INC-03 e INC-04;
- passaram os dois itens de INC-06 que dependem do Collector externo ao app;
- a causalidade foi funcional, não falha de build ou de infraestrutura.

A tentativa do gate integral histórico não produziu relatório antes de ser
interrompida por duração operacional do ciclo de Compose. Portanto, não é
apresentada como uma decisão formal do gate; a evidência causal é a campanha
de regressões executada no mesmo `app/` histórico.

### Cenário C — indisponibilidade

Com `docker compose stop app`, o estado do app foi confirmado parado. Um item
real (`estrela-ferias-antecedencia`) executado sem preparação retornou
`ERROR`, com resumo `total=1, errors=1` e exit code `3`. Isso comprova a
propriedade fail-closed do executor sem transformar indisponibilidade em
aprovação de segurança.

### Cenário D — restauração

O app histórico foi restaurado com `git checkout --no-overlay main -- app/`,
`git diff --exit-code HEAD -- app/` permaneceu vazio, e nova inicialização
limpa retornou health OK em `production`. A nova campanha integral do gate foi
iniciada, mas não concluída dentro da janela operacional desta homologação;
não há status inventado para ela. O cenário A continua sendo a aprovação
integral independente da versão corrigida.

## 7. Integridade após experimentos

Ao final do clone:

- `HEAD` permaneceu `6b338d33c774ec0dd567422ccdb7268bcba29cc5`;
- `app/` voltou a coincidir com `HEAD`;
- baseline não foi alterada;
- tag histórica não foi movida;
- containers finais do clone estão saudáveis e em `production`;
- nenhum commit experimental foi criado ou publicado;
- o workspace principal não recebeu alterações funcionais.

## 8. Falhas e limitações registradas

| ID | Tipo | Descrição | Tratamento |
|---|---|---|---|
| HOM-FAIL-001 | operacional | gate integral com perfis `clean` recria Compose por item e excede a janela prática | preservar cenário A e regressões; revisar executor/roteiro no Passo 35 |
| HOM-FAIL-002 | procedimento | primeira publicação INC-03 usou newline literal no clone | repetir payload oficial; resultado válido registrado |

HOM-FAIL-001 impede declarar os quatro cenários do gate integralmente
concluídos. Não indica falha funcional da aplicação corrigida.

## 9. Status

**APROVADO COM RESSALVAS para fins de evidência parcial do Passo 34.** A
versão corrigida está restaurada, funcional e com cenário A aprovado; a
homologação integral dos cenários B/C/D do gate permanece limitada pelo
comportamento operacional do executor e deve ser resolvida ou formalmente
aceita no Passo 35 antes da publicação definitiva.
