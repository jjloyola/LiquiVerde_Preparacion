# Contexto del Proyecto LiquiVerde - Input para IA

**Fecha:** 2025-12-03  
**Estado:** Fase 1 - Modelo de Datos y Dataset (En progreso)  
**Repositorio:** Preparacion (Base de datos y preparación de datos)

---

## 1. Contexto del Proyecto

### Objetivo

Proyecto de preparación de base de datos para LiquiVerde, una plataforma de retail inteligente que optimiza compras considerando precio, sostenibilidad (ambiental/social) y disponibilidad.

### Estructura del Proyecto

Este repositorio es solo para la **Fase 1: Modelo de Datos y Dataset**. Los repositorios de Backend y Frontend se crearán después.

---

## 2. Estado Actual - Lo Completado

### ✅ Fase 0: Configuración Inicial

- [x] Entorno virtual Python creado (`venv/`)
- [x] Dependencias instaladas (`requirements.txt`):
  - `psycopg2-binary` - Para PostgreSQL
  - `pandas` - Procesamiento de datos
  - `requests` - Llamadas a APIs
  - `python-dotenv` - Variables de entorno
- [x] Estructura de carpetas creada:
  - `scripts/` - Scripts Python
  - `sql/` - Scripts SQL
  - `data/raw/` - Datos crudos de APIs
  - `data/processed/` - Datos procesados
- [x] `.gitignore` configurado
- [x] `.env.example` creado

### ✅ Fase 1 - Tareas 1-3: Diseño del Modelo de Datos

- [x] Esquema de base de datos diseñado (`sql/schema.sql`)
- [x] 6 tablas principales creadas:
  1. `products` - Catálogo de productos
  2. `stores` - Tiendas físicas y online
  3. `product_stores` - Relación productos-tiendas (precios, disponibilidad)
  4. `product_sustainability_data` - **Datos crudos** de APIs
  5. `sustainability_scores` - **Scores calculados** (económico, ambiental, social)
  6. `shopping_lists` y `list_items` - Listas de compras

**Importante:** Se separó en dos tablas:

- `product_sustainability_data`: Datos crudos de APIs (carbon_footprint, packaging, labels, etc.)
- `sustainability_scores`: Solo scores calculados (economic_score, environmental_score, social_score, total_score)

- [x] Documentación del diseño (`sql/DATABASE_DESIGN.md`)
- [x] Tablas creadas en PostgreSQL (usando DBeaver)

### ✅ Fase 1 - Tareas 4-7: Evaluación de APIs

- [x] APIs probadas y evaluadas:

  - **Open Food Facts** ✅ - API principal seleccionada
  - **OpenStreetMap Nominatim** ✅ - Para geolocalización
  - **Carbon Interface** ⚠️ - API key disponible, opcional
  - **USDA FoodData** ⚠️ - Requiere API key, alternativa
  - **Tesco API** ❌ - No accesible, no recomendada

- [x] Muestras de datos descargadas (`data/raw/`):

  - `open_food_facts_product_3017620422003.json` - Ejemplo de producto
  - `open_food_facts_sample_products.json` - Muestra de productos
  - `openstreetmap_search_supermarket_santiago.json` - Ejemplo de búsqueda de tienda
  - `api_evaluation_report.json` - Reporte de evaluación

- [x] Reporte de evaluación (`data/raw/API_EVALUATION_SUMMARY.md`)

### ✅ Análisis de Datos Disponibles vs. Necesarios

**Datos disponibles desde Open Food Facts:**

- ✅ Información básica: name, barcode, category, brand, description, unit, image_url
- ✅ Huella de carbono: `ecoscore_data.agribalyse.co2_total`
- ✅ Ecoscore: `ecoscore_score` (0-100), `ecoscore_grade` (a-e)
- ✅ Packaging: `packaging_materials_tags`, `packaging_recycling_tags`
- ✅ Certificaciones: `labels_tags` (fair-trade, organic, etc.)
- ✅ Origen: `countries_tags`, `origins` (parcial)

