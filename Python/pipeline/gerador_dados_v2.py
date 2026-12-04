# pipeline/gerador_dados_v2.py

# =====================================================================
# GERADOR DE DADOS V2
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Gerar uma base sintética de eventos de risco operacional baseada em
# princípios de governança corporativa, categorias de risco de Basileia
# e controles internos inspirados no Framework COSO.
#
# O modelo utiliza um Ground Truth probabilístico para simular:
#
# • ocorrência de incidentes;
# • perdas operacionais;
# • recuperação financeira;
# • prejuízo final.
#
# A base produzida será utilizada pelas etapas de:
#
# • Machine Learning (XGBoost);
# • IA Explicável (SHAP);
# • Inferência Causal (DoWhy);
# • Efeitos Heterogêneos (EconML);
# • Análise Contrafactual (DiCE);
# • APIs e Dashboards.
#
# Saídas:
# - dados_sinteticos.csv
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================

import os
import uuid
from datetime import timezone

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from faker import Faker
from sqlalchemy import create_engine

from config.paths import DATA_RAW_DIR

# =====================================================================
# CONFIGURAÇÕES INICIAIS
# =====================================================================
np.random.seed(42)
fake = Faker("pt_BR")
QTD_REGISTROS = 5000

# =====================================================================
# CONEXÃO SUPABASE
# =====================================================================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

# =====================================================================
# CATEGORIAS DE RISCO DE BASILEIA
# =====================================================================
categorias_basileia = [
    "Fraude Interna",
    "Fraude Externa",
    "Práticas Trabalhistas e Segurança",
    "Clientes, Produtos e Práticas de Negócio",
    "Danos a Ativos Físicos",
    "Falhas em Sistemas e Interrupção de Negócios",
    "Execução, Entrega e Gestão de Processos"
]

linhas_negocio = [
    "Cartões",
    "Comercial",
    "Corporate",
    "Gestão de Ativos",
    "Tesouraria",
    "Varejo"
]

# =====================================================================
# ETAPA 1
# GERAÇÃO DA TABELA BASE
# =====================================================================
dados = pd.DataFrame()

# =====================================================================
# IDENTIFICADOR ÚNICO GLOBAL (UUID)
#
# Aproxima o laboratório de arquiteturas corporativas modernas.
# =====================================================================
dados["id_transacao"] = [
    str(uuid.uuid4())
    for _ in range(QTD_REGISTROS)
]

dados["data_evento"] = pd.to_datetime(
    [
        fake.date_time_between(
            start_date="-3y",
            end_date="now",
            tzinfo=timezone.utc
        )
        for _ in range(QTD_REGISTROS)
    ]
)

dados["data_evento"] = pd.to_datetime(
    dados["data_evento"],
    utc=True
)

dados["linha_negocio"] = np.random.choice(
    linhas_negocio,
    size=QTD_REGISTROS
)

dados["categoria_basileia"] = np.random.choice(
    categorias_basileia,
    size=QTD_REGISTROS
)

# =====================================================================
# ETAPA 2
# CAUDA LONGA DE BASILEIA
#
# Distribuição Log-normal
#
# Simula muitas perdas pequenas e poucas perdas muito grandes.
# =====================================================================
dados["valor_transacao"] = np.clip(
    np.random.lognormal(
        mean=7.5,
        sigma=1.2,
        size=QTD_REGISTROS
    ),
    10,
    50000
).round(2)

# =====================================================================
# ETAPA 3
# PRESSÃO OPERACIONAL
# =====================================================================
dados["alta_frequencia_tempo"] = np.random.choice(
    [0, 1],
    size=QTD_REGISTROS,
    p=[0.85, 0.15]
)

# =====================================================================
# ETAPA 4
# CONTROLE COSO
#
# Não é completamente aleatório.
# Áreas mais sensíveis possuem maior chance de terem controles ativos.
# =====================================================================
dados["controle_coso"] = np.where(
    dados["linha_negocio"].isin(
        ["Tesouraria", "Corporate"]
    ),
    np.random.binomial(1, 0.75, QTD_REGISTROS),
    np.random.binomial(1, 0.55, QTD_REGISTROS)
)

# =====================================================================
# ETAPA 5
# FALHA DE CONTROLE INTERNO
#
# COSO reduz a probabilidade de falhas.
# =====================================================================
dados["falha_controle_interno"] = np.where(
    dados["controle_coso"] == 1,
    np.random.binomial(1, 0.10, QTD_REGISTROS),
    np.random.binomial(1, 0.45, QTD_REGISTROS)
)

