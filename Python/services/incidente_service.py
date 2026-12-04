# services/incidente_service.py

from repositories.incidente_repository import (
    carregar_incidentes,
    salvar_incidentes
)

def obter_incidentes():
    return carregar_incidentes()

def persistir_incidentes(df):

    salvar_incidentes(df)