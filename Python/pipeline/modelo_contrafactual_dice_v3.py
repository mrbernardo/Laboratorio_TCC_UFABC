# pipeline/modelo_contrafactual_dice_v3.py
# =====================================================================
# ANÁLISE CONTRAFACTUAL (DiCE)
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Gerar explicações contrafactuais para eventos de risco operacional
# classificados pelo Modelo A (XGBoost).
#
# O DiCE busca responder:
#
# "O que deveria mudar para reduzir o risco previsto pelo modelo?"
#
# Diferentemente do SHAP, que explica o passado, o DiCE sugere
# alterações capazes de produzir previsões alternativas.
#
# Técnica:
# Diverse Counterfactual Explanations (DiCE)
#
# Modelo Base:
# XGBoost (Modelo A)
#
# Variável Alvo:
# incidente_risco
#
# Entregáveis:
# - 05_relatorio_dice.txt
# - 08_dice_exemplo.png
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 3.0
# =====================================================================
import dice_ml

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import random


SEED = 42
random.seed(SEED)
np.random.seed(SEED)

from config.paths import (
    MODELS_DIR,
    REPORTS_DIR,
    FIGURES_DIR
)
from services.incidente_service import (
    obter_incidentes
)

# =====================================================================
# DIRETÓRIOS
# =====================================================================

# =====================================================================
# CARREGAMENTO DO MODELO
# =====================================================================

print("\nCarregando modelo...")

modelo = joblib.load(
    MODELS_DIR / "modelo_risco.joblib"
)

print("Modelo carregado com sucesso.")

# =====================================================================
# CARREGAMENTO DOS DADOS
# =====================================================================
'''
print("\nCarregando base...")

df = pd.read_csv(
    DATA_RAW_DIR / "dados_sinteticos.csv"
)
'''

print(
    "\nCarregando dados do Supabase..."
)

df = obter_incidentes()

print(
    f"Registros encontrados: {len(df)}"
)

print(
    f"Registros encontrados: {len(df)}"
)

# =====================================================================
# MESMO TRATAMENTO UTILIZADO NO XGBOOST
# =====================================================================

colunas_remover = [
    "id_transacao",

    "data_evento",
    "data_registro",

    "created_at",
    "updated_at",

    "descricao_incidente",
    "origem_registro",

    "incidente_risco",

    "score_risco",
    "probabilidade_incidente",

    "valor_perda_bruta",
    "valor_recuperado",
    "impacto_financeiro_liquido",

    "prejuizo_final"
]

X = pd.get_dummies(
    df.drop(columns=colunas_remover),
    drop_first=True
)

# =====================================================================
# DIAGNÓSTICO TEMPORÁRIO
# =====================================================================
print("\nDimensão X:")
print(X.shape)
print("\nColunas:")
print(X.columns.tolist())


# =====================================================================
# GARANTIR TIPOS COMPATÍVEIS COM XGBOOST E DICE
# =====================================================================

for coluna in X.columns:
    if X[coluna].dtype == "bool":
        X[coluna] = X[coluna].astype(int)

X = X.astype(float)
y = df["incidente_risco"]

print(
    f"\nDimensão de X: {X.shape}"
)

# =====================================================================
# CRIAÇÃO DO DATASET DICE
# =====================================================================

dados_dice = X.copy()

dados_dice["incidente_risco"] = y

dados_dice = dados_dice.astype(float)

dados_dice["incidente_risco"] = (
    dados_dice["incidente_risco"]
    .astype(int)
)

dados_dice = dados_dice.copy()

print("\nTipos em dados_dice:")

print(
    dados_dice.dtypes
)

dados = dice_ml.Data(
    dataframe=dados_dice,
    continuous_features=[
        c
        for c in dados_dice.columns
        if c != "incidente_risco"
    ],
    outcome_name="incidente_risco"
)

# =====================================================================
# CRIAÇÃO DO MODELO DICE
# =====================================================================

modelo_dice = dice_ml.Model(
    model=modelo,
    backend="sklearn",
    model_type="classifier"
)

# =====================================================================
# EXPLAINER
# =====================================================================

explicador = dice_ml.Dice(
    dados,
    modelo_dice,
    method="genetic"
)

