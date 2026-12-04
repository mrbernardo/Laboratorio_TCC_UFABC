# api/main.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável,
# Inferência Causal e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Inteligência Artificial
#
# MÓDULO:
# API REST (FastAPI)
#
# OBJETIVO:
# Expor os modelos analíticos do laboratório através
# de endpoints REST para consumo por aplicações,
# dashboards Power BI, Swagger e futuras integrações.
#
# FUNCIONALIDADES:
# - Health Check
# - Predição de Incidentes (Modelo A)
# - Estimativa de Perdas (Modelo B)
# - Avaliação Integrada de Risco
#
# FLUXO:
#
# Cliente
#    ↓
# FastAPI
#    ↓
# Modelo A (XGBoost Classifier)
#    ↓
# Modelo B (XGBoost Regressor)
#    ↓
# Supabase (Histórico)
#    ↓
# Resposta JSON
#
# ENTRADAS:
# - valor_transacao
# - alta_frequencia_tempo
# - controle_coso
# - falha_controle_interno
# - peso_categoria
# - linha_negocio
# - categoria_basileia
#
# SAÍDAS:
# - probabilidade_incidente
# - classificação
# - prejuizo_estimado
#
# TECNOLOGIAS:
# - FastAPI
# - Pandas
# - XGBoost
# - SQLAlchemy
# - Supabase PostgreSQL
#
# VERSÃO:
# 3.0 (Migração Supabase)
#
# AUTOR:
# Bernardo
#
# DATA:
# Setembro/2026
# ============================================================

# ============================================================
# EVOLUÇÃO ARQUITETURAL - AUDITORIA CENTRALIZADA
#
# A partir da versão 3.1 todas as inferências executadas
# pelos endpoints REST passam a ser registradas
# automaticamente na tabela simulacoes_api.
#
# Esta abordagem garante:
#
# - Auditoria completa das chamadas
# - Monitoramento operacional
# - Governança dos modelos analíticos
# - Rastreabilidade das inferências
# - Integração nativa com Power BI
#
# ENDPOINTS AUDITADOS:
#
# - POST /prever-incidente
# - POST /estimar-perda
# - POST /avaliar-risco
#
# Todas as chamadas passam pela função:
#
# registrar_auditoria()
#
# localizada em:
#
# api/auditoria.py
# ============================================================

from fastapi import FastAPI
from api.auditoria import (
    registrar_auditoria
)
from datetime import datetime, UTC
app = FastAPI(
    title="Laboratório de Risco Operacional",
    version="3.0"
)
@app.get("/")
def healthcheck():
    return {
        "status": "online",
        "projeto":
            "TCC Risco Operacional"
    }

import pandas as pd

from api.schemas import EventoRisco
from api.model_loader import (
    modelo_risco,
    modelo_perdas
)

from api.utils import (
    montar_dataframe_evento
)

from services.simulacao_service import (
    registrar_simulacao
)

@app.post("/prever-incidente")
def prever_incidente(evento: EventoRisco):
    df = montar_dataframe_evento(evento)

    df = pd.get_dummies(
        df,
        drop_first=True
    )

    # ajuste temporário
    # garantimos mesmas colunas do treinamento
    colunas_modelo = modelo_risco.feature_names_in_

    df = df.reindex(
        columns=colunas_modelo,
        fill_value=0
    )

    probabilidade = float(
        modelo_risco.predict_proba(df)[0][1]
    )

    classe = int(
        modelo_risco.predict(df)[0]
    )

    registrar_auditoria(
        endpoint="/prever-incidente",
        entrada_json=evento.model_dump(),
        probabilidade_incidente=probabilidade,
        classificacao=bool(classe)
    )

    return {
        "probabilidade_incidente":
            round(probabilidade, 4),
        "classificacao":
            classe
    }


@app.post("/estimar-perda")
def estimar_perda(evento: EventoRisco):
    df = montar_dataframe_evento(evento)

    df = pd.get_dummies(
        df,
        drop_first=True
    )

    colunas_modelo = (
        modelo_perdas.feature_names_in_
    )

    df = df.reindex(
        columns=colunas_modelo,
        fill_value=0
    )

    valor_previsto = float(
        modelo_perdas.predict(df)[0]
    )

    ajustado = False

    if valor_previsto < 0:
        valor_previsto = 0

        ajustado = True

    registrar_auditoria(
        endpoint="/estimar-perda",
        entrada_json=evento.model_dump(),
        prejuizo_estimado=valor_previsto
    )

    return {
        "prejuizo_estimado":
            round(valor_previsto, 2),
        "ajustado":
            ajustado
    }

@app.post("/avaliar-risco")

def avaliar_risco(evento: EventoRisco):
    df = montar_dataframe_evento(evento)

    df = pd.get_dummies(
        df,
        drop_first=True
    )

    # -------------------------------
    # Modelo A
    # -------------------------------

    df_risco = df.reindex(
        columns=modelo_risco.feature_names_in_,
        fill_value=0
    )

    probabilidade = float(
        modelo_risco.predict_proba(df_risco)[0][1]
    )

    classificacao = int(
        modelo_risco.predict(df_risco)[0]
    )

    # -------------------------------
    # Modelo B
    # -------------------------------

    df_perda = df.reindex(
        columns=modelo_perdas.feature_names_in_,
        fill_value=0
    )

    #valor_previsto = float(
     #   modelo_perdas.predict(df_perda)[0]
    #)
    # ajustado = False
    if classificacao == 0:
        valor_previsto = 0
        ajustado = False

    else:
        valor_previsto = float(
            modelo_perdas.predict(df_perda)[0]
        )

        ajustado = False

        if valor_previsto < 0:
            valor_previsto = 0
            ajustado = True

    print(
        f"Prejuízo previsto bruto: {valor_previsto:.2f}"
    )

    if valor_previsto < 0:
        valor_previsto = 0
        ajustado = True

    registrar_auditoria(
        endpoint="/avaliar-risco",
        entrada_json=evento.model_dump(),
        probabilidade_incidente=probabilidade,
        classificacao=bool(classificacao),
        prejuizo_estimado=valor_previsto
    )



    # -------------------------------
    # Resposta Consolidada
    # -------------------------------

    return {
        "probabilidade_incidente":
            round(probabilidade, 4),
        "classificacao":
            classificacao,
        "prejuizo_estimado":
            round(valor_previsto, 2),
        "ajustado":
            ajustado
    }