# api/schema.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional
#
# MÓDULO:
# Schemas Pydantic
#
# OBJETIVO:
# Definir os contratos de entrada e saída da API.
#
# RESPONSABILIDADES:
# - Validação de payloads
# - Conversão de tipos
# - Documentação automática Swagger
#
# CLASSE PRINCIPAL:
# EventoRisco
#
# UTILIZADO POR:
# - /prever-incidente
# - /estimar-perda
# - /avaliar-risco
#
# TECNOLOGIAS:
# - Pydantic
# - FastAPI
#
# VERSÃO:
# 3.0
# ============================================================

from pydantic import BaseModel

class EventoRisco(BaseModel):
    valor_transacao: float
    alta_frequencia_tempo: bool
    controle_coso: bool
    falha_controle_interno: bool
    peso_categoria: float
    linha_negocio: str
    categoria_basileia: str