print(
    "\nExplainer criado com sucesso."
)

# =====================================================================
# SELECIONAR UM CASO DE ALTO RISCO
# =====================================================================
'''
probabilidades = modelo.predict_proba(X)[:, 1]

# =====================================================================
# SELEÇÃO REPRODUTÍVEL DO CASO DE MAIOR RISCO
# =====================================================================

indice = probabilidades.argmax() # ID_CASO_TCC = 2

caso = X.loc[[indice]].copy() # caso = X.loc[[ID_CASO_TCC]].copy()

caso = caso.astype(float) # incluído

probabilidade_caso = probabilidades[indice]

print(
    f"\nIndice selecionado: {indice}"
)

print(
    f"Probabilidade do caso: {probabilidade_caso:.4f}"
)

## Linhas incluídas:
print("\nCaso selecionado:")
print(caso)

print("\nTipos das colunas:")
print(caso.dtypes)

## LInhas removidas:
# indice = X[
#     (probabilidades > 0.80)
# ].index[0]

# caso = X.loc[[indice]]

# caso = X.iloc[[indice]]
# caso = caso.astype(float)

# casos_alto_risco = X[probabilidades > 0.80]

# print(
  #  f"\nCasos de alto risco: "
  #  f"{len(casos_alto_risco)}"
# )

print("\nCaso selecionado:")
print(caso)

probabilidade_caso = probabilidades[indice]

print(
    f"\nProbabilidade prevista: "
    f"{probabilidade_caso:.4f}"
)

print("\nTipos das colunas:")

print(caso.dtypes)
'''
probabilidades = modelo.predict_proba(X)[:, 1]

ranking_risco = (
    pd.Series(probabilidades, index=X.index)
    .sort_values(ascending=False)
)

top_5_indices = ranking_risco.head(5).index

print("\nTOP 5 CASOS DE MAIOR RISCO")

for pos, idx in enumerate(top_5_indices, start=1):

    print(
        f"{pos}º caso | "
        f"Índice: {idx} | "
        f"Probabilidade: {probabilidades[idx]:.4f}"
    )

indice = top_5_indices[4]

caso = X.loc[[indice]].copy()

caso = caso.astype(float)

probabilidade_caso = probabilidades[indice]


# =====================================================================
# GERAÇÃO DOS CONTRAFACTUAIS
# =====================================================================

print(
    "\nGerando explicações contrafactuais..."
)

contrafactuais = explicador.generate_counterfactuals(
    caso,
    total_CFs=5,
    desired_class="opposite",
    features_to_vary="all"
)
'''
    features_to_vary=[
        "controle_coso",
        "falha_controle_interno",
        "valor_transacao"
    ]


    permitted_range={
        "valor_transacao": [
        #100,
        5000, # alteração efetuada para que as recomendações sejam mais aderentes ao mundo real.
        10000
        ]
    }
)
'''


print(
    "\nContrafactuais gerados com sucesso."
)

print(
    contrafactuais.cf_examples_list[0]
    .final_cfs_df
)

classe_prevista = (
    modelo.predict(caso)[0]
)

cf_df = (
    contrafactuais
    .cf_examples_list[0]
    .final_cfs_df
)

prob_cf = modelo.predict_proba(
    cf_df[X.columns]
)[:, 1]

idx_melhor = prob_cf.argmin()

melhor_cf = cf_df.iloc[idx_melhor]

recomendacoes = []

if (
    caso["falha_controle_interno"].iloc[0]
    !=
    melhor_cf["falha_controle_interno"]
):
    recomendacoes.append(
        "Falha de controle interno\nSIM → NÃO"
    )

if (
    caso["controle_coso"].iloc[0]
    !=
    melhor_cf["controle_coso"]
):
    recomendacoes.append(
        "Controle COSO\n0 → 1"
    )

print(
    "\nProbabilidades contrafactuais:"
)
print(prob_cf)

melhor_probabilidade = (
    prob_cf.min()
)

print(
    f"\nMelhor probabilidade encontrada: "
    f"{melhor_probabilidade:.2%}"
)

