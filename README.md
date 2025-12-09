# LiquiVerde - Preparación (Base de Datos)

Este repositorio contiene la preparación de la base de datos y dataset de ejemplo para el proyecto LiquiVerde, una aplicación web para asistencia inteligente de compras que ayuda a los usuarios a ahorrar dinero, reducir su impacto ambiental y tomar mejores decisiones de compra mediante análisis inteligente.

## 📋 Tabla de Contenidos

- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Ejecución Local](#-ejecución-local)
- [Sistema de Scoring de Sostenibilidad](#-sistema-de-scoring-de-sostenibilidad)
- [Algoritmos Implementados](#-algoritmos-implementados)
- [Uso de IA](#-uso-de-ia)

## 🏗️ Estructura del Proyecto

```
LiquiVerde_Preparacion/
├── apps/                    # Aplicaciones del sistema
│   └── product/            # Servicios de productos
├── scripts/                # Scripts Python para carga de datos
│   ├── load_sample_data.py              # Carga datos desde CSV/API
│   ├── calculate_sustainability_scores.py  # Calcula scores de sostenibilidad
│   ├── download_sample_products.py      # Descarga productos de muestra
│   ├── test_apis.py                      # Pruebas de APIs
│   └── config.py                         # Configuración
├── sql/                    # Scripts SQL y migraciones
│   ├── schema.sql          # Esquema de base de datos
│   ├── reset_database.sql  # Reset de base de datos
│   └── search_indexes.sql # Índices de búsqueda
├── data/
│   ├── raw/                # Datos crudos de APIs
│   └── processed/          # Datos procesados y listos para insertar
├── domains/                # Dominios y entidades del negocio
├── infrastructures/        # Infraestructura (BD, repositorios)
├── resources/              # Recursos y DTOs
├── dependencies/           # Inyección de dependencias
├── documentation/          # Documentación adicional
├── venv/                   # Entorno virtual de Python
├── requirements.txt        # Dependencias del proyecto
└── main.py                 # Punto de entrada principal
```

## 🚀 Instalación

### Prerrequisitos

- Python 3.8 o superior
- PostgreSQL 12 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar el repositorio** (si aplica):

```bash
git clone <url-del-repositorio>
cd LiquiVerde_Preparacion
```

2. **Activar el entorno virtual**:

En macOS/Linux:

```bash
source venv/bin/activate
```

En Windows:

```bash
venv\Scripts\activate
```

3. **Instalar dependencias**:

```bash
pip install -r requirements.txt
```

4. **Configurar la base de datos**:
   - Crear una base de datos PostgreSQL llamada `liquiverde_db`
   - Ejecutar el esquema SQL:

```bash
psql -U usuario -d liquiverde_db -f sql/schema.sql
```

## ⚙️ Configuración

### Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
# Base de datos PostgreSQL
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/liquiverde_db

# Carbon Interface API (opcional)
CARBON_INTERFACE_API_KEY=tu_api_key_aqui
```

### Configuración de APIs

El proyecto utiliza las siguientes APIs:

#### Open Food Facts

- **URL**: `https://world.openfoodfacts.org/api/v0`
- **API Key**: No requerida (gratuita)
- **Uso**: Obtener información de productos, scores ambientales, huella de carbono, materiales de empaque y certificaciones
- **Proceso de limpiado de información**: Se tuvieron que aplicar varios algoritmos para limpiar y mejorar la calidad de los datos. Por ejemplo, se aplicó un algoritmo para filtrar sólo productos en español, se aplicó un modelo de IA para añadir y normalizar las Categorías, y se aplicaron otros métodos para llenar información faltante con datos sintéticos (descrito más adelante).

## 🏃 Ejecución Local

### 1. Cargar Datos de Muestra

Para cargar productos desde CSV o APIs:

```bash
python scripts/load_sample_data.py
```

Este script:

- Lee productos desde `data/raw/spanish_products.csv` o descarga desde Open Food Facts
- Completa datos faltantes de sostenibilidad con valores sintéticos basados en categorías
- Inserta productos, tiendas y relaciones en la base de datos

### 2. Calcular Scores de Sostenibilidad

Para calcular los scores de sostenibilidad para todos los productos:

```bash
python main.py
```

O directamente:

```bash
python scripts/calculate_sustainability_scores.py
```

### 3. Resetear Base de Datos

Para resetear la base de datos y empezar desde cero:

```bash
psql -U usuario -d liquiverde_db -f sql/reset_database.sql
```

### Desactivar el Entorno Virtual

Cuando termines de trabajar:

```bash
deactivate
```

## 📊 Sistema de Scoring de Sostenibilidad

El sistema calcula cuatro scores de sostenibilidad para cada producto:

### 1. Score Económico (0-100)

**Objetivo**: Evaluar el precio del producto en relación a otros de su categoría.

**Cálculo**:

- Normaliza el precio por unidad dentro de la categoría
- El producto más barato → 100 puntos
- El producto más caro → 0 puntos
- Fórmula: `100 - ((precio - precio_min) / (precio_max - precio_min)) * 100`

### 2. Score Ambiental (0-100)

**Objetivo**: Evaluar el impacto ambiental del producto.

**Fuentes de datos**:

1. **Open Food Facts** (prioridad): `ecoscore_score`, `co2_total`, `packaging_materials_tags`
2. **Estimación por categoría** (fallback): Valores de CO2 estimados por tipo de producto

**Cálculo**:

- Si existe `ecoscore_score` → se usa directamente
- Si no, se calcula basado en huella de carbono: `100 - (co2_total / 10) * 100`
- Ajustes por packaging: Plástico (-10 puntos), Reciclable/Vidrio (+5 puntos)

**Valores de CO2 por categoría** (kg CO2e/kg producto):

- Carne: 27.0 | Lácteos: 3.2 | Bebidas: 0.5 | Snacks: 2.5
- Frutas: 0.4 | Vegetales: 0.3 | Pan: 1.2 | Cereales: 1.5

### 3. Score Social (0-100)

**Objetivo**: Evaluar el impacto social y ético del producto.

**Factores**:

- Certificaciones: Fair Trade (+20 puntos), Orgánico/Bio (+15 puntos)
- Origen: Producto local Chile (+15 puntos), Ingredientes chilenos (+10 puntos)
- Base: 50 puntos, se suman bonificaciones según certificaciones y origen

**Notas**
-En su mayoría datos sintéticos.

### 4. Score Total (0-100)

**Cálculo**: Promedio ponderado de los 3 scores:

```
Total = (Económico × 0.3) + (Ambiental × 0.4) + (Social × 0.3)
```

**Pesos**:

- Económico: 30%
- Ambiental: 40% (mayor peso por ser más importante)
- Social: 30%

### Completado de Datos Faltantes

Para garantizar que todos los productos tengan información completa, el sistema completa automáticamente datos faltantes con valores sintéticos basados en:

- La categoría del producto
- Valores promedio por tipo de producto
- Distribuciones realistas (ej: 70% productos locales de Chile)

Los campos completados incluyen: `ecoscore_score`, `ecoscore_grade`, `carbon_footprint`, `packaging_materials_tags`, `countries_tags`, y `labels_tags`.

## 🔬 Algoritmos Implementados

### 1. Cálculo de Scores de Sostenibilidad

**Ubicación**: `scripts/calculate_sustainability_scores.py`

**Objetivo**: Calcular scores económicos, ambientales, sociales y total para todos los productos.

**Algoritmo**:

1. Obtener todos los productos con datos de sostenibilidad
2. Agrupar precios por categoría para normalización
3. Para cada producto:
   - Calcular score económico (normalización de precio por categoría)
   - Calcular score ambiental (ecoscore o estimación desde CO2)
   - Calcular score social (certificaciones y origen)
   - Calcular score total (promedio ponderado)
4. Actualizar scores en la base de datos

**Complejidad**: O(n × m) donde n es el número de productos y m es el promedio de productos por categoría

### 2. Carga y Procesamiento de Datos

**Ubicación**: `scripts/load_sample_data.py`

**Objetivo**: Cargar productos desde CSV o APIs y completar información faltante.

**Algoritmo**:

1. Leer datos desde CSV o descargar desde Open Food Facts
2. Para cada producto:
   - Extraer información básica (nombre, categoría, código de barras)
   - Completar datos de sostenibilidad faltantes con valores sintéticos
   - Extraer datos de sostenibilidad completos
3. Insertar productos, tiendas y relaciones en la base de datos
4. Generar precios aleatorios por tienda según rangos de categoría

**Características**:

- Completado inteligente de datos faltantes basado en categorías
- Distribución realista de orígenes (70% Chile)
- Generación de precios realistas por categoría

### 3. Normalización de Precios por Categoría

**Ubicación**: `scripts/calculate_sustainability_scores.py` (función `calculate_economic_score`)

**Objetivo**: Normalizar precios dentro de cada categoría para comparación justa.

**Algoritmo**:

1. Agrupar todos los precios por categoría
2. Calcular precio mínimo y máximo por categoría
3. Normalizar precio del producto: `(precio - min) / (max - min)`
4. Convertir a score 0-100: `100 - (normalizado × 100)`

**Complejidad**: O(n) donde n es el número de productos en la categoría

## 🤖 Uso de IA

Este proyecto ha recibido asistencia de IA para su desarrollo. Durante el desarrollo se utilizó asistencia de IA principalmente para consultas sobre mejores prácticas y patrones de desarrollo, sugerencias de estructura y organización de código, y revisión y optimización de implementaciones. Además en esta fase se usó la IA para sugerir datos sintéticos y ecuaciones realistas para cálculos de scores.

### Herramientas Utilizadas

- **Cursor AI**: Editor con asistencia de IA para desarrollo. Se utilizó para consultas sobre arquitectura y mejores prácticas durante el desarrollo del proyecto.

---

## 📝 Notas Adicionales

- El proyecto asume que PostgreSQL está instalado y configurado
- Los datos sintéticos permiten calcular scores para todos los productos, incluso con información incompleta
- Los valores de CO2 y packaging están basados en promedios reales por categoría
- Para más detalles sobre el sistema de scoring, ver [SUSTAINABILITY_SCORES.md](./SUSTAINABILITY_SCORES.md)
