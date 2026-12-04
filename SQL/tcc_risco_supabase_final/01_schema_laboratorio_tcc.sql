-- 1. Criação do Schema
CREATE SCHEMA IF NOT EXISTS laboratorio_tcc;

-- 2. Tabela incidentes_operacionais
CREATE TABLE IF NOT EXISTS laboratorio_tcc.incidentes_operacionais (
    id_transacao BIGSERIAL PRIMARY KEY,
    data_evento DATE NOT NULL,
    linha_negocio VARCHAR(100) NOT NULL,
    categoria_basileia VARCHAR(150) NOT NULL,
    valor_transacao NUMERIC(18,2) NOT NULL,
    controle_coso BOOLEAN NOT NULL,
    falha_controle_interno BOOLEAN NOT NULL,
    alta_frequencia_tempo BOOLEAN NOT NULL,
    peso_categoria NUMERIC(5,2),
    score_risco NUMERIC(8,4),
    probabilidade_incidente NUMERIC(8,6),
    incidente_risco BOOLEAN NOT NULL,
    prejuizo_final NUMERIC(18,2),
    origem_registro VARCHAR(50) DEFAULT 'LABORATORIO',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Índices da tabela incidentes_operacionais
CREATE INDEX IF NOT EXISTS idx_incidentes_data_evento
	ON laboratorio_tcc.incidentes_operacionais(data_evento);

CREATE INDEX IF NOT EXISTS idx_incidentes_linha_negocio 
	ON laboratorio_tcc.incidentes_operacionais(linha_negocio);

CREATE INDEX IF NOT EXISTS idx_incidentes_categoria 
	ON laboratorio_tcc.incidentes_operacionais(categoria_basileia);

CREATE INDEX IF NOT EXISTS idx_incidentes_risco 
	ON laboratorio_tcc.incidentes_operacionais(incidente_risco);

-- 4. Tabela simulacoes_api
CREATE TABLE IF NOT EXISTS laboratorio_tcc.simulacoes_api (
    id_simulacao UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_execucao TIMESTAMPTZ DEFAULT NOW(),
    endpoint VARCHAR(50) NOT NULL,
    entrada_json JSONB,
    probabilidade_incidente NUMERIC(8,6),
    classificacao BOOLEAN,
    prejuizo_estimado NUMERIC(18,2),
    tempo_execucao_ms NUMERIC(10,3)
);

-- 5. Índices de auditoria
CREATE INDEX IF NOT EXISTS idx_simulacoes_data
	ON laboratorio_tcc.simulacoes_api(data_execucao);

CREATE INDEX IF NOT EXISTS idx_simulacoes_endpoint
	ON laboratorio_tcc.simulacoes_api(endpoint);

CREATE INDEX IF NOT EXISTS idx_simulacoes_endpoint_data
	ON laboratorio_tcc.simulacoes_api(
    		endpoint,
    		data_execucao
    	);

-- 6. Comentários (opcional, mas recomendado)
COMMENT ON TABLE laboratorio_tcc.incidentes_operacionais
	IS 'Base sintética utilizada para treinamento e avaliação dos modelos analíticos.';

COMMENT ON TABLE laboratorio_tcc.simulacoes_api
	IS 'Tabela de auditoria das inferências realizadas pela API.';