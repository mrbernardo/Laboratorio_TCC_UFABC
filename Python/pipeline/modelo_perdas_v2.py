# pipeline/modelo_perdas_v2.py

# =====================================================================
# MODELO B - ESTIMATIVA DE PERDAS
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Estimar o prejuízo financeiro associado aos eventos de risco
# operacional.
#
# Diferentemente do Modelo A, que estima a probabilidade de ocorrência
# de incidentes, este modelo busca estimar a severidade financeira das
# perdas.
#
# Técnica:
# XGBRegressor
#
# Variável Alvo:
# prejuizo_final
#
# Métricas:
# • MAE
# • RMSE
# • R²
#
# Entregáveis:
# • 06_relatorio_modelo_b.txt
# • 09_modelo_b_real_vs_previsto.png
# • 10_modelo_b_importancia.png
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

from config.paths import (
    MODELS_DIR,
    FIGURES_DIR,
    REPORTS_DIR
)
from services.incidente_service import (
    obter_incidentes
)

# Carregamento da Base
'''
print(
    "\nCarregando base..."
)

df = pd.read_csv(
    DATA_RAW_DIR / "dados_sinteticos.csv"
)
'''
print(
    "\nCarregando base do Supabase..."
)

df = obter_incidentes()

df = df[
    df["incidente_risco"] == 1
].copy()

print(
    f"{len(df)} registros carregados."
)

# Variável Alvo
y = df["prejuizo_final"]

# Remoção dos dados que não devem entrar na regressão
colunas_remover = [
    "id_transacao",

    "data_evento",
    "data_registro",

    "created_at",
    "updated_at",

    "descricao_incidente",
    "origem_registro",

    "score_risco",
    "probabilidade_incidente",

    "valor_perda_bruta",
    "valor_recuperado",
    "impacto_financeiro_liquido",

    "incidente_risco",
    "prejuizo_final"
]

# Preparação
X = pd.get_dummies(
    df.drop(columns=colunas_remover),
    drop_first=True
)

print("\nDimensão X:")
print(X.shape)
print("\nColunas:")
print(X.columns.tolist())

# Separação treino/teste
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X, y,
    test_size=0.30,
    random_state=42
)

# Modelo
modelo = XGBRegressor(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.05,
    random_state=42
)

# Treinamento
print(
    "\nTreinando Modelo B..."
)

modelo.fit(
    X_treino,
    y_treino
)

importancias = pd.DataFrame({
    "variavel": X.columns,
    "importancia": modelo.feature_importances_
})

importancias = (
    importancias
    .sort_values(
        by="importancia",
        ascending=False
    )
)

plt.figure(
    figsize=(10,6)
)

top10 = importancias.head(10).copy()

nomes_curtos = {
    "incidente_risco":
        "Incidente",
    "valor_transacao":
        "Valor Transação",
    "controle_coso":
        "Controle COSO",
    "alta_frequencia_tempo":
        "Alta Frequência",
    "falha_controle_interno":
        "Falha Controle",
    "linha_negocio_Gestão de Ativos":
        "Gestão Ativos",
    "linha_negocio_Varejo":
        "Varejo",
    "linha_negocio_Tesouraria":
        "Tesouraria",
    "categoria_basileia_Falhas em Sistemas e Interrupção de Negócios":
        "Falhas Sistemas",
    "categoria_basileia_Execução, Entrega e Gestão de Processos":
        "Execução Processos",
    "linha_negocio_Corporate":
        "Corporate",
    "peso_categoria":
        "Peso Categoria",
    "linha_negocio_Comercial":
        "Comercial",
    "categoria_basileia_Fraude Interna":
        "Fraude Interna"
}

top10_relatorio = top10.copy()

top10_relatorio["variavel"] = (
    top10_relatorio["variavel"]
    .replace(nomes_curtos)
)

top10_grafico = top10.copy()

top10_grafico["variavel"] = (
    top10_grafico["variavel"]
    .replace(nomes_curtos)
)

# Previsões
previsoes = modelo.predict(
    X_teste
)

# Métricas
mae = mean_absolute_error(
    y_teste,
    previsoes
)

rmse = np.sqrt(
    mean_squared_error(
        y_teste,
        previsoes
    )
)

r2 = r2_score(
    y_teste,
    previsoes
)

residuos = (
    y_teste -
    previsoes
)

# Exibição
print("\n")
print("=" * 60)
print("MODELO B - ESTIMATIVA DE PERDAS")
print("=" * 60)
print(
    f"MAE  : {mae:.2f}"
)
print(
    f"RMSE : {rmse:.2f}"
)
print(
    f"R²   : {r2:.4f}"
)
print("=" * 60)

# Relatório
with open(
    REPORTS_DIR / "06_relatorio_modelo_b.txt",
    "w",
    encoding="utf-8"
) as arq:
    arq.write(
        "MODELO B - ESTIMATIVA DE PERDAS\n\n"
    )
    arq.write(
        f"MAE  : {mae:.2f}\n"
    )
    arq.write(
        f"RMSE : {rmse:.2f}\n"
    )
    arq.write(
        f"R²   : {r2:.4f}\n"
    )
    arq.write(
        "\n\nTOP 10 VARIÁVEIS\n\n"
    )
    arq.write(
        top10_relatorio
        .to_string(index=False)
    )

# Gráfico Real × Previsto
plt.figure(
    figsize=(8, 8)
)
plt.scatter(
    y_teste,
    previsoes,
    alpha=0.4
)

plt.plot(
    [y_teste.min(), y_teste.max()],
    [y_teste.min(), y_teste.max()],
    color="red",
    linewidth=2
)

plt.xlabel(
    "Prejuízo Real"
)

plt.ylabel(
    "Prejuízo Previsto"
)

plt.title(
    "Modelo B - Real vs Previsto"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "09_modelo_b_real_vs_previsto.png",
    dpi=600,
    bbox_inches="tight"
)
plt.close()

plt.figure(
    figsize=(9, 5)
)

plt.barh(
    top10_grafico["variavel"],
    top10_grafico["importancia"]
)

plt.title(
    "Top 10 Variáveis Mais Importantes"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "10_modelo_b_importancia.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()

plt.figure(
    figsize=(8,6)
)

plt.scatter(
    previsoes,
    residuos,
    alpha=0.4
)

plt.axhline(
    0,
    color="red"
)

plt.xlabel(
    "Valor Previsto"
)

plt.ylabel(
    "Resíduo"
)

plt.title(
    "Distribuição dos Resíduos"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "11_modelo_b_residuos.png",
    dpi=600,
    bbox_inches="tight"
)

plt.close()

# Salvamento do modelo
joblib.dump(
    modelo,
    MODELS_DIR / "modelo_perdas.joblib"
)

print(
    "\nModelo salvo com sucesso."
)