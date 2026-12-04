# API REST

A API foi implementada utilizando FastAPI.

## Endpoints

### GET /

Verificação de disponibilidade.

---

### POST /prever-incidente

Classificação de incidentes.

---

### POST /estimar-perda

Estimativa de perdas financeiras.

---

### POST /avaliar-risco

Avaliação integrada contendo:

- probabilidade
- classificação
- perda estimada

## Auditoria

Todas as chamadas são registradas na tabela simulacoes_api.