# repositories/incidente_repository.py

import pandas as pd

from config.database import engine


def carregar_incidentes():

    query = """
    SELECT *
    FROM laboratorio_tcc.incidentes_operacionais
    """

    return pd.read_sql(
        query,
        engine
    )

def contar_incidentes():

    query = """
    SELECT COUNT(*)
    FROM laboratorio_tcc.incidentes_operacionais
    """

    return pd.read_sql(
        query,
        engine
    )

def inserir_dataframe(df):

    df.to_sql(
        "incidentes_operacionais",
        con=engine,
        schema="laboratorio_tcc",
        if_exists="append",
        index=False
    )

    print(
        f"{len(df)} registros inseridos."
    )

def preparar_dataframe_supabase(df):

    df_supabase = df.copy()

    # ==========================================
    # Conversões para BOOLEAN
    # ==========================================

    df_supabase["alta_frequencia_tempo"] = (
        df_supabase["alta_frequencia_tempo"]
        .astype(bool)
    )

    df_supabase["controle_coso"] = (
        df_supabase["controle_coso"]
        .astype(bool)
    )

    df_supabase["falha_controle_interno"] = (
        df_supabase["falha_controle_interno"]
        .astype(bool)
    )

    df_supabase["incidente_risco"] = (
        df_supabase["incidente_risco"]
        .astype(bool)
    )

    # ==========================================
    # Colunas adicionais do Supabase
    # ==========================================

    df_supabase["descricao_incidente"] = (
        "Registro sintético do laboratório"
    )

    df_supabase["origem_registro"] = (
        "LABORATORIO"
    )

    # ==========================================
    # Coluna gerada pelo PostgreSQL
    # NÃO deve ser enviada
    # ==========================================

    if "impacto_financeiro_liquido" in df_supabase.columns:

        df_supabase.drop(
            columns=["impacto_financeiro_liquido"],
            inplace=True
        )

    # ==========================================
    # Colunas permitidas na tabela
    # ==========================================

    colunas_tabela = [

        "id_transacao",
        "data_evento",
        "linha_negocio",
        "categoria_basileia",

        "valor_transacao",
        "alta_frequencia_tempo",

        "controle_coso",
        "falha_controle_interno",

        "peso_categoria",
        "score_risco",

        "probabilidade_incidente",
        "incidente_risco",

        "valor_perda_bruta",
        "valor_recuperado",
        "prejuizo_final",

        "descricao_incidente",
        "origem_registro"
    ]

    df_supabase = df_supabase[colunas_tabela]

    return df_supabase

def salvar_incidentes(df):

    df_supabase = preparar_dataframe_supabase(df)

    df_supabase.to_sql(
        name="incidentes_operacionais",
        con=engine,
        schema="laboratorio_tcc",
        if_exists="append",
        index=False
    )

    print(
        f"{len(df_supabase)} registros inseridos no Supabase."
    )