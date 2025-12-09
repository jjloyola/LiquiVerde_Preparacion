-- LiquiVerde Database Schema
-- Proyecto de Preparación - Fase 1

-- ============================================
-- TABLA: products
-- ============================================
-- Tabla unificada que contiene información básica, datos de sostenibilidad y scores calculados
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    -- Información básica del producto
    product_name VARCHAR(255) NOT NULL,
    barcode VARCHAR(50) UNIQUE,
    category VARCHAR(100),
    brand VARCHAR(100),
    description TEXT,
    unit VARCHAR(50), -- ej: "kg", "litro", "unidad"
    image_url TEXT,
    -- Datos de sostenibilidad (de Open Food Facts, etc.)
    carbon_footprint DECIMAL(10, 2), -- kg CO2 equivalente
    ecoscore_score INTEGER, -- Score ambiental de Open Food Facts (0-100)
    ecoscore_grade VARCHAR(1), -- Letra del ecoscore (a, b, c, d, e)
    packaging_type VARCHAR(400), -- Tipo procesado: "plástico", "vidrio", "cartón", "metal"
    packaging_materials TEXT, -- Tags originales de packaging (JSON o texto)
    packaging_recyclable BOOLEAN, -- Si el packaging es reciclable
    origin_country VARCHAR(100), -- País de origen
    countries_tags TEXT, -- Países donde se vende (JSON o texto, para determinar is_local)
    is_fair_trade BOOLEAN DEFAULT FALSE, -- Detectado desde labels_tags
    is_organic BOOLEAN DEFAULT FALSE, -- Detectado desde labels_tags
    labels_tags TEXT, -- Tags originales de certificaciones (JSON o texto)
    data_source VARCHAR(200) DEFAULT 'open_food_facts', -- Fuente de los datos
    -- Scores calculados de sostenibilidad
    economic_score DECIMAL(5, 2) CHECK (economic_score IS NULL OR (economic_score >= 0 AND economic_score <= 100)),
    environmental_score DECIMAL(5, 2) CHECK (environmental_score IS NULL OR (environmental_score >= 0 AND environmental_score <= 100)),
    social_score DECIMAL(5, 2) CHECK (social_score IS NULL OR (social_score >= 0 AND social_score <= 100)),
    -- Score total (promedio ponderado: Económico 30% + Ambiental 40% + Social 30%)
    total_score DECIMAL(5, 2) GENERATED ALWAYS AS (
        CASE 
            WHEN economic_score IS NOT NULL AND environmental_score IS NOT NULL AND social_score IS NOT NULL
            THEN (economic_score * 0.3 + environmental_score * 0.4 + social_score * 0.3)
            ELSE NULL
        END
    ) STORED,
    is_local BOOLEAN DEFAULT FALSE, -- Calculado desde countries_tags
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    calculated_at TIMESTAMP -- Fecha de cálculo de scores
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
CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);

CREATE INDEX IF NOT EXISTS idx_product_stores_product_id ON product_stores(product_id);
CREATE INDEX IF NOT EXISTS idx_product_stores_store_id ON product_stores(store_id);
CREATE INDEX IF NOT EXISTS idx_product_stores_price ON product_stores(price);

CREATE INDEX IF NOT EXISTS idx_products_carbon_footprint ON products(carbon_footprint);
CREATE INDEX IF NOT EXISTS idx_products_total_score ON products(total_score);
CREATE INDEX IF NOT EXISTS idx_products_environmental_score ON products(environmental_score);
CREATE INDEX IF NOT EXISTS idx_products_ecoscore_score ON products(ecoscore_score);

CREATE INDEX IF NOT EXISTS idx_list_items_list_id ON list_items(list_id);
CREATE INDEX IF NOT EXISTS idx_list_items_product_id ON list_items(product_id);

-- ============================================
-- COMENTARIOS en tablas (documentación)
-- ============================================

COMMENT ON TABLE products IS 'Tabla unificada de productos con información básica, datos de sostenibilidad y scores calculados';
COMMENT ON TABLE stores IS 'Tiendas físicas y online donde se pueden comprar productos';
COMMENT ON TABLE product_stores IS 'Relación productos-tiendas con precios y disponibilidad';
COMMENT ON TABLE shopping_lists IS 'Listas de compras creadas por usuarios';
COMMENT ON TABLE list_items IS 'Productos agregados a las listas de compras';

