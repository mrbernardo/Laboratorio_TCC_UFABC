# pipeline/treinar_modelo_v2.py

# =====================================================================
# MODELO A - PREDIÇÃO DE INCIDENTES
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Treinar um modelo de classificação baseado em XGBoost para estimar a
# probabilidade de ocorrência de incidentes de risco operacional.
#
# Variável Alvo:
# incidente_risco
#
# Técnica:
# XGBClassifier
#
# Avaliação:
# • Accuracy
# • Precision
# • Recall
# • F1-Score
# • ROC-AUC
# • Log Loss
# • Matriz de Confusão
#
# Cuidados Metodológicos:
# Variáveis derivadas do processo de geração do alvo foram removidas
# para evitar Data Leakage.
#
# Entregáveis:
# - modelo_risco.joblib
# - 01_relatorio_xgboost.txt
# - 01_matriz_confusao_xgboost.png
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================

# =====================================================================
# DEFINIÇÃO DAS VARIÁVEIS EXPLICATIVAS
# =====================================================================
#
# Algumas variáveis foram deliberadamente excluídas do treinamento
# do XGBoost.
#
# Motivo:
#
# score_risco e probabilidade_incidente fazem parte do mecanismo de
# geração do alvo incidente_risco.
#
# Se essas colunas fossem incluídas no treinamento, o modelo teria
# acesso indireto à própria resposta, caracterizando Data Leakage
# (vazamento de informação).
#
# Da mesma forma, as variáveis:
#
# valor_perda_bruta
# valor_recuperado
# impacto_financeiro_liquido
# prejuizo_final
#
# representam consequências do incidente e só seriam conhecidas após a
# ocorrência do evento.
#
# Utilizá-las para prever incidente_risco equivaleria a fornecer ao
# modelo informações do futuro.
#
# Por essa razão, apenas variáveis observáveis antes da ocorrência do
# incidente permanecem na modelagem.
# =====================================================================

'''
Para inclusão no capítulo 4:
Foram excluídas do treinamento variáveis derivadas do próprio processo
de geração do evento de risco, bem como atributos que somente estariam
disponíveis após a ocorrência do incidente. Tal procedimento visou
evitar fenômenos de data leakage, garantindo que o modelo fosse
treinado exclusivamente com informações observáveis anteriores (ex ante).
'''

# =====================================================================
# BALANCEAMENTO DAS CLASSES
# =====================================================================
#
# Apesar de a base não apresentar um desbalanceamento extremo, os
# incidentes representam aproximadamente 22% da população.
#
# O parâmetro scale_pos_weight é utilizado para compensar essa
# diferença e evitar que o modelo priorize excessivamente a classe
# majoritária.
# =====================================================================

# =====================================================================
# MODELO A
# PREDIÇÃO DE INCIDENTES DE RISCO OPERACIONAL
# =====================================================================
import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_auc_score
)
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from config.paths import (
    FIGURES_DIR,
    REPORTS_DIR,
    MODELS_DIR
)

# =====================================================================
# LEITURA DA BASE PREPARADA
# =====================================================================
print("\nCarregando base preparada...")
'''
df = pd.read_csv(DATA_RAW_DIR / "dados_sinteticos.csv")
'''
from services.incidente_service import (
    obter_incidentes
)

print("\nCarregando base preparada do Supabase...")

df = obter_incidentes()

print(
    f"{len(df)} registros carregados."
)

# =====================================================================
# TARGET
# =====================================================================
y = df["incidente_risco"]

# =====================================================================
# PREVENÇÃO DE DATA LEAKAGE
# =====================================================================
#
# As variáveis abaixo são removidas porque:
#
# score_risco e probabilidade_incidente fazem parte do mecanismo que
# gerou o alvo (target).
#
# valor_perda_bruta, valor_recuperado, impacto_financeiro_liquido e
# prejuizo_final são consequências do incidente. Portanto, não podem
# ser utilizadas para prever incidente_risco.
#
# O objetivo é fazer o modelo aprender apenas com informações
# disponíveis antes do evento.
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

# =====================================================================
# One-Hot Encoding
# =====================================================================
X = pd.get_dummies(
    df.drop(columns=colunas_remover),
    drop_first=True
)

print("\nDimensão X:")
print(X.shape)
print("\nColunas:")
print(X.columns.tolist())

# =====================================================================
# TREINO E TESTE
# =====================================================================
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

# =====================================================================
# BALANCEAMENTO
# =====================================================================
peso_incidente = (
    len(y_treino[y_treino == 0])
    /
    len(y_treino[y_treino == 1])
)

print(
    f"\nScale Pos Weight: {peso_incidente:.2f}"
)

# =====================================================================
# Treinamento: XGBOOST
# =====================================================================
modelo_xgb = XGBClassifier(
    random_state=42,
    scale_pos_weight=peso_incidente,
    n_estimators=300,
    max_depth=4,
    learning_rate=0.05,
    eval_metric="logloss"
)

print("\nTreinando modelo...")

modelo_xgb.fit(
    X_treino,
    y_treino
)

# =====================================================================
# "Durante o treinamento foi utilizada a métrica de perda logarítmica
# (Log Loss), apropriada para problemas de classificação binária, pois
# considera não apenas o acerto da previsão, mas também o grau de
# confiança associado às probabilidades produzidas pelo modelo."
# =====================================================================

# =====================================================================
# Predição
# =====================================================================
previsoes = modelo_xgb.predict(
    X_teste
)

probabilidades = modelo_xgb.predict_proba(
    X_teste
)[:, 1]

# =====================================================================
# Métricas
# =====================================================================

# =====================================================================
# ROC-AUC
#
# Receiver Operating Characteristic / Area Under the Curve
#
# "O ROC-AUC mede a capacidade do algoritmo em atribuir probabilidades
# mais elevadas aos eventos de risco do que às observações sem
# incidente, independentemente do limiar de classificação adotado."
# =====================================================================

# =====================================================================
# Matriz de Confusão
# =====================================================================
cm = confusion_matrix(
    y_teste,
    previsoes
)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm
)

plt.style.use("default")

fig, ax = plt.subplots(
    figsize=(8,6)
)

disp.plot(
    cmap="Blues",
    ax=ax,
    colorbar=False
)

# Legendas em português
ax.set_xlabel("Classe Prevista", fontsize=12)
ax.set_ylabel("Classe Real", fontsize=12)

# Opcional: substituir 0 e 1 por descrições
ax.set_xticklabels(["Sem Incidente", "Com Incidente"])
ax.set_yticklabels(["Sem Incidente", "Com Incidente"])

plt.title(
    "Matriz de Confusão - Modelo XGBoost",
    fontsize=14,
    fontweight="bold"
)

plt.tight_layout()

# =====================================================================
# Salvando e exibindo a matriz de confusão
# =====================================================================
plt.savefig(
    FIGURES_DIR / "01_matriz_confusao_xgboost.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()

# =====================================================================
# RELATÓRIO FINAL
# =====================================================================
print("\n")
print("=" * 60)
print("RELATÓRIO DE DESEMPENHO DO XGBOOST")
print("=" * 60)

relatorio = classification_report(
    y_teste,
    previsoes,
    zero_division=0
)

roc = roc_auc_score(
    y_teste,
    probabilidades
)

ll = log_loss(
    y_teste,
    probabilidades
)

print(relatorio)

print("=" * 60)

print(
    f"ROC AUC : {roc:.4f}"
)

print(
    f"Log Loss: {ll:.4f}"
)

print("=" * 60)

with open(
    REPORTS_DIR / "01_relatorio_xgboost.txt",
    "w",
    encoding="utf-8"
) as arquivo:
    arquivo.write(
        "=" * 60 + "\n"
    )
    arquivo.write(
        "RELATÓRIO DE DESEMPENHO DO XGBOOST\n"
    )

    arquivo.write(
        "=" * 60 + "\n\n"
    )

    arquivo.write(relatorio)

    arquivo.write(
        f"\n\nROC AUC: {roc:.4f}"
    )

    arquivo.write(
        f"\nLog Loss: {ll:.4f}"
    )

# =====================================================================
# PERSISTÊNCIA
# =====================================================================

joblib.dump(
    modelo_xgb,
    MODELS_DIR / "modelo_risco.joblib"
)

print(
    "\nModelo salvo com sucesso."
)