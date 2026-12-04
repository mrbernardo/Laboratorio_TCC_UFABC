# api/auditoria.py
# ============================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável,
# Inferência Causal e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Inteligência Artificial
#
# MÓDULO:
# Auditoria da API
#
# ARQUIVO:
# auditoria.py
#
# CAMADA:
# API Support Layer
#
# OBJETIVO:
# Centralizar o registro de auditoria das inferências
# executadas pelos endpoints da API REST.
#
# RESPONSABILIDADES:
# - Registrar automaticamente todas as chamadas da API
# - Persistir informações de entrada e saída
# - Garantir rastreabilidade operacional
# - Apoiar governança dos modelos analíticos
# - Disponibilizar dados históricos para Power BI
# - Permitir monitoramento e auditoria da solução
#
# FLUXO:
#
# Endpoint FastAPI
#         ↓
# Auditoria API
#         ↓
# Simulacao Service
#         ↓
# Simulacao Repository
#         ↓
# Supabase PostgreSQL
#         ↓
# laboratorio_tcc.simulacoes_api
#
# INFORMAÇÕES REGISTRADAS:
# - endpoint
# - entrada_json
# - probabilidade_incidente
# - classificacao
# - prejuizo_estimado
# - data_execucao
#
# FINALIDADE ACADÊMICA:
# Garantir que todas as inferências executadas pela API
# sejam devidamente registradas para fins de auditoria,
# governança, monitoramento operacional, explicabilidade
# e construção dos dashboards analíticos apresentados
# no Power BI.
#
# TECNOLOGIAS:
# - FastAPI
# - Pandas
# - SQLAlchemy
# - PostgreSQL
# - Supabase
#
# VERSÃO:
# 1.0
#
# AUTOR:
# Marcelo Regis Bernardo
#
# DATA:
# Setembro/2026
# ============================================================

from datetime import datetime, UTC
import pandas as pd

from services.simulacao_service import (
    registrar_simulacao
)


def registrar_auditoria(
        endpoint,
        entrada_json,
        probabilidade_incidente=None,
        classificacao=None,
        prejuizo_estimado=None,
        tempo_execucao_ms=None
):
    """
    Registra qualquer inferência executada pela API.

    Todos os endpoints devem chamar esta função.
    """

    df_simulacao = pd.DataFrame([{
        "endpoint": endpoint,
        "entrada_json": entrada_json,
        "probabilidade_incidente": probabilidade_incidente,
        "classificacao": classificacao,
        "prejuizo_estimado": prejuizo_estimado,
        "data_execucao": datetime.now(UTC),
        "tempo_execucao_ms": tempo_execucao_ms
    }])

    registrar_simulacao(df_simulacao)