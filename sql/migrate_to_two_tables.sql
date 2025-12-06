-- Script de migración: Separar sustainability_scores en dos tablas
-- Opción 1: Si NO tienes datos importantes, usa este script para eliminar y recrear

-- ============================================
-- PASO 1: Eliminar tablas existentes (si existen)
-- ============================================
-- CUIDADO: Esto eliminará todos los datos
-- Solo ejecuta esto si no tienes datos importantes

DROP TABLE IF EXISTS list_items CASCADE;
DROP TABLE IF EXISTS shopping_lists CASCADE;
DROP TABLE IF EXISTS sustainability_scores CASCADE;  -- Tabla antigua
DROP TABLE IF EXISTS product_stores CASCADE;
DROP TABLE IF EXISTS product_sustainability_data CASCADE;  -- Nueva tabla
DROP TABLE IF EXISTS stores CASCADE;
DROP TABLE IF EXISTS products CASCADE;

-- ============================================
-- PASO 2: Ejecutar el schema.sql completo
-- ============================================
-- Después de ejecutar este script, ejecuta el schema.sql completo
-- que ya tiene las dos tablas separadas