**Datos que HAY QUE GENERAR sintéticamente:**

- ❌ **Precios** - Open Food Facts NO tiene precios
- ❌ Disponibilidad por tienda
- ❌ Stock
- ❌ Datos de contacto de tiendas (teléfono, web)
- ⚠️ Origen local (pocos productos chilenos, difícil determinar con certeza)

---

## 3. Decisiones de Diseño Importantes

### Flujo de Datos (CRÍTICO)

```
1. APIs → Transformar/Normalizar → Guardar en BD (datos crudos)
2. Calcular Scores → Leer desde BD → Calcular → Guardar scores en BD
```

**NO calcular scores directamente desde APIs.** El flujo correcto es:

- Cargar datos de APIs → `product_sustainability_data` (datos crudos)
- Generar precios sintéticos → `product_stores`
- Calcular scores → Leer desde BD → `sustainability_scores` (scores calculados)

### Sistema de Scoring

**Score Económico (0-100):**

- Normalizar precio por categoría
- Más barato = 100, más caro = 0
- **Requiere:** Precios generados sintéticamente

**Score Ambiental (0-100):**

- Prioridad 1: Usar `ecoscore_score` de Open Food Facts (si existe)
- Prioridad 2: Calcular desde `co2_total` de Open Food Facts
- Prioridad 3: Usar Carbon Interface API (opcional, API key disponible)
- Ajustes por packaging (plástico penaliza, reciclable bonifica)

**Score Social (0-100):**

- Fair Trade: +20 puntos (desde `labels_tags`)
- Orgánico: +15 puntos (desde `labels_tags`)
- Producto local (Chile): +15 puntos (desde `countries_tags`, con incertidumbre)
- Base: 50 puntos

**Score Total:**

- Promedio ponderado: Económico 30% + Ambiental 40% + Social 30%

### APIs Seleccionadas

- **Principal:** Open Food Facts (sin API key, datos completos)
- **Secundaria:** OpenStreetMap Nominatim (geolocalización, sin API key)
- **Opcional:** Carbon Interface (API key: `4MNdhI6royqdd5Ah1F2Fg`)

---

## 4. Estado Actual - Tablas en PostgreSQL

✅ **Tablas creadas y verificadas:**

- `products`
- `stores`
- `product_stores`
- `product_sustainability_data` ← Datos crudos de APIs
- `sustainability_scores` ← Solo scores calculados
- `shopping_lists`
- `list_items`

**Estructura de `product_sustainability_data`:**

- `carbon_footprint` - CO2 de Open Food Facts
- `ecoscore_score`, `ecoscore_grade` - Scores de Open Food Facts
- `packaging_type`, `packaging_materials`, `packaging_recyclable`
- `origin_country`, `countries_tags`
- `is_fair_trade`, `is_organic` - Flags detectados
- `labels_tags` - Tags originales
- `data_source` - Fuente de datos

**Estructura de `sustainability_scores`:**

- `economic_score`, `environmental_score`, `social_score` - Scores calculados
- `total_score` - Promedio ponderado (GENERATED)
- `is_local` - Calculado
- `calculated_at`, `updated_at`

---

## 5. Próximos Pasos - Tareas Pendientes

### ⏭️ Tarea 8-10: Crear Script de Carga de Datos

**Objetivo:** Crear script Python que:

1. Descargue productos de Open Food Facts (50-100 productos)
2. Extraiga y transforme datos necesarios
3. Genere datos sintéticos (precios, tiendas, disponibilidad)
4. Inserte todo en PostgreSQL

**Archivo a crear:** `scripts/load_sample_data.py`

**Funcionalidades requeridas:**

1. **Descargar productos de Open Food Facts:**

   - Usar códigos de barras o búsqueda por categorías
   - Guardar en `data/raw/` como respaldo
   - Extraer campos necesarios para `products` y `product_sustainability_data`

