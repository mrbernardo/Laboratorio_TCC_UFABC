# Arquitetura da Plataforma

## Visão Geral

A solução foi desenvolvida para demonstrar a utilização integrada de técnicas de aprendizado de máquina, inferência causal, análise contrafactual e monitoramento operacional para apoio à gestão do risco operacional.

## Componentes

### Base de Dados

- PostgreSQL
- Supabase

### Pipeline

- geração dos dados sintéticos
- preparação dos dados
- treinamento dos modelos

### Modelos Analíticos

- Modelo A: classificação de incidentes
- Modelo B: regressão de perdas financeiras

### Explicabilidade

- SHAP

### Inferência Causal

- DoWhy
- EconML

### Análise Contrafactual

- DiCE

### Serviços

- FastAPI

### Visualização

- Power BI