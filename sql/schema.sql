-- LiquiVerde Database Schema
-- Proyecto de Preparación - Fase 1

-- ============================================
-- TABLA: products
-- ============================================
-- Almacena información básica de productos
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    barcode VARCHAR(50) UNIQUE,
    category VARCHAR(100),
    brand VARCHAR(100),
    description TEXT,
    unit VARCHAR(50), -- ej: "kg", "litro", "unidad"
    image_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: stores
-- ============================================
-- Almacena información de tiendas
CREATE TABLE IF NOT EXISTS stores (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Chile',
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    phone VARCHAR(50),
    website TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: product_stores
-- ============================================
-- Relación muchos-a-muchos: productos disponibles en tiendas
-- Un producto puede estar en múltiples tiendas con diferentes precios
CREATE TABLE IF NOT EXISTS product_stores (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    price DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'CLP',
    availability BOOLEAN DEFAULT TRUE,
    stock_quantity INTEGER,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id, store_id)
);

-- ============================================
-- TABLA: product_sustainability_data
-- ============================================
-- Datos crudos de sostenibilidad obtenidos de APIs (Open Food Facts, etc.)
-- Estos datos se usan como fuente para calcular los scores
CREATE TABLE IF NOT EXISTS product_sustainability_data (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    -- Datos de Open Food Facts
    carbon_footprint DECIMAL(10, 2), -- kg CO2 equivalente (de ecoscore_data.agribalyse.co2_total)
    ecoscore_score INTEGER, -- Score ambiental de Open Food Facts (0-100, si está disponible)
    ecoscore_grade VARCHAR(1), -- Letra del ecoscore (a, b, c, d, e)
    packaging_type VARCHAR(50), -- Tipo procesado: "plástico", "vidrio", "cartón", "metal", "reciclable"
    packaging_materials TEXT, -- Tags originales de packaging (JSON o texto separado por comas)
    packaging_recyclable BOOLEAN, -- Si el packaging es reciclable
    origin_country VARCHAR(100), -- País de origen (de countries_tags u origins)
    countries_tags TEXT, -- Países donde se vende (JSON o texto, para determinar is_local)
    -- Certificaciones (de labels_tags)
    is_fair_trade BOOLEAN DEFAULT FALSE, -- Detectado desde labels_tags
    is_organic BOOLEAN DEFAULT FALSE, -- Detectado desde labels_tags
    labels_tags TEXT, -- Tags originales de certificaciones (JSON o texto)
    -- Metadata
    data_source VARCHAR(50) DEFAULT 'open_food_facts', -- Fuente de los datos
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: sustainability_scores
-- ============================================
-- Scores calculados de sostenibilidad (económico, ambiental, social)
-- Estos scores se calculan desde los datos crudos en product_sustainability_data
-- y desde los precios en product_stores
CREATE TABLE IF NOT EXISTS sustainability_scores (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    -- Scores calculados
    economic_score DECIMAL(5, 2) CHECK (economic_score >= 0 AND economic_score <= 100),
    environmental_score DECIMAL(5, 2) CHECK (environmental_score >= 0 AND environmental_score <= 100),
    social_score DECIMAL(5, 2) CHECK (social_score >= 0 AND social_score <= 100),
    -- Score total (promedio ponderado: Económico 30% + Ambiental 40% + Social 30%)
    total_score DECIMAL(5, 2) GENERATED ALWAYS AS (
        (economic_score * 0.3 + environmental_score * 0.4 + social_score * 0.3)
    ) STORED,
    -- Flags calculados (pueden derivarse de product_sustainability_data)
    is_local BOOLEAN DEFAULT FALSE, -- Calculado desde countries_tags
    -- Metadata
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: shopping_lists
-- ============================================
-- Listas de compras de usuarios
CREATE TABLE IF NOT EXISTS shopping_lists (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    budget_max DECIMAL(10, 2),
    currency VARCHAR(3) DEFAULT 'CLP',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: list_items
-- ============================================
-- Items (productos) en las listas de compras
CREATE TABLE IF NOT EXISTS list_items (
    id SERIAL PRIMARY KEY,
    list_id INTEGER NOT NULL REFERENCES shopping_lists(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity DECIMAL(10, 2) NOT NULL DEFAULT 1.0,
    priority INTEGER DEFAULT 5 CHECK (priority >= 1 AND priority <= 10), -- 1 = baja, 10 = alta
    notes TEXT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(list_id, product_id)
);

-- ============================================
-- ÍNDICES para mejorar rendimiento
-- ============================================

-- Índices para búsquedas frecuentes
CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);

CREATE INDEX IF NOT EXISTS idx_product_stores_product_id ON product_stores(product_id);
CREATE INDEX IF NOT EXISTS idx_product_stores_store_id ON product_stores(store_id);
CREATE INDEX IF NOT EXISTS idx_product_stores_price ON product_stores(price);

CREATE INDEX IF NOT EXISTS idx_product_sustainability_data_product_id ON product_sustainability_data(product_id);
CREATE INDEX IF NOT EXISTS idx_product_sustainability_data_carbon_footprint ON product_sustainability_data(carbon_footprint);

CREATE INDEX IF NOT EXISTS idx_sustainability_scores_product_id ON sustainability_scores(product_id);
CREATE INDEX IF NOT EXISTS idx_sustainability_scores_total_score ON sustainability_scores(total_score);
CREATE INDEX IF NOT EXISTS idx_sustainability_scores_environmental_score ON sustainability_scores(environmental_score);

CREATE INDEX IF NOT EXISTS idx_list_items_list_id ON list_items(list_id);
CREATE INDEX IF NOT EXISTS idx_list_items_product_id ON list_items(product_id);

-- ============================================
-- COMENTARIOS en tablas (documentación)
-- ============================================

COMMENT ON TABLE products IS 'Catálogo de productos disponibles';
COMMENT ON TABLE stores IS 'Tiendas físicas y online donde se pueden comprar productos';
COMMENT ON TABLE product_stores IS 'Relación productos-tiendas con precios y disponibilidad';
COMMENT ON TABLE product_sustainability_data IS 'Datos crudos de sostenibilidad obtenidos de APIs (Open Food Facts, Carbon Interface, etc.)';
COMMENT ON TABLE sustainability_scores IS 'Scores calculados de sostenibilidad (económico, ambiental, social) por producto';
COMMENT ON TABLE shopping_lists IS 'Listas de compras creadas por usuarios';
COMMENT ON TABLE list_items IS 'Productos agregados a las listas de compras';