2. **Insertar en tabla `products`:**

   - `name` ← `product_name`
   - `barcode` ← `code`
   - `category` ← `categories` (primera categoría)
   - `brand` ← `brands`
   - `description` ← `ingredients_text` o `product_name`
   - `unit` ← `quantity` (procesar: "400 g" → "g")
   - `image_url` ← `image_url` o `image_front_url`

3. **Insertar en tabla `product_sustainability_data`:**

   - `carbon_footprint` ← `ecoscore_data.agribalyse.co2_total`
   - `ecoscore_score` ← `ecoscore_score`
   - `ecoscore_grade` ← `ecoscore_grade`
   - `packaging_type` ← Procesar `packaging_materials_tags` (plástico/vidrio/cartón/metal)
   - `packaging_materials` ← Guardar tags originales como JSON o texto
   - `packaging_recyclable` ← Verificar `packaging_recycling_tags`
   - `origin_country` ← Procesar `countries_tags` o `origins`
   - `countries_tags` ← Guardar como JSON o texto
   - `is_fair_trade` ← Buscar "fair" o "trade" en `labels_tags`
   - `is_organic` ← Buscar "organic" o "bio" en `labels_tags`
   - `labels_tags` ← Guardar tags originales

4. **Ecoscore Grade Handling:** Modified `load_sample_data.py` to handle cases where `ecoscore_grade` value from the CSV is longer than expected.

   - Logs the problematic value and sets it to `None` to prevent database insertion errors.

5. **Generar datos sintéticos de tiendas:**

   - Crear 3-5 tiendas de ejemplo (Jumbo, Lider, Tottus, etc.)
   - Usar OpenStreetMap para obtener coordenadas reales
   - Insertar en tabla `stores`

6. **Generar precios sintéticos:**

   - Por cada producto, generar precios en diferentes tiendas
   - Rangos realistas por categoría:
     - Lácteos: $2,000 - $5,000 CLP
     - Snacks: $1,500 - $4,000 CLP
     - Bebidas: $1,000 - $3,500 CLP
     - Frutas/Vegetales: $500 - $2,500 CLP
     - Carne: $5,000 - $15,000 CLP
   - Insertar en tabla `product_stores`

7. **Generar disponibilidad:**
   - Mayoría TRUE, algunos FALSE aleatoriamente
   - Stock aleatorio (opcional)

**Consideraciones:**

- Usar `psycopg2` para conexión a PostgreSQL
- Leer `DATABASE_URL` desde `.env`
- Manejar errores y validaciones
- Logging de progreso
- Transacciones para rollback en caso de error

---

## 6. Archivos Importantes del Repositorio

### Esquema y Diseño

- `sql/schema.sql` - Esquema completo de la base de datos
- `sql/DATABASE_DESIGN.md` - Documentación del diseño
- `sql/reset_database.sql` - Script para eliminar y recrear tablas
- `sql/migrate_alter_tables.sql` - Script de migración (no usado)

### Configuración

- `requirements.txt` - Dependencias Python
- `scripts/config.py` - Configuración (API keys, URLs)
- `.env.example` - Plantilla de variables de entorno
- `.gitignore` - Archivos ignorados

### Datos y Muestras

- `data/raw/open_food_facts_product_*.json` - Productos de ejemplo
- `data/raw/openstreetmap_search_*.json` - Búsquedas de tiendas
- `data/raw/api_evaluation_report.json` - Reporte de evaluación
- `data/raw/API_EVALUATION_SUMMARY.md` - Resumen de evaluación

### Scripts Existentes (NO usar directamente, solo como referencia)

- `scripts/test_apis.py` - Script de prueba de APIs (ya ejecutado)
- `scripts/download_sample_products.py` - Descarga de productos (ya ejecutado)
- `scripts/calculate_sustainability_scores.py` - **NO usar** - Calcula desde APIs directamente, debe modificarse para leer desde BD

