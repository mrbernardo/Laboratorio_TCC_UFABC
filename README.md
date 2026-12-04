# Plataforma Analítica Integrada para Gestão de Risco Operacional

## Sobre o Projeto

Projeto desenvolvido como Trabalho de Conclusão de Curso da Pós-Graduação Lato Sensu em Tecnologias e Sistemas de Informação da Universidade Federal do ABC (UFABC).

A solução integra técnicas de:

- Aprendizado de Máquina
- Explicabilidade de Modelos
- Inferência Causal
- Análise Contrafactual
- Governança Analítica

aplicadas ao contexto da gestão do risco operacional.

---

## Arquitetura

![Arquitetura](Python/figures/arquitetura/arquitetura_geral.png)

---

## Tecnologias

- Python
- PostgreSQL
- Supabase
- FastAPI
- Power BI
- XGBoost
- SHAP
- DoWhy
- EconML
- DiCE

---

## Estrutura do Projeto

```text
api/
config/
data/
figures/
models/
pipeline/
reports/
repositories/
services/
tests/
```

## Funcionalidades

### Predição

- Identificação de incidentes operacionais

### Regressão

- Estimativa de perdas financeiras

### Explicabilidade

- SHAP

### Inferência Causal

- DoWhy
- EconML

### Análise Contrafactual

- DiCE

### Serviços

- FastAPI

### Monitoramento

- Power BI

## Execução

Instalar dependências:

```shell
pip install -r requirements.txt
```

Executar a API:

```shell
uvicorn api.main:app --reload
```

Acessar:

Acesse [`http://localhost:8000/docs`](http://localhost:8000/docs) no navegador.

## Autor

Marcelo Regis Bernardo<br>
Universidade Federal do ABC (UFABC)<br>
Pós-graduação Lato Sensu em Tecnologias e Sistemas de Informação
