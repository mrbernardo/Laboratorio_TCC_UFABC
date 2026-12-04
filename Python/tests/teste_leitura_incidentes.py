# tests/teste_leitura_incidentes.py

# =====================================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável, Inferência Causal
# e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Tecnologias e Sistemas de Informação
#
# TESTE:
# Leitura de Incidentes Operacionais
#
# OBJETIVO:
# Validar a recuperação dos registros armazenados no Supabase através
# da camada de serviços.
#
# RESPONSABILIDADES:
# - Testar Service Layer
# - Testar Repository Layer
# - Confirmar leitura dos incidentes
# - Validar estrutura do DataFrame retornado
#
# TABELA UTILIZADA:
# laboratorio_tcc.incidentes_operacionais
#
# RESULTADO ESPERADO:
# Exibição dos primeiros registros armazenados e contagem total de
# incidentes.
#
# CAMADAS TESTADAS:
# Service
#   ↓
# Repository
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

from services.incidente_service import (
    obter_incidentes
)

dados = obter_incidentes()

print(dados.head())

print()

print(
    f"Total de registros: {len(dados)}"
)