### Documentación

- `README_LiquiVerde.md` - Requerimientos completos del proyecto
- `README_PLANIFICACION.md` - Planificación detallada de todas las fases
- `SUSTAINABILITY_SCORES.md` - Documentación del sistema de scoring
- `README.md` - Instrucciones básicas del repositorio

---

## 7. Variables de Entorno Necesarias

Crear archivo `.env` (basado en `.env.example`):

```env
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/liquiverde_db
CARBON_INTERFACE_API_KEY=4MNdhI6royqdd5Ah1F2Fg
ENVIRONMENT=development
```

---

## 8. Notas Importantes

### ⚠️ Decisiones Críticas

1. **NO calcular scores desde APIs directamente** - Siempre leer desde BD
2. **Precios se generan sintéticamente** - Open Food Facts no tiene precios
3. **Separación de datos crudos y calculados** - Dos tablas distintas
4. **Pocos productos chilenos** - `is_local` tendrá incertidumbre

### 📝 Scripts que NO Deben Usarse Directamente

- `scripts/calculate_sustainability_scores.py` - Calcula desde APIs, debe modificarse para leer desde BD

### ✅ Scripts que Pueden Usarse como Referencia

- `scripts/test_apis.py` - Ejemplos de cómo llamar a las APIs
- `scripts/download_sample_products.py` - Ejemplos de descarga de productos

---

## 9. Próxima Tarea Detallada

### Crear: `scripts/load_sample_data.py`

**Estructura sugerida:**

```python
# 1. Configuración y conexión a BD
# 2. Función: descargar_productos_open_food_facts()
# 3. Función: extraer_datos_producto(producto_json)
# 4. Función: insertar_producto(conn, datos_producto)
# 5. Función: insertar_sustainability_data(conn, product_id, datos_sustainability)
# 6. Función: generar_tiendas(conn) - 3-5 tiendas con OpenStreetMap
# 7. Función: generar_precios(conn) - Precios sintéticos por categoría
# 8. Función: generar_disponibilidad(conn)
# 9. Función: main() - Orquestar todo el proceso
```

**Flujo:**

1. Conectar a PostgreSQL
2. Descargar 50-100 productos de Open Food Facts
3. Para cada producto:
   - Insertar en `products`
   - Extraer datos de sostenibilidad
   - Insertar en `product_sustainability_data`
4. Generar tiendas (usar OpenStreetMap para coordenadas)
5. Generar precios sintéticos por producto y tienda
6. Insertar en `product_stores`
7. Validar integridad de datos

**Después de poblar datos:**

- Crear script separado para calcular scores (leer desde BD, calcular, guardar en `sustainability_scores`)

---

## 10. Referencias Rápidas

- **Planificación completa:** `README_PLANIFICACION.md` (Fase 1, Tareas 8-13)
- **Requerimientos del proyecto:** `README_LiquiVerde.md`
- **Sistema de scoring:** `SUSTAINABILITY_SCORES.md`
- **Diseño de BD:** `sql/DATABASE_DESIGN.md`
- **Evaluación de APIs:** `data/raw/API_EVALUATION_SUMMARY.md`

---

**Última actualización:** 2025-12-03  
**Estado:** Listo para crear script de carga de datos (Tareas 8-10)

### Recent Changes and Execution

1. **Use Database Values:** Updated the `calculate_sustainability_scores.py` to ensure that all environmental scores use `carbon_footprint` values directly from the `product_sustainability_data` table instead of hardcoded defaults.

2. **Score Validation:** Implemented validation to ensure that all calculated scores (economic, environmental, social) respect database constraints (0-100 range).

3. **Successful Execution:** Ran `calculate_all_scores`, processing 17,731 products. All scores were successfully calculated and inserted into the database, as confirmed by logs and validation against database constraints.