with open(
    REPORTS_DIR / "05_relatorio_dice.txt",
    "w",
    encoding="utf-8"
) as arq:
    arq.write(
        f"Classe prevista: "
        f"{classe_prevista}\n"
    )

    arq.write(
        f"Probabilidade prevista: "
        f"{probabilidade_caso:.2%}\n\n"
    )

    arq.write(
        "EXPLICAÇÕES CONTRAFACTUAIS\n\n"
    )

    arq.write(
        "CASO ORIGINAL\n\n"
    )

    arq.write(
        f"Probabilidade prevista: "
        f"{probabilidade_caso:.4f}\n\n"
    )

    arq.write(
        caso.to_string()
    )

    arq.write(
        "\n\nCONTRAFACTUAIS\n\n"
    )

    arq.write(
        contrafactuais.cf_examples_list[0]
        .final_cfs_df
        .to_string()
    )

    if (
            caso["falha_controle_interno"].iloc[0] == 1
            and
            contrafactuais.cf_examples_list[0]
                    .final_cfs_df["falha_controle_interno"]
                    .mode()[0] == 0
    ):
        arq.write("\n\n")
        arq.write(
            "A principal alteração identificada "
            "pelos contrafactuais foi a remoção "
            "da falha de controle interno, "
            "resultando na mudança da predição "
            "para a classe sem incidente."
        )
    arq.write(
        "\n\nMELHOR CONTRAFACTUAL\n\n"
    )

    arq.write(
        f"Probabilidade original: "
        f"{probabilidade_caso:.2%}\n"
    )

    arq.write(
        f"Melhor probabilidade encontrada: "
        f"{melhor_probabilidade:.2%}\n"
    )

    arq.write(
        "\nINTERPRETAÇÃO OPERACIONAL\n\n"
    )

    arq.write(
        "Os contrafactuais gerados pelo DiCE "
        "sugeriram alterações em variáveis "
        "históricas do evento, como valor da "
        "transação e frequência temporal.\n\n"
    )

    arq.write(
        "Essas variáveis não foram consideradas "
        "como recomendações operacionais, pois "
        "representam características já consolidadas "
        "da ocorrência analisada.\n\n"
    )

    if (
            caso["falha_controle_interno"].iloc[0]
            == 1
            and
            melhor_cf["falha_controle_interno"]
            == 0
    ):
        arq.write(
            "A principal recomendação operacional "
            "identificada foi a eliminação da "
            "falha de controle interno, medida "
            "associada à redução substancial do "
            "risco previsto pelo modelo.\n"
        )

    arq.write(
        f"\nProbabilidade original: "
        f"{probabilidade_caso:.2%}\n"
    )

    arq.write(
        f"Probabilidade contrafactual: "
        f"{melhor_probabilidade:.2%}\n"
    )

    arq.write(
        "\nRECOMENDAÇÕES OPERACIONAIS\n\n"
    )

    for recomendacao in recomendacoes:
        arq.write(
            f"• {recomendacao}\n"
        )

    print(
        "\nRECOMENDAÇÕES IDENTIFICADAS:"
    )

    for item in recomendacoes:
        print(
            f"- {item}"
        )

# =====================================================================
# GRÁFICO 08
# EXPLICAÇÃO CONTRAFACTUAL FINAL
# =====================================================================

# ---------------------------------------------------------------------
# DADOS DO CASO ORIGINAL
# ---------------------------------------------------------------------

prob_original = probabilidade_caso

classe_original = "SIM"

# ---------------------------------------------------------------------
# MELHOR CONTRAFACTUAL
# (menor probabilidade encontrada)
# ---------------------------------------------------------------------

idx_melhor = prob_cf.argmin()

melhor_cf = cf_df.iloc[idx_melhor]

print("\nMELHOR CONTRAFACTUAL")
print(melhor_cf[
    [
        "controle_coso",
        "falha_controle_interno",
        "alta_frequencia_tempo"
    ]
])

print("\nCASO ORIGINAL")
print(caso[
    [
        "controle_coso",
        "falha_controle_interno",
        "alta_frequencia_tempo"
    ]
])

prob_contrafactual = prob_cf[idx_melhor]

classe_contrafactual = "NÃO"

# ---------------------------------------------------------------------
# RECOMENDAÇÕES OPERACIONAIS
# ---------------------------------------------------------------------

recomendacoes = []

