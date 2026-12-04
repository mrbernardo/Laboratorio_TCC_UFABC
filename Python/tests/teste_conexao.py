# tests/teste_conexao.py

# =====================================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável, Inferência Causal
# e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Tecnologias e Sistemas de Informação
#
# TESTE:
# Conexão com Supabase PostgreSQL
#
# OBJETIVO:
# Validar a conectividade entre a aplicação Python e o banco de dados
# Supabase.
#
# RESPONSABILIDADES:
# - Testar carregamento do .env
# - Testar SQLAlchemy
# - Testar conexão PostgreSQL
# - Validar acesso ao schema laboratorio_tcc
#
# CONSULTA:
# SELECT COUNT(*)
# FROM laboratorio_tcc.incidentes_operacionais
#
# RESULTADO ESPERADO:
# Exibição da quantidade de registros armazenados na tabela de
# incidentes operacionais.
#
# CAMADAS TESTADAS:
# Python
#   ↓
# SQLAlchemy
#   ↓
# psycopg2
#   ↓
# Supabase PostgreSQL
#
# VERSÃO:
# 1.0
#
# DATA:
# Setembro/2026
# =====================================================================

import pandas as pd

from config.database import engine

query = """
SELECT COUNT(*)
FROM laboratorio_tcc.incidentes_operacionais
"""

df = pd.read_sql(
    query,
    engine
)

print(df)