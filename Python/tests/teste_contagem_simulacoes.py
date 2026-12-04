# tests/teste_contagem_simulacoes.py

# =====================================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável, Inferência Causal
# e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Tecnologias e Sistemas de Informação
#
# TESTE:
# Contagem de Simulações da API
#
# OBJETIVO:
# Validar a leitura da tabela de auditoria das inferências produzidas
# pela API.
#
# RESPONSABILIDADES:
# - Testar acesso à tabela simulacoes_api
# - Validar persistência das inferências
# - Confirmar integração Supabase
# - Apoiar auditoria e monitoramento
#
# TABELA UTILIZADA:
# laboratorio_tcc.simulacoes_api
#
# CONSULTA:
# SELECT COUNT(*)
# FROM laboratorio_tcc.simulacoes_api
#
# RESULTADO ESPERADO:
# Exibição do total de inferências registradas.
#
# FINALIDADE:
# Suportar a futura construção dos dashboards operacionais e de
# governança no Power BI.
#
# CAMADAS TESTADAS:
# Python
#   ↓
# SQLAlchemy
#   ↓
# Supabase
#
# VERSÃO:
# 1.0
#
# DATA:
# Setembro/2026
# =====================================================================

# =====================================================================
# TESTE:
# Contagem de Simulações
# =====================================================================

import pandas as pd

from config.database import engine

query = """
SELECT COUNT(*)
FROM laboratorio_tcc.simulacoes_api
"""

df = pd.read_sql(
    query,
    engine
)

print(df)