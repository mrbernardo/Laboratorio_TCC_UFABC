# tests/teste_insert.py

# =====================================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável, Inferência Causal
# e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Tecnologias e Sistemas de Informação
#
# TESTE:
# Inserção de Incidentes Operacionais
#
# OBJETIVO:
# Validar a gravação de registros na tabela
# laboratorio_tcc.incidentes_operacionais.
#
# RESPONSABILIDADES:
# - Testar Repository Layer
# - Testar persistência de DataFrames
# - Validar constraints da tabela
# - Confirmar integração Pandas → Supabase
#
# TABELA UTILIZADA:
# laboratorio_tcc.incidentes_operacionais
#
# RESULTADO ESPERADO:
# Inserção bem-sucedida de um incidente de teste.
#
# CAMADAS TESTADAS:
# DataFrame
#   ↓
# Repository
#   ↓
# SQLAlchemy
#   ↓
# Supabase
#
# VERSÃO:
# 1.0
#
# DATA:
# Setembro/2026
# =====================================================================

import pandas as pd

from repositories.incidente_repository import (
    inserir_dataframe
)

df = pd.DataFrame([
    {
        "data_evento": "2026-01-01",
        "linha_negocio": "Varejo",
        "categoria_basileia": "Fraude Externa",
        "valor_transacao": 1000,
        "alta_frequencia_tempo": False,
        "controle_coso": True,
        "falha_controle_interno": False,
        "peso_categoria": 2.2,
        "score_risco": 3.5,
        "probabilidade_incidente": 0.15,
        "incidente_risco": False,
        "valor_recuperado": 0,
        "valor_perda_bruta": 0,
        "prejuizo_final": 0,
        "descricao_incidente": "Teste de integração Supabase",
        "origem_registro": "LABORATORIO"
    }
])

inserir_dataframe(df)

# print(contar_incidentes())