variaveis_operacionais = {
    "falha_controle_interno":
        "Falha de controle interno\nSIM → NÃO",

    "controle_coso":
        "Controle COSO\n0 → 1"
}

print("\nDIAGNÓSTICO DAS ALTERAÇÕES")

for coluna, texto in variaveis_operacionais.items():

    valor_original = caso.iloc[0][coluna]

    valor_contrafactual = melhor_cf[coluna]

    print(
        coluna,
        valor_original,
        valor_contrafactual
    )

    if abs(
        valor_original - valor_contrafactual
    ) > 0.001:

        recomendacoes.append(texto)

# ---------------------------------------------------------------------
# INTERVENÇÃO OPERACIONAL
# ---------------------------------------------------------------------

if recomendacoes:

    alteracoes_texto = "\n\n".join(
        recomendacoes
    )

else:

    alteracoes_texto = (
        "Nenhuma intervenção\n"
        "operacional identificada"
    )

# ---------------------------------------------------------------------
# FIGURA
# ---------------------------------------------------------------------

fig, ax = plt.subplots(
    figsize=(16, 7)
)

ax.axis("off")

# ---------------------------------------------------------------------
# BLOCO ORIGINAL
# ---------------------------------------------------------------------

ax.text(
    0.20,
    0.75,
    "CENÁRIO ATUAL",
    ha="center",
    fontsize=18,
    fontweight="bold",
    bbox=dict(
        facecolor="#FDE2E2",
        edgecolor="#D62728",
        boxstyle="round,pad=0.6"
    )
)

ax.text(
    0.20,
    0.45,
    (
        f"Incidente: {classe_original}\n\n"
        f"Probabilidade: {prob_original:.2%}"
    ),
    ha="center",
    fontsize=14
)

# ---------------------------------------------------------------------
# TEXTO CENTRAL
# ---------------------------------------------------------------------

reducao_pp = (
    prob_original - prob_contrafactual
) * 100

# título

ax.text(
    0.50,
    0.72,
    "Intervenção operacional\nsugerida pelo DiCE",
    ha="center",
    fontsize=14,
    fontweight="bold"
)

# intervenção operacional

ax.text(
    0.50,
    0.58,
    alteracoes_texto,
    ha="center",
    fontsize=12,
    fontweight="bold",
    color="darkblue",
    bbox=dict(
        facecolor="#F5F8FF",
        edgecolor="#4169E1",
        boxstyle="round,pad=0.5"
    )
)

# seta

ax.annotate(
    "",
    xy=(0.65, 0.44),
    xytext=(0.35, 0.44),
    arrowprops=dict(
        arrowstyle="->",
        lw=4,
        color="black"
    )
)

# redução

ax.text(
    0.50,
    0.28,
    (
        f"Redução:\n"
        f"{prob_original:.2%} → "
        f"{prob_contrafactual:.2%}\n\n"
        f"Δ = {reducao_pp:.2f} p.p."
    ),
    ha="center",
    fontsize=12
)

# ---------------------------------------------------------------------
# BLOCO CONTRAFACTUAL
# ---------------------------------------------------------------------

ax.text(
    0.80,
    0.75,
    "CENÁRIO APÓS INTERVENÇÃO",
    ha="center",
    fontsize=18,
    fontweight="bold",
    bbox=dict(
        facecolor="#E6F5E6",
        edgecolor="#2CA02C",
        boxstyle="round,pad=0.6"
    )
)

ax.text(
    0.80,
    0.45,
    (
        f"Incidente: {classe_contrafactual}\n\n"
        f"Probabilidade: {prob_contrafactual:.2%}"
    ),
    ha="center",
    fontsize=14
)

# ---------------------------------------------------------------------
# TÍTULO
# ---------------------------------------------------------------------

plt.title(
    "Explicação Contrafactual Gerada pelo DiCE",
    fontsize=20,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "08_dice_explicacao_contrafactual.png",
    dpi=600,
    bbox_inches="tight"
)

plt.savefig(
    FIGURES_DIR / "08_dice_explicacao_contrafactual.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print(
    "\nFigura contrafactual final salva com sucesso."
)

# =====================================================================
# TESTE DE INTEGRAÇÃO
# =====================================================================

print(
    "\nIntegração XGBoost + DiCE concluída."
)