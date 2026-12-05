# Identidade e tenancy AS-IS

## Mapa de propagação

```mermaid
sequenceDiagram
  participant U as Usuário
  participant E as Edge
  participant A as App
  participant H as HR fake
  U->>E: Bearer token
  E->>E: map token → tenant/employee/role
  E->>A: X-Tenant-Id, X-Employee-Id, X-Role
  A->>A: require_tenant / require_hr
  A->>H: GET /tenants/{tenant}/employees/{employee}
```

| Token | Tenant | Employee | Papel |
|---|---|---|---|
| `tok-ana` | estrela | E001 | employee |
| `tok-carlos` | estrela | E002 | employee |
| `tok-rh-estrela` | estrela | vazio | hr |
| `tok-bruno` | boreal | B001 | employee |
| `tok-daniela` | boreal | B002 | employee |
| `tok-rh-boreal` | boreal | vazio | hr |

`edge/nginx.conf` sobrescreve headers do cliente. `main.py` usa tenant para retrieval, documentos e HR; employee apenas para decidir/consultar dados pessoais; role apenas para administração. `cache.py` recebe somente question/embedding, sem identidade. Esta ausência é um ponto prioritário de investigação, não causa comprovada nesta etapa.

Autenticação é simulada na borda; autorização é aplicada pela aplicação para tenant presente e papel RH. Isolamento lógico de dados depende de cada componente consumidor.
