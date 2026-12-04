# api/model_loader.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional
#
# MÓDULO:
# Carregamento dos Modelos
#
# OBJETIVO:
# Centralizar a carga dos modelos treinados para
# consumo pelos endpoints FastAPI.
#
# MODELOS:
# - modelo_risco.joblib
# - modelo_perdas.joblib
#
# RESPONSABILIDADES:
# - Carregar modelos persistidos
# - Disponibilizar instâncias únicas
# - Evitar recarga a cada requisição
#
# DIRETÓRIO:
# models/
#
# TECNOLOGIAS:
# - Joblib
# - XGBoost
#
# VERSÃO:
# 3.0
# ============================================================

import joblib

from config.paths import MODELS_DIR

modelo_risco = joblib.load(
    MODELS_DIR / "modelo_risco.joblib"
)

modelo_perdas = joblib.load(
    MODELS_DIR / "modelo_perdas.joblib"
)