# =====================================================================
# ETAPA 6
# SCORE DE RISCO
#
# Ground Truth
#
# Aqui está contida a lógica do laboratório.
# =====================================================================
peso_categoria = {
    "Fraude Interna": 2.0,
    "Fraude Externa": 2.2,
    "Falhas em Sistemas e Interrupção de Negócios": 1.8,
    "Execução, Entrega e Gestão de Processos": 1.4,
    "Clientes, Produtos e Práticas de Negócio": 1.2,
    "Danos a Ativos Físicos": 1.0,
    "Práticas Trabalhistas e Segurança": 0.8
}

dados["peso_categoria"] = (
    dados["categoria_basileia"]
    .map(peso_categoria)
)

dados["score_risco"] = (
    dados["peso_categoria"]
    +
    np.log1p(dados["valor_transacao"]) / 3
    +
    dados["alta_frequencia_tempo"] * 1.5
    +
    dados["falha_controle_interno"] * 2.0
    -
    dados["controle_coso"] * 0.5
)

# =====================================================================
# ETAPA 7
# PROBABILIDADE DE INCIDENTE
# =====================================================================

dados["probabilidade_incidente"] = (
    1 /
    (
        1 + np.exp(-(dados["score_risco"] - 6))
    )
)

# =====================================================================
# ETAPA 8
# INCIDENTE DE RISCO
# =====================================================================

dados["incidente_risco"] = np.random.binomial(
    1,
    dados["probabilidade_incidente"]
)

print(
    dados[
        [
            "score_risco",
            "probabilidade_incidente",
            "incidente_risco"
        ]
    ].head()
)

print("\nDistribuição dos Incidentes:")

print(
    dados["incidente_risco"].value_counts(normalize=True)
)

print("\nResumo do Score:")

print(
    dados[
        [
            "score_risco",
            "probabilidade_incidente"
        ]
    ].describe()
)

# =====================================================================
# ETAPA 9
# SEVERIDADE FINANCEIRA
#
# Nem todo incidente gera a mesma perda.
#
# Utiliza-se um multiplicador para representar o tamanho do dano
# provocado pelo evento.
# =====================================================================
multiplicador_perda = np.random.uniform(
    0.20,
    2.50,
    QTD_REGISTROS
)

dados["valor_perda_bruta"] = (
    dados["incidente_risco"]
    *
    dados["valor_transacao"]
    *
    multiplicador_perda
).round(2)

# =====================================================================
# ETAPA 10
# RECUPERAÇÃO FINANCEIRA
#
# Parte da perda pode ser recuperada por seguros, garantias, estornos
# ou acordos.
# =====================================================================
taxa_recuperacao = np.where(
    dados["controle_coso"] == 1,
    np.random.uniform(0.20, 0.80, QTD_REGISTROS),
    np.random.uniform(0.05, 0.40, QTD_REGISTROS)
)

dados["valor_recuperado"] = (
    dados["valor_perda_bruta"]
    *
    taxa_recuperacao
).round(2)

# =====================================================================
# ETAPA 11
# IMPACTO FINANCEIRO LÍQUIDO
# =====================================================================
dados["impacto_financeiro_liquido"] = (
    dados["valor_perda_bruta"]
    -
    dados["valor_recuperado"]
).clip(lower=0).round(2)

# =====================================================================
# ETAPA 12
# PREJUÍZO FINAL
#
# Organizações mais maduras podem mitigar parte do impacto residual.
# =====================================================================
mitigacao_adicional = np.where(
    dados["controle_coso"] == 1,
    np.random.uniform(0.05, 0.20, QTD_REGISTROS),
    np.random.uniform(0.00, 0.05, QTD_REGISTROS)
)

dados["prejuizo_final"] = (
    dados["impacto_financeiro_liquido"]
    *
    (1 - mitigacao_adicional)
).round(2)

# =====================================================================
# ETAPA 13
# ESTATÍSTICAS DE VALIDAÇÃO
# =====================================================================
print("\nResumo Financeiro:")

print(
    dados[
        [
            "valor_perda_bruta",
            "valor_recuperado",
            "impacto_financeiro_liquido",
            "prejuizo_final"
        ]
    ]
    .describe()
)

print("\nValor total de perdas:")

print(
    f"R$ {dados['prejuizo_final'].sum():,.2f}"
)

print(
    dados.groupby("controle_coso")[
        "prejuizo_final"
    ]
    .mean()
)

print("\nTipos das Colunas:")

print(
    dados[
        [
            "id_transacao",
            "data_evento"
        ]
    ]
    .head()
)

# =====================================================================
# GRAVAÇÃO DOS DADOS EM ARQUIVO E NO SUPABASE
# =====================================================================
dados.to_csv(
    DATA_RAW_DIR / "dados_sinteticos.csv",
    index=False
)

print(
    "\nArquivo de dados em formato csv salvo com sucesso na pasta do projeto."
)

from services.incidente_service import (
    persistir_incidentes
)
persistir_incidentes(dados)