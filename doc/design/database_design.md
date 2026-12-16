# Entity relationships

```mermaid
erDiagram
  partner ||--o{ submission : owns
  submission ||--o| production : commissions
  submission ||--o| title : licenses
  production ||--o{ expense : costs
  production o|--o{ sponsor : attracts
  title }o--o{ genre : classified
  title ||--o{ season : contains
  season ||--o{ episode : contains
  partner ||--o{ favorite : saves
  title ||--o{ favorite : appears
  title }o--o{ offer : included
  product ||--o| offer : represents
  product ||--o{ order_line : sold
  order_line ||--o| pass : delivers
  transaction ||--o{ pass : funds
  partner ||--o{ pass : holds
  pass ||--o| royalty : accrues
  submission ||--o{ royalty : defines
```

Custom entities use the bay prefix. Direct offers also reference a single title. Unique constraints cover each line's grant, grant's royalty, production source, partner/title favorite and episode number within its season.
