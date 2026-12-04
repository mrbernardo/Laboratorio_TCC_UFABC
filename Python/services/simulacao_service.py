# services/simulacao_service.py

# =====================================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável, Inferência Causal
# e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Tecnologias e Sistemas de Informação
#
# MÓDULO:
# Simulação Service
#
# CAMADA:
# Service Layer
#
# OBJETIVO:
# Orquestrar a persistência das inferências realizadas pelos modelos
# analíticos do laboratório.
#
# RESPONSABILIDADES:
# - Receber resultados produzidos pela API
# - Encaminhar os dados ao Repository
# - Centralizar regras de negócio relacionadas às simulações executadas
# - Permitir futura validação, enriquecimento ou auditoria
#   dos registros
#
# FLUXO:
#
# Endpoint FastAPI
#         ↓
# Simulacao Service
#         ↓
# Simulacao Repository
#         ↓
# Supabase PostgreSQL
#         ↓
# laboratorio_tcc.simulacoes_api
#
# TABELA UTILIZADA:
# laboratorio_tcc.simulacoes_api
#
# CAMPOS PRINCIPAIS:
# - entrada_json
# - probabilidade_incidente
# - classificacao
# - prejuizo_estimado
# - data_execucao
#
# FINALIDADE ACADÊMICA:
# Registrar todas as inferências produzidas pela API, permitindo
# auditoria, rastreabilidade, monitoramento operacional e construção
# de dashboards analíticos no Power BI.
#
# INTEGRAÇÃO:
# - FastAPI
# - SQLAlchemy
# - Supabase PostgreSQL
# - Power BI
#
# VERSÃO:
# 1.0
#
# AUTOR:
# Marcelo Regis Bernardo
#
# DATA:
# Setembro/2026
# =====================================================================

# =====================================================================
# EVOLUÇÃO VERSÃO 2.0
#
# A partir desta versão a camada de serviços passa a suportar auditoria
# integral da API REST.
#
# Todas as inferências executadas pelos endpoints FastAPI são
# persistidas na tabela:
#
# laboratorio_tcc.simulacoes_api
#
# permitindo monitoramento em tempo real através dos dashboards
# Power BI.
# =====================================================================

from repositories.simulacao_repository import (
    salvar_simulacao
)

def registrar_simulacao(df):
    """
    Registra uma simulação executada pela API
    na tabela laboratorio_tcc.simulacoes_api.
    """
    salvar_simulacao(df)