# pipeline/analise_shap.v2.py

# ==========================================================
# EXPLICABILIDADE DO MODELO (SHAP)
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Interpretar o comportamento do Modelo A
# (XGBoost) por meio da técnica SHAP
# (SHapley Additive Explanations).
#
# O SHAP permite identificar:
#
# • quais variáveis mais influenciam as previsões;
# • a magnitude de cada influência;
# • o sentido da contribuição (aumento ou redução
#   do risco previsto).
#
# Finalidade:
# Garantir transparência, interpretabilidade e
# aderência entre o Ground Truth do laboratório e
# as decisões tomadas pelo modelo preditivo.
#
# Entregáveis:
# - 02_shap_summary.png
# - 03_shap_bar.png
# - 02_relatorio_shap.txt
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# ==========================================================

# ==========================================================
# ANÁLISE DE EXPLICABILIDADE (SHAP)
# ==========================================================

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from config.paths import (
    MODELS_DIR,
    FIGURES_DIR,
    REPORTS_DIR
)
from services.incidente_service import (
    obter_incidentes
)

print(
    "\nCarregando modelo..."
)

modelo = joblib.load(
    MODELS_DIR / "modelo_risco.joblib"
)
'''
df = pd.read_csv(
    DATA_RAW_DIR / "dados_sinteticos.csv"
)
'''

print(
    "\nCarregando dados do Supabase..."
)

df = obter_incidentes()

print(
    f"{len(df)} registros carregados."
)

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

# ==========================================================
# Preparando X
# ==========================================================
X = pd.get_dummies(
    df.drop(
        columns=colunas_remover
    ),
    drop_first=True
)

# Inserção temporária de diagnóstico
print("\nDimensão X:")
print(X.shape)
print("\nColunas:")
print(X.columns.tolist())

nomes_curtos = {
    "falha_controle_interno":
        "Falha Controle",
    "valor_transacao":
        "Valor Transação",
    "peso_categoria":
        "Peso Categoria",
    "alta_frequencia_tempo":
        "Alta Frequência",
    "controle_coso":
        "Controle COSO",
    "linha_negocio_Gestão de Ativos":
        "Gestão Ativos",
    "linha_negocio_Varejo":
        "Varejo",
    "linha_negocio_Comercial":
        "Comercial",
    "linha_negocio_Tesouraria":
        "Tesouraria",
    "linha_negocio_Corporate":
        "Corporate",
    "categoria_basileia_Fraude Interna":
        "Fraude Interna",
    "categoria_basileia_Fraude Externa":
        "Fraude Externa",
    "categoria_basileia_Falhas em Sistemas e Interrupção de Negócios":
        "Falhas Sistema",
    "categoria_basileia_Execução, Entrega e Gestão de Processos":
        "Execução Processos",
    "categoria_basileia_Danos a Ativos Físicos":
        "Danos Físicos",
    "categoria_basileia_Práticas Trabalhistas e Segurança":
        "Práticas Trabalhistas"
}

# ==========================================================
# Criando Explainer
# ==========================================================
print(
    "\nCalculando valores SHAP..."
)

explainer = shap.TreeExplainer(
    modelo
)

shap_values = explainer.shap_values(X)

X_shap = X.copy()

X_shap.columns = [
    nomes_curtos.get(
        c,
        c
    )
    for c in X.columns
]


# ==========================================================
# Figura 1 – Summary Plot
#
# Provavelmente essa figura será a mais importante do TCC.
# ==========================================================
'''plt.figure()

shap.summary_plot(
    shap_values,
    X,
    show=False
)

plt.savefig(
    "figuras_tcc/02_shap_summary.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()
'''
plt.close("all")

shap.summary_plot(
    shap_values,
    #X,
    X_shap,
    show=False,
    max_display=8
)

fig = plt.gcf()

# Último eixo = colorbar do SHAP
cbar = fig.axes[-1]

cbar.set_ylabel(
    "Valor da Variável",
    fontsize=12
)

cbar.set_yticks([0, 1])

cbar.set_yticklabels([
    "Baixo",
    "Alto"
])

plt.title(
    "Ranking de Importância das Variáveis (SHAP)",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "Impacto Médio na Previsão",
    fontsize=12
)

plt.gcf().set_size_inches(9, 5)
plt.xticks(fontsize=11)
plt.yticks(fontsize=11)

plt.savefig(
    FIGURES_DIR / "02_shap_summary.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()

# ==========================================================
# Figura 2 – Bar Plot
#
# Excelente para diretoria e para a banca.
# ==========================================================
'''plt.figure()

shap.summary_plot(
    shap_values,
    X,
    plot_type="bar",
    show=False
)

plt.savefig(
    "figuras_tcc/03_shap_bar.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()
'''
plt.close("all")

shap.summary_plot(
    shap_values,
    #X,
    X_shap,
    plot_type="bar",
    show=False,
    max_display=8
)

fig = plt.gcf()

for ax in fig.axes:

    if ax.get_ylabel() == "Feature value":

        ax.set_ylabel(
            "Valor da Variável",
            fontsize=12
        )

        ax.set_yticklabels(
            [
                "Baixo",
                "Alto"
            ]
        )

plt.gcf().set_size_inches(10, 6)
plt.xticks(fontsize=11)
plt.yticks(fontsize=11)

plt.xlabel(
    "Valor SHAP (impacto na previsão)",
    fontsize=12
)

plt.savefig(
    FIGURES_DIR / "03_shap_bar.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()
# ==========================================================
# Relatório textual
#
# Extração do ranking das variáveis.
# ==========================================================
importancias = pd.DataFrame({

    "variavel": X.columns,

    "importancia": np.abs(
        shap_values
    ).mean(axis=0)

})

importancias = (
    importancias
    .sort_values(
        by="importancia",
        ascending=False
    )
)

importancias["percentual"] = (
    importancias["importancia"]
    /
    importancias["importancia"].sum()
) * 100

importancias["percentual"] = (
    importancias["percentual"]
    .map(lambda x: f"{x:.2f}%")
)

importancias_relatorio = importancias.copy()

importancias_relatorio["variavel"] = (
    importancias_relatorio["variavel"]
    .replace(nomes_curtos)
)

with open(
    REPORTS_DIR / "02_relatorio_shap.txt",
    "w",
    encoding="utf-8"
) as arq:

    arq.write(
        "RANKING DE IMPORTÂNCIA SHAP\n\n"
    )

    arq.write(
        importancias_relatorio
        .head(20)
        .to_string(index=False)
    )