# Estrutura do prompt e prefix caching

## Decisão

As instruções estáticas do assistente permanecem no início do system prompt.
A data e a hora atuais continuam no mesmo system message, mas depois do manual
estável. O conteúdo dinâmico da requisição — empresa, pergunta, colaborador e
trechos recuperados — permanece no user message.

```mermaid
flowchart LR
    S[system: manual estático] --> T[system: data/hora atual]
    T --> U[user: TASK + pergunta + empresa + contexto]
    U --> M[provider / modelo]
```

Antes da correção, o prompt era `data/hora → manual estático → conteúdo
dinâmico`. Como o provider compara prefixos desde o primeiro caractere, a
variação temporal interrompia o prefixo antes do manual. Depois da correção, o
manual completo precede a primeira divergência temporal e fornece mais de 1.024
tokens estáveis para chamadas elegíveis.

## Contratos preservados

- A data e a hora continuam sendo geradas com `datetime.now(BRT)` em cada
  chamada; não há congelamento, arredondamento artificial ou alteração do
  relógio.
- A tarefa `TASK: answer`, a pergunta, empresa, contexto documental e contexto
  pessoal continuam disponíveis nas mesmas mensagens funcionais.
- O provider, sua tokenização, preços, janela de cinco minutos e blocos de 128
  tokens não foram modificados.
- Cache exato/semântico, política pessoal, retrieval, telemetria e contratos
  HTTP permanecem fora da mudança estrutural, salvo a correção do avaliador que
  lê `cached_tokens` no evidence real da chamada.

## Evidência do simulador

Na referência imediatamente anterior, as duas chamadas oficiais foram ao
modelo, com 1.657 e 1.643 tokens de entrada, mas registraram `0` tokens
cacheados e custos de US$ 0,0044925 e US$ 0,0045175.

Após a reorganização, as chamadas permaneceram distintas e ao modelo. A segunda
registrou 1.408 tokens cacheados, custo de US$ 0,0013495 e redução de 70,10%
no custo da segunda chamada. No par completo, a redução observada foi de
35,16% (US$ 0,0090100 para US$ 0,0058420). Esses valores são específicos ao
provider-fake e às duas perguntas do cenário.

O provider conta tokens como `ceil(caracteres / 4)` e só reaproveita prefixos
com pelo menos 1.024 tokens, arredondados em blocos de 128. Portanto, o
resultado demonstra o contrato do simulador, não uma garantia universal para
qualquer provider ou tokenizer real.

## Riscos residuais

Mudanças no manual, no modelo, na serialização, nos documentos recuperados ou
em conteúdo dinâmico antes do manual podem reduzir o prefixo compartilhado.
O prefix caching também não é cache de resposta, não garante atualidade,
autorização ou isolamento de dados.
