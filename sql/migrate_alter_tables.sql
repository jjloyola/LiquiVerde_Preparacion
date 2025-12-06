-- Script de migración: Separar sustainability_scores en dos tablas
-- Opción 2: Si TIENES datos que quieres mantener, usa este script con ALTER TABLE

-- ============================================
-- PASO 1: Crear nueva tabla product_sustainability_data
-- ============================================
CREATE TABLE IF NOT EXISTS product_sustainability_data (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    -- Datos de Open Food Facts
    carbon_footprint DECIMAL(10, 2),
    ecoscore_score INTEGER,
    ecoscore_grade VARCHAR(1),
    packaging_type VARCHAR(50),
    packaging_materials TEXT,
    packaging_recyclable BOOLEAN,
    origin_country VARCHAR(100),
    countries_tags TEXT,
    -- Certificaciones
    is_fair_trade BOOLEAN DEFAULT FALSE,
    is_organic BOOLEAN DEFAULT FALSE,
    labels_tags TEXT,
    -- Metadata
    data_source VARCHAR(50) DEFAULT 'open_food_facts',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- PASO 2: Migrar datos de sustainability_scores a product_sustainability_data
-- ============================================
-- Copiar los datos que ya existen en sustainability_scores
INSERT INTO product_sustainability_data (
    product_id,
    carbon_footprint,
    packaging_type,
    origin_country,
    is_fair_trade,
    is_organic,
    is_local,
    created_at,
    updated_at
)
SELECT 
    product_id,
    carbon_footprint,
    packaging_type,
    origin_country,
    is_fair_trade,
    is_organic,
    is_local,
    created_at,
    updated_at
FROM sustainability_scores
ON CONFLICT (product_id) DO NOTHING;

-- ============================================
-- PASO 3: Modificar tabla sustainability_scores
-- ============================================
-- Eliminar columnas que ahora están en product_sustainability_data
ALTER TABLE sustainability_scores 
    DROP COLUMN IF EXISTS carbon_footprint,
    DROP COLUMN IF EXISTS packaging_type,
    DROP COLUMN IF EXISTS origin_country,
    DROP COLUMN IF EXISTS is_fair_trade,
    DROP COLUMN IF EXISTS is_organic;

-- Modificar total_score para usar promedio ponderado
-- Primero eliminar la columna generada
ALTER TABLE sustainability_scores 
    DROP COLUMN IF EXISTS total_score;

-- Agregar la nueva columna con promedio ponderado
ALTER TABLE sustainability_scores 
    ADD COLUMN total_score DECIMAL(5, 2) GENERATED ALWAYS AS (
        (economic_score * 0.3 + environmental_score * 0.4 + social_score * 0.3)
    ) STORED;

-- Renombrar created_at a calculated_at (opcional, para claridad)
ALTER TABLE sustainability_scores 
    RENAME COLUMN created_at TO calculated_at;

-- ============================================
-- PASO 4: Crear índices
-- ============================================
CREATE INDEX IF NOT EXISTS idx_product_sustainability_data_product_id 
    ON product_sustainability_data(product_id);
CREATE INDEX IF NOT EXISTS idx_product_sustainability_data_carbon_footprint 
    ON product_sustainability_data(carbon_footprint);
CREATE INDEX IF NOT EXISTS idx_sustainability_scores_environmental_score 
    ON sustainability_scores(environmental_score);

-- ============================================
-- PASO 5: Agregar comentarios
-- ============================================
COMMENT ON TABLE product_sustainability_data IS 
    'Datos crudos de sostenibilidad obtenidos de APIs (Open Food Facts, Carbon Interface, etc.)';
COMMENT ON TABLE sustainability_scores IS 
    'Scores calculados de sostenibilidad (económico, ambiental, social) por producto';

