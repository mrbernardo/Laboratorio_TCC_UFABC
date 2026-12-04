# pipeline/modelo_causal_econml_v2.py

# =====================================================================
# MODELO CAUSAL ECONML V2
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Estimar efeitos causais heterogêneos do Framework COSO sobre o
# prejuízo operacional utilizando a biblioteca EconML.
#
# Diferentemente do DoWhy, que estima o Efeito Médio do Tratamento
# (Average Treatment Effect - ATE), este módulo busca identificar para
# quais perfis operacionais o tratamento apresenta maior ou menor
# efetividade.
#
# Técnica:
# CausalForestDML (Double Machine Learning)
#
# Tratamento (T):
# controle_coso
#
# Variável de Resultado (Y):
# prejuizo_final
#
# Variáveis de Contexto (X):
# - valor_transacao
# - alta_frequencia_tempo
# - linha_negocio
# - categoria_basileia
#
# Principais Entregáveis:
# - CATE (Conditional Average Treatment Effect)
# - Distribuição dos efeitos causais individuais
# - Identificação dos perfis mais beneficiados
# - Relatório para o Capítulo 4
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================

# =====================================================================
# CONTEXTO METODOLÓGICO
#
# DoWhy respondeu à pergunta:
#
# "O COSO funciona?"
#
# EconML responderá:
#
# "Para quais perfis o COSO funciona melhor?"
#
# Dessa forma, a análise evolui do efeito causal médio (ATE) para os
# efeitos causais condicionais (CATE), permitindo identificar
# heterogeneidade entre linhas de negócio, categorias de risco e
# características operacionais.
# =====================================================================

import matplotlib.pyplot as plt
import pandas as pd
from econml.dml import CausalForestDML
from sklearn.ensemble import RandomForestRegressor

from config.paths import (
    FIGURES_DIR,
    REPORTS_DIR
)
from services.incidente_service import (
    obter_incidentes
)

# =====================================================================
# LEITURA DOS DADOS
# =====================================================================
'''
df = pd.read_csv(
    DATA_RAW_DIR / "dados_sinteticos.csv"
)
'''
print(
    "\nCarregando dados do Supabase..."
)

df = obter_incidentes()

colunas_descartar = [
    "id_transacao",

    "data_evento",
    "data_registro",

    "created_at",
    "updated_at",

    "descricao_incidente",
    "origem_registro"
]

df = df.drop(
    columns=[
        c for c in colunas_descartar
        if c in df.columns
    ]
)

print(
    f"{len(df)} registros carregados."
)

# =====================================================================
# REMOÇÃO DA VARIÁVEL PESO_CATEGORIA
# Decisão tomada após execução do modelo DoWhy, visto ser uma variável
# não utilizada.
# =====================================================================
df = df.drop(
    columns=["peso_categoria"]
)

# =====================================================================
# DIAGNÓSTICO TEMPORÁRIO
# =====================================================================
print("\nColunas disponíveis:")
print(df.columns.tolist())

print("\nTipos:")
print(
    df[
        [
            "controle_coso",
            "alta_frequencia_tempo",
            "incidente_risco"
        ]
    ].dtypes
)

# =====================================================================
# CONVERSÃO DE TIPOS PARA DADOS NUMÉRICOS
# O EconML costuma aproveitar melhor esse tipo de dado
# =====================================================================

df["controle_coso"] = (
    df["controle_coso"]
    .astype(int)
)

df["alta_frequencia_tempo"] = (
    df["alta_frequencia_tempo"]
    .astype(int)
)

df["incidente_risco"] = (
    df["incidente_risco"]
    .astype(int)
)

df["falha_controle_interno"] = (
    df["falha_controle_interno"]
    .astype(int)
)

# =====================================================================
# Tratamento e Saída
# =====================================================================
T = df["controle_coso"]
Y = df["prejuizo_final"]

# =====================================================================
# Features
# =====================================================================
X = pd.get_dummies(
    df[
        [
            "valor_transacao",
            "alta_frequencia_tempo",
            "linha_negocio",
            "categoria_basileia"
        ]
    ],
    drop_first=True
)

# =====================================================================
# DIAGNÓSTICO TEMPORÁRIO DO ONE-HOT ENCODING
# =====================================================================
print("\nDimensão X:")
print(X.shape)
print("\nColunas:")
print(X.columns.tolist())

# =====================================================================
# Modelo EconML
# =====================================================================
modelo = CausalForestDML(
    model_y=RandomForestRegressor(
        random_state=42
    ),
    model_t=RandomForestRegressor(
        random_state=42
    ),
    n_estimators=300,
    random_state=42
)

# Treinamento
modelo.fit(
    Y,
    T,
    X=X
)

# CATE
cate = modelo.effect(X)
df["cate"] = cate

# Estatísticas
print("\nResumo do CATE")
print(
    pd.Series(cate)
    .describe()
)

# Análises agregadas

## Por linha_negocio
print(
    df.groupby("linha_negocio")["cate"]
      .mean()
      .sort_values()
)

