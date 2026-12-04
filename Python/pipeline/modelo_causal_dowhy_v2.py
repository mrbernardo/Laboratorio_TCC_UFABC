# pipeline/modelo_causal_dowhy_v2.py

# =====================================================================
# INFERÊNCIA CAUSAL (DOWHY)
# TCC - RISCO OPERACIONAL
#
# Objetivo:
# Estimar o efeito causal médio associado à presença de controles
# alinhados ao Framework COSO sobre o prejuízo operacional final.
#
# Técnica:
# DoWhy
#
# Tratamento (T):
# controle_coso
#
# Variável de Resultado (Y):
# prejuizo_final
#
# Variáveis de Ajuste:
# • categoria_basileia
# • linha_negocio
#
# Estratégia de Identificação:
# Backdoor Criterion
#
# Testes de Robustez:
# • Placebo Treatment Refuter
#
# Resultado Esperado:
# Estimar o Average Treatment Effect (ATE) associado à presença dos
# controles COSO.
#
# Entregáveis:
# - 03_relatorio_dowhy.txt
#
# Autor:
# Marcelo Regis Bernardo
#
# Versão:
# 2.0
# =====================================================================

# =====================================================================
# INFERÊNCIA CAUSAL
# DoWhy
# =====================================================================
from dowhy import CausalModel
from graphviz import Source

from config.paths import (
    REPORTS_DIR,
    FIGURES_DIR
)
from services.incidente_service import (
    obter_incidentes
)

# =====================================================================
# DAG BASE
# Serão utilizados:
# controle_coso
# ↓
# falha_controle_interno
# ↓
# incidente_risco
# ↓
# prejuizo_final
# além dos confundidores.
# =====================================================================
causal_graph = """
digraph {

    linha_negocio -> controle_coso;
    linha_negocio -> prejuizo_final;

    categoria_basileia -> controle_coso;
    categoria_basileia -> prejuizo_final;

    controle_coso -> falha_controle_interno;

    falha_controle_interno -> incidente_risco;

    incidente_risco -> prejuizo_final;

    valor_transacao -> prejuizo_final;
}
"""
'''
# =====================================================================
# FUNÇÃO GENÉRICA
# =====================================================================
def executar_experimento(
    df_modelo,
    nome_experimento
):
    print(
        f"\nExecutando: {nome_experimento}"
    )
    model = CausalModel(
        data=df_modelo,
        treatment="controle_coso",
        outcome="prejuizo_final",
        graph=causal_graph
    )
    identified_estimand = (
        model.identify_effect(
            proceed_when_unidentifiable=True
        )
    )

    print(identified_estimand)

    causal_estimate = (
        model.estimate_effect(
            identified_estimand,
            method_name=
            "backdoor.linear_regression"
        )
    )
    efeito = causal_estimate.value
    refutacao = (
        model.refute_estimate(
            identified_estimand,
            causal_estimate,
            method_name=
            "placebo_treatment_refuter",
            placebo_type="permute",
            random_state=42
        )
    )
    return {
        "ate": efeito,
        "placebo":
        refutacao.new_effect
    }

# =====================================================================
# EXPERIMENTO A
# Com a variável peso_categoria inclusa
# =====================================================================
resultado_com_peso = executar_experimento(
    df.copy(),
    "COM PESO"
)

# =====================================================================
# EXPERIMENTO B
# Sem incluir a variável peso_categoria
# =====================================================================
df_sem_peso = df.drop(
    columns=[
        "peso_categoria"
    ]
)

resultado_sem_peso = executar_experimento(
    df_sem_peso,
    "SEM PESO"
)

# =====================================================================
# COMPARAÇÃO DOS RESULTADOS OBTIDOS
# =====================================================================
print("\n")
print("=" * 60)
print(
    "COMPARAÇÃO DOS EXPERIMENTOS"
)
print("=" * 60)
print(
    f"\nATE COM PESO : "
    f"{resultado_com_peso['ate']:.2f}"
)
print(
    f"ATE SEM PESO : "
    f"{resultado_sem_peso['ate']:.2f}"
)
print(
    f"\nPLACEBO COM PESO : "
    f"{resultado_com_peso['placebo']:.2f}"
)
print(
    f"PLACEBO SEM PESO : "
    f"{resultado_sem_peso['placebo']:.2f}"
)

# =====================================================================
# RELATÓRIO CONSOLIDADO
# =====================================================================
with open(
    "relatorios_tcc/03_comparacao_dowhy.txt",
    "w",
    encoding="utf-8"
) as arq:
    arq.write(
        "COMPARAÇÃO DOS MODELOS CAUSAIS\n\n"
    )
    arq.write(
        f"ATE COM PESO: "
        f"{resultado_com_peso['ate']:.2f}\n"
    )
    arq.write(
        f"ATE SEM PESO: "
        f"{resultado_sem_peso['ate']:.2f}\n"
    )
    arq.write(
        f"\nPLACEBO COM PESO: "
        f"{resultado_com_peso['placebo']:.2f}\n"
    )
    arq.write(
        f"PLACEBO SEM PESO: "
        f"{resultado_sem_peso['placebo']:.2f}\n"
    )
'''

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

