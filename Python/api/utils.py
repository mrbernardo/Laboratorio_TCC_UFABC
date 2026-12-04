# api/utils.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável,
# Inferência Causal e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Inteligência Artificial
#
# MÓDULO:
# API Utilities
#
# ARQUIVO:
# utils.py
#
# CAMADA:
# API Support Layer
#
# OBJETIVO:
# Centralizar funções utilitárias compartilhadas
# pelos endpoints da API REST.
#
# RESPONSABILIDADES:
# - Padronizar a transformação de payloads
# - Construir DataFrames compatíveis com os modelos
# - Evitar duplicação de código entre endpoints
# - Garantir consistência no pré-processamento
#   dos dados recebidos pela API
#
# FUNÇÕES PRINCIPAIS:
# - montar_dataframe_evento()
#
# FLUXO:
#
# EventoRisco (Pydantic)
#           ↓
# montar_dataframe_evento()
#           ↓
# Pandas DataFrame
#           ↓
# Modelo A (XGBoost)
# Modelo B (XGBoost)
#
# ENDPOINTS UTILIZADORES:
# - POST /prever-incidente
# - POST /estimar-perda
# - POST /avaliar-risco
#
# FINALIDADE ACADÊMICA:
# Padronizar a preparação dos dados de entrada
# utilizados pelos modelos analíticos do laboratório,
# garantindo reprodutibilidade e manutenibilidade
# da solução.
#
# TECNOLOGIAS:
# - FastAPI
# - Pandas
# - Pydantic
#
# VERSÃO:
# 1.0
#
# AUTOR:
# Bernardo
#
# DATA:
# Setembro/2026
# ============================================================


import pandas as pd

def montar_dataframe_evento(evento):
    df = pd.DataFrame([{
        "valor_transacao":
            evento.valor_transacao,
        "alta_frequencia_tempo":
            evento.alta_frequencia_tempo,
        "controle_coso":
            evento.controle_coso,
        "falha_controle_interno":
            evento.falha_controle_interno,
        "peso_categoria":
            evento.peso_categoria,
        "linha_negocio":
            evento.linha_negocio,
        "categoria_basileia":
            evento.categoria_basileia
    }])

    return df