## Por categoria_basileia
print(
    df.groupby("categoria_basileia")["cate"]
      .mean()
      .sort_values()
)

# Gráfico
plt.figure(
    figsize=(10,6)
)
plt.hist(
    cate,
    bins=30,
    color="#4C78A8",
    edgecolor="black"
)
plt.axvline(
    cate.mean(),
    color="red",
    linestyle="--",
    linewidth=2,
    label=f"Média = {cate.mean():.2f}"
)
plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.3
)
plt.legend()

plt.title(
    "Distribuição dos Efeitos Causais Individuais"
)
plt.xlabel(
    "CATE"
)
plt.ylabel(
    "Frequência"
)
plt.tight_layout()
plt.savefig(
    FIGURES_DIR / "05_econml_cate.png",
    dpi=600,
    bbox_inches="tight"
)
plt.close()

# =====================================================================
# GRÁFICO 06
# EFEITO MÉDIO POR LINHA DE NEGÓCIO
# =====================================================================
cate_linha_negocio = (
    df.groupby("linha_negocio")["cate"]
      .mean()
      .sort_values()
)

plt.figure(figsize=(10, 6))

cate_linha_negocio.plot(
    kind="barh",
    color="#4C78A8",
    edgecolor="black"
)

for i, v in enumerate(cate_linha_negocio):
    plt.text(
        v,
        i,
        f"{v:.2f}",
        va="center"
    )

plt.title(
    "Benefício Médio do COSO por Linha de Negócio",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "CATE Médio (R$)"
)

plt.ylabel(
    "Linha de Negócio"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "06_econml_linha_negocio.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()

print(
    "\nGráfico por linha de negócio salvo com sucesso."
)

# =====================================================================
# GRÁFICO 07
# EFEITO MÉDIO POR CATEGORIA BASILEIA
# =====================================================================
rotulos_categoria = {

    "Clientes, Produtos e Práticas de Negócio":
        "Clientes/Produtos",

    "Execução, Entrega e Gestão de Processos":
        "Execução de Processos",

    "Falhas em Sistemas e Interrupção de Negócios":
        "Falhas em Sistemas",

    "Práticas Trabalhistas e Segurança":
        "Práticas Trabalhistas",

    "Fraude Interna":
        "Fraude Interna",

    "Fraude Externa":
        "Fraude Externa",

    "Danos a Ativos Físicos":
        "Danos Físicos"
}

cate_categoria = (
    df.groupby("categoria_basileia")["cate"]
      .mean()
      .sort_values()
)

cate_categoria_grafico = cate_categoria.copy()

cate_categoria_grafico.index = [
    rotulos_categoria.get(
        categoria,
        categoria
    )
    for categoria in cate_categoria_grafico.index
]

plt.figure(figsize=(12, 6))

cate_categoria_grafico.plot(
    kind="barh",
    color="#72B7B2",
    edgecolor="black"
)

for i, v in enumerate(cate_categoria):
    plt.text(
        v,
        i,
        f"{v:.2f}",
        va="center"
    )

plt.title(
    "Benefício Médio do COSO por Categoria de Basileia",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "CATE Médio (R$)"
)

plt.ylabel(
    "Categoria Basileia"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "07_econml_categoria_basileia.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()

print(
    "\nGráfico por categoria Basileia salvo com sucesso."
)

# Relatório
with open(
    REPORTS_DIR / "04_relatorio_econml.txt",
    "w",
    encoding="utf-8"
) as arq:
    arq.write(
        "RESULTADO EconML\n\n"
    )
    arq.write(
        pd.Series(cate)
        .describe()
        .round(2)
        .to_string()
    )
    arq.write(
        "\n\n"
        + "=" * 60
        + "\n"
    )
    arq.write(
        "\nEFEITO MÉDIO POR LINHA DE NEGÓCIO\n\n"
    )
    arq.write(
        cate_linha_negocio.round(2).to_string()
    )
    arq.write(
        "\n\n"
        + "=" * 60
        + "\n"
    )
    arq.write(
        "\nEFEITO MÉDIO POR CATEGORIA BASILEIA\n\n"
    )
    arq.write(
        cate_categoria.round(2).to_string()
    )
    arq.write(
        "\n\n"
        + "=" * 60
        + "\n"
    )
    arq.write(
        "\n\nCONCLUSÃO PRELIMINAR\n\n"
    )
    arq.write(
        "O CATE médio encontrado foi R$ "
        f"{cate.mean():.2f}. "
    )
    arq.write(
        "Os resultados indicam heterogeneidade "
        "dos efeitos do tratamento entre linhas "
        "de negócio e categorias de Basileia."
    )

    melhor_linha = cate_linha_negocio.idxmin()

    melhor_categoria = cate_categoria.idxmin()

    arq.write(
        f"\n\nMaior benefício observado na linha "
        f"{melhor_linha}.\n"
    )

    arq.write(
        f"Maior benefício observado na categoria "
        f"{melhor_categoria}.\n"
    )