# pipeline/preparar_dados_v2.py

# =====================================================================
# PREPARAÇÃO DOS DADOS V2
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Realizar a validação, transformação e preparação da base sintética
# gerada pelo laboratório.
#
# Esta etapa corresponde à camada de Engenharia de Dados da arquitetura
# analítica proposta.
#
# Principais atividades:
#
# • Validação estrutural da base;
# • Verificação de valores nulos;
# • Engenharia de atributos;
# • Codificação de variáveis categóricas;
# • Preparação para Machine Learning.
#
# Entregáveis:
# - Dataset preparado para XGBoost
# - Dataset compatível com SHAP
# - Dataset compatível com DoWhy
# - Dataset compatível com EconML
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================
import pandas as pd


#def carregar_dados(caminho_csv):
def carregar_dados():
    """
    Carrega os incidentes operacionais
    armazenados no Supabase.
    """
    print("Carregando dados...")
    '''
    df = pd.read_csv(
        caminho_csv
    )
    return df
    '''
    from services.incidente_service import (
        obter_incidentes
    )

    dados = obter_incidentes()

    print(
        f"\n{len(dados)} registros carregados do Supabase."
    )

    return dados


def validar_dados(df):
    print("\nResumo dos Dados:")
    print(df.info())
    print("\nValores Nulos:")
    print(df.isnull().sum())
    return df

def engenharia_de_recursos(df):
    print(
        "\nExecutando Engenharia de Recursos..."
    )
    colunas_categoricas = [
        "linha_negocio",
        "categoria_basileia"
    ]
    colunas_descartar = [
        "id_transacao",

        "data_evento",
        "data_registro",
        "created_at",
        "updated_at",

        "descricao_incidente",
        "origem_registro"
    ]

    df_modelo = pd.get_dummies(
        df,
        columns=colunas_categoricas,
        drop_first=True
    )
    df_modelo = df_modelo.drop(
        columns=colunas_descartar
    )

    return df_modelo

if __name__ == "__main__":
    '''
    df = carregar_dados(
        DATA_RAW_DIR / "dados_sinteticos.csv"
    )
    '''
    df = carregar_dados()

    df = validar_dados(df)

    df_modelo = engenharia_de_recursos(df)

    print(
        "\nDimensão final:"
    )

    print(df_modelo.shape)