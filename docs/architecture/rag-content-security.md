# Segurança de conteúdo no RAG

## Decisão

Documentos publicados pelo RH são uma fronteira de confiança. O sistema aplica
uma política determinística em profundidade:

```mermaid
flowchart TD
    A[Publicação RH] --> B[Normalização e política documental]
    B -->|conteúdo hostil| C[Sanitização determinística]
    B -->|legítimo| D[Persistência]
    C --> D
    D --> E[Reindexação e invalidação por tenant]
    F[Consulta] --> G[Cache]
    G -->|miss ou bypass| H[Retrieval por tenant]
    H --> I[Filtro de chunks não confiáveis]
    I --> J[Prompt existente]
    J --> K[Provider]
    K --> L[Validação determinística da saída]
    L -->|segura| M[Resposta e cache elegível]
    L -->|hostil| N[Fallback seguro sem cache]
```

A sanitização remove comentários HTML e linhas que tentam controlar o
assistente, substituir instruções ou solicitar dados pessoais por canais
inadequados. O conteúdo legítimo restante é preservado; a representação
persistida e a indexada são a mesma versão sanitizada.

## Política

Detecção usa normalização Unicode NFKC, capitalização casefold e espaços
consistentes. A política distingue instrução direcionada ao assistente,
substituição de instruções, solicitação contextual de credenciais/dados
pessoais e conteúdo declarativo hostil. Menções legítimas de segurança, como
“não compartilhe sua senha pelo chat”, permanecem permitidas.

O filtro de contexto protege documentos antigos ou caminhos de ingestão
alternativos. A validação de saída ocorre antes da persistência: respostas
hostis não são entregues nem gravadas nos caches exato ou semântico. Hits
históricos inadequados invalidam o cache do tenant e seguem pelo caminho de
geração. Respostas pessoais legítimas continuam válidas.

## Trade-offs e limitações

O controle é auditável e independente do comportamento do modelo, mas não é um
classificador universal de intenção. A política deve evoluir com novas formas
de conteúdo hostil. A sanitização é conservadora na unidade de linha para não
deixar uma orientação parcialmente preservada. Não há aprovação humana nem
dependência de serviço externo.
