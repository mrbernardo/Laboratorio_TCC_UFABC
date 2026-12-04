# tests/teste_insert_simulacao.py

# ============================================================
# PROJETO:
# Laboratório de Risco Operacional com IA Explicável,
# Inferência Causal e Prescrição Contrafactual
#
# TCC - Pós-Graduação em Inteligência Artificial
#
# TESTE:
# Inserção de Simulação da API
#
# OBJETIVO:
# Validar a gravação de inferências produzidas
# pelos modelos analíticos na tabela simulacoes_api.
#
# RESPONSABILIDADES:
# - Testar conexão com Supabase
# - Testar inserção na tabela simulacoes_api
# - Testar Simulacao_Repository
# - Testar Simulacao_Service
# - Validar estrutura JSONB
# - Verificar funcionamento do Repository Layer
# - Confirmar armazenamento dos resultados
#
# TABELA:
# laboratorio_tcc.simulacoes_api
#
# CAMPOS PRINCIPAIS:
# - entrada_json
# - probabilidade_incidente
# - classificacao
# - prejuizo_estimado
#
# RESULTADO ESPERADO:
# Registro bem-sucedido de uma inferência
# simulada produzida pela API.
#
# CAMADAS TESTADAS:
# Service
#   ↓
# Repository
#   ↓
# SQLAlchemy
#   ↓
# Supabase
#
# VERSÃO:
# 1.0
# ============================================================

import pandas as pd

from services.simulacao_service import (
    registrar_simulacao
)

df = pd.DataFrame([
    {
        "entrada_json": {
            "valor_transacao": 5000.00,
            "alta_frequencia_tempo": False,
            "controle_coso": True,
            "falha_controle_interno": False,
            "peso_categoria": 1.8,
            "linha_negocio": "Corporate",
            "categoria_basileia": "Fraude Externa"
        },

        "probabilidade_incidente": 0.2145,
        "classificacao": False,
        "prejuizo_estimado": 125.75
    }
])

registrar_simulacao(df)

print(
    "\nSimulação registrada com sucesso."
)