if "peso_categoria" in df.columns:
    df = df.drop(
        columns=["peso_categoria"]
    )

# =====================================================================
# DAG FINAL
# =====================================================================
causal_graph = """
digraph {

    linha_negocio -> controle_coso;
    linha_negocio -> prejuizo_final;

    categoria_basileia -> controle_coso;
    categoria_basileia -> prejuizo_final;

    controle_coso -> falha_controle_interno;

    falha_controle_interno -> incidente_risco;

    incidente_risco -> prejuizo_final;

    valor_transacao -> prejuizo_final;

}
"""
causal_graph = """
digraph {

    rankdir=TB;

    graph [
        dpi=600,
        size="10,12!",
        ratio=fill
    ];

    node [
        shape=box,
        style=filled,
        fillcolor=lightblue,
        fontsize=16,
        width=2.5,
        height=0.8
    ];

    edge [
        penwidth=2
    ];

    linha_negocio;
    categoria_basileia;
    controle_coso;
    falha_controle_interno;
    incidente_risco;
    valor_transacao;
    prejuizo_final;

    linha_negocio -> controle_coso;
    linha_negocio -> prejuizo_final;

    categoria_basileia -> controle_coso;
    categoria_basileia -> prejuizo_final;

    controle_coso -> falha_controle_interno;

    falha_controle_interno -> incidente_risco;

    incidente_risco -> prejuizo_final;

    valor_transacao -> prejuizo_final;
}
"""
# =====================================================================
# RELATÓRIO DE DIAGNÓSTICO
# =====================================================================
'''
print("\nColunas disponíveis:")
print(df.columns.tolist())
print("\nTipos:")
print(
    df[
        [
            "controle_coso",
            "falha_controle_interno",
            "incidente_risco"
        ]
    ].dtypes
)
'''
# =====================================================================
# MODELO CAUSAL
# =====================================================================
model = CausalModel(
    data=df,
    treatment="controle_coso",
    outcome="prejuizo_final",
    graph=causal_graph
)

# Identificação do Efeito
identified_estimand = (
    model.identify_effect(
        proceed_when_unidentifiable=True
    )
)
print(identified_estimand)

# Estimação
causal_estimate = (
    model.estimate_effect(
        identified_estimand,
        method_name=
        "backdoor.linear_regression"
    )
)

# Refutação por Placebo
refutacao = (
    model.refute_estimate(
        identified_estimand,
        causal_estimate,
        method_name=
        "placebo_treatment_refuter",
        placebo_type="permute",
        random_state=42
    )
)

# =====================================================================
# RELATÓRIO FINAL
# =====================================================================
with open(
    REPORTS_DIR / "03_relatorio_dowhy.txt",
    "w",
    encoding="utf-8"
) as arq:
    arq.write(
        "RESULTADO FINAL DOWHY\n\n"
    )
    arq.write(
        f"ATE: {causal_estimate.value:.2f}\n"
    )
    arq.write(
        f"PLACEBO: {refutacao.new_effect:.2f}\n"
    )
    arq.write(
        f"\nESTIMAND:\n{identified_estimand}"
    )

    arq.write(
        "\n\nINTERPRETACAO:\n"
    )

    arq.write(
        f"A presença de controles COSO "
        f"reduz o prejuízo esperado em "
        f"aproximadamente "
        f"R$ {abs(causal_estimate.value):,.2f}.\n"
    )

# =====================================================================
# GERAÇÃO DO DAG CAUSAL
# =====================================================================
#
# O DAG representa a hipótese causal utilizada pelo DoWhy para
# identificação do efeito do tratamento.
#
# Arquivo gerado:
# figuras_tcc/04_dag_dowhy.png
# =====================================================================

dag = Source(causal_graph)
dag.format = "png" #"svg" #"png"
dag.render(
    filename=FIGURES_DIR / "04_dag_dowhy",
    cleanup=True
)
print(
    "\nDAG causal salvo com sucesso."
)