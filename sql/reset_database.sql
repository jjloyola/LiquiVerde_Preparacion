-- Script para eliminar y recrear todas las tablas
-- USO: Ejecutar este script primero, luego ejecutar schema.sql completo
-- CUIDADO: Esto eliminará TODOS los datos de las tablas

-- ============================================
-- PASO 1: Eliminar todas las tablas en orden correcto
-- (respetando dependencias de foreign keys)
-- ============================================

DROP TABLE IF EXISTS list_items CASCADE;
DROP TABLE IF EXISTS shopping_lists CASCADE;
DROP TABLE IF EXISTS sustainability_scores CASCADE;
DROP TABLE IF EXISTS product_sustainability_data CASCADE;
DROP TABLE IF EXISTS product_stores CASCADE;
DROP TABLE IF EXISTS stores CASCADE;
DROP TABLE IF EXISTS products CASCADE;

-- ============================================
-- Verificación: Mostrar tablas restantes (debería estar vacío)
-- ============================================
SELECT 
    table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_type = 'BASE TABLE'
AND table_name IN (
    'products', 
    'stores', 
    'product_stores', 
    'product_sustainability_data', 
    'sustainability_scores', 
    'shopping_lists', 
    'list_items'
);

-- Si la consulta anterior devuelve 0 filas, las tablas se eliminaron correctamente
-- Ahora ejecuta el archivo schema.sql completo para recrear todas las tablas

