# repositories/simulacao_repository.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional
#
# MÓDULO:
# Simulação Repository
#
# OBJETIVO:
# Persistir no Supabase o histórico completo das
# inferências executadas pela API REST.
#
# TABELA:
# laboratorio_tcc.simulacoes_api
#
# CAMPOS AUDITADOS:
# - endpoint
# - entrada_json
# - probabilidade_incidente
# - classificacao
# - prejuizo_estimado
# - data_execucao
#
# RESPONSABILIDADES:
# - Inserir registros de inferência
# - Persistir chamadas dos endpoints REST
# - Consultar histórico de execuções
# - Fornecer auditoria operacional
# - Apoiar governança dos modelos analíticos
# - Disponibilizar dados para Power BI
#
# FINALIDADE ACADÊMICA:
# Garantir rastreabilidade completa das inferências
# produzidas pelos modelos analíticos do laboratório,
# permitindo auditoria, monitoramento operacional,
# governança de IA e construção de dashboards em
# Power BI.
#
# TECNOLOGIAS:
# - SQLAlchemy
# - PostgreSQL
# - Supabase
#
# VERSÃO:
# 2.0
# ============================================================

# ============================================================
# Simulação Repository
# ============================================================
import json

from config.database import engine

def preparar_dataframe_simulacao(df):
    df_supabase = df.copy()
    if "entrada_json" in df_supabase.columns:
        df_supabase["entrada_json"] = (
            df_supabase["entrada_json"]
            .apply(json.dumps)
        )
    return df_supabase


def salvar_simulacao(df):
    df_supabase = (
        preparar_dataframe_simulacao(df)
    )
    df_supabase.to_sql(
        name="simulacoes_api",
        con=engine,
        schema="laboratorio_tcc",
        if_exists="append",
        index=False
    )

    print(
        f"{len(df_supabase)} simulação(ões) registrada(s)."
    )