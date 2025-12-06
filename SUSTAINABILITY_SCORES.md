# Sistema de Scoring de Sostenibilidad - LiquiVerde

## Descripción

Este documento explica cómo se calculan los scores de sostenibilidad para los productos en LiquiVerde.

## Scores Implementados

### 1. Score Económico (0-100)

**Objetivo:** Evaluar el precio del producto en relación a otros de su categoría.

**Cálculo:**

- Se normaliza el precio por unidad dentro de la categoría
- El producto más barato → 100 puntos
- El producto más caro → 0 puntos
- Fórmula: `100 - ((precio - precio_min) / (precio_max - precio_min)) * 100`

**Ejemplo:**

- Producto A: $4,000 CLP → Score: 100
- Producto B: $5,000 CLP → Score: 50
- Producto C: $6,000 CLP → Score: 0

---

### 2. Score Ambiental (0-100)

**Objetivo:** Evaluar el impacto ambiental del producto.

**Fuentes de datos:**

1. **Open Food Facts** (prioridad):

   - `ecoscore_score` - Score ambiental calculado por Open Food Facts
   - `co2_total` - Huella de carbono total (kg CO2e)
   - `packaging_materials_tags` - Materiales de empaque

2. **Carbon Interface API** (opcional):

   - Estimación de huella de carbono más precisa
   - Requiere API key

3. **Estimación por categoría** (fallback):
   - Valores de CO2 estimados por tipo de producto

**Cálculo:**

- Si existe `ecoscore_score` → se usa directamente
- Si no, se calcula basado en:
  - Huella de carbono: menos CO2 = mayor score
  - Packaging: penalización por plástico, bonificación por reciclable
  - Fórmula base: `100 - (co2_total / 10) * 100`

**Ajustes por packaging:**

- Plástico: -10 puntos
- Reciclable/Vidrio: +5 puntos

**Valores de CO2 por categoría (kg CO2e/kg producto):**

- Carne: 27.0
- Lácteos: 3.2
- Bebidas: 0.5
- Snacks: 2.5
- Frutas: 0.4
- Vegetales: 0.3
- Pan: 1.2
- Cereales: 1.5

---

### 3. Score Social (0-100)

**Objetivo:** Evaluar el impacto social y ético del producto.

**Factores considerados:**

1. **Certificaciones:**

   - Fair Trade: +20 puntos
   - Orgánico/Bio: +15 puntos

2. **Origen:**
   - Producto local (Chile): +15 puntos
   - Ingredientes de origen chileno: +10 puntos

**Cálculo:**

- Base: 50 puntos
- Se suman bonificaciones según certificaciones y origen
- Rango final: 0-100

**Ejemplo:**

- Producto sin certificaciones, no local: 50 puntos
- Producto Fair Trade + Orgánico + Local: 50 + 20 + 15 + 15 = 100 puntos

---

### 4. Score Total (0-100)

**Cálculo:**
Promedio ponderado de los 3 scores:

```
Total = (Económico × 0.3) + (Ambiental × 0.4) + (Social × 0.3)
```

**Pesos:**

- Económico: 30%
- Ambiental: 40% (mayor peso por ser más importante)
- Social: 30%

---

## Integración con APIs

### Open Food Facts

**Datos utilizados:**

- `ecoscore_score` - Score ambiental
- `ecoscore_data.agribalyse.co2_total` - Huella de carbono
- `packaging_materials_tags` - Materiales de empaque
- `labels_tags` - Certificaciones y etiquetas
- `countries_tags` - País de origen

**Ventajas:**

- Datos gratuitos y accesibles
- No requiere API key
- Información completa para la mayoría de productos

### Carbon Interface API

**Uso:**

- Opcional, para obtener estimaciones más precisas de huella de carbono
- Requiere API key (configurada en `.env` o `config.py`)

**Configuración:**

```python
CARBON_INTERFACE_API_KEY = "tu_api_key"
```

**Nota:** Actualmente el script usa Open Food Facts como fuente principal, pero puede integrarse Carbon Interface para productos sin datos de CO2.

---

## Completado de Datos Faltantes

Para garantizar que todos los productos tengan la información necesaria para calcular los scores de sostenibilidad (incluso cuando los datos del CSV o API están incompletos), se implementa la función `complete_sustainability_data()` que genera datos sintéticos basándose en la categoría del producto.

### Razonamiento

Muchos productos en Open Food Facts tienen información incompleta, especialmente:
- `ecoscore_score` o `ecoscore_grade` faltantes
- `carbon_footprint` no disponible
- `packaging_materials_tags` vacío
- `countries_tags` sin especificar

Para llegar al MVP y permitir el cálculo de scores para todos los productos, se completa la información faltante con valores sintéticos razonables basados en:
1. La categoría del producto
2. Valores promedio por tipo de producto
3. Distribuciones realistas (ej: 70% productos locales de Chile)

### Campos Completados

#### 1. `ecoscore_score` (0-100)

**Prioridad de cálculo:**
1. Si existe `carbon_footprint` → calcular desde ahí: `100 - (carbon_footprint / 10) * 100`
2. Si no, estimar por categoría usando valores de CO2 promedio
3. Si no hay categoría, usar valor por defecto (2.0 kg CO2e)

**Fórmula desde CO2:**
```
ecoscore = max(0, min(100, 100 - (co2_kg / 10) * 100))
```

#### 2. `ecoscore_grade` (a-e)

Se deriva automáticamente del `ecoscore_score`:
- **a**: ≥ 80 puntos
- **b**: ≥ 60 puntos
- **c**: ≥ 40 puntos
- **d**: ≥ 20 puntos
- **e**: < 20 puntos

#### 3. `carbon_footprint` (kg CO2e)

**Prioridad:**
1. Si existe `ecoscore_score` → calcular inverso: `(100 - ecoscore) / 10`
2. Si no, usar valor por categoría de `CO2_BY_CATEGORY`
3. Rango válido: 0.1 - 30.0 kg CO2e

**Valores de CO2 por categoría (kg CO2e/kg producto):**

| Categoría | CO2 Estimado |
|-----------|--------------|
| Carne | 27.0 |
| Lácteos | 3.2 |
| Bebidas | 0.5 |
| Snacks | 2.5 |
| Frutas | 0.4 |
| Vegetales | 0.3 |
| Pan | 1.2 |
| Cereales | 1.5 |
| Chocolate | 2.0 |
| Spreads | 1.8 |
| Default | 2.0 |

#### 4. `packaging_materials_tags`

Si falta, se asigna según la categoría del producto:

| Categoría | Packaging por Defecto |
|----------|----------------------|
| Bebidas | `en:glass`, `en:plastic-bottle` |
| Lácteos | `en:plastic`, `en:cardboard` |
| Snacks | `en:plastic`, `en:cardboard` |
| Frutas | `en:cardboard`, `en:plastic-bag` |
| Vegetales | `en:plastic-bag`, `en:cardboard` |
| Carne | `en:plastic`, `en:styrofoam` |
| Pan | `en:plastic-bag`, `en:paper` |
| Cereales | `en:cardboard`, `en:plastic` |
| Chocolate | `en:plastic`, `en:cardboard` |
| Spreads | `en:glass`, `en:plastic` |
| Default | `en:plastic` |

Se selecciona aleatoriamente uno de los materiales sugeridos para la categoría.

#### 5. `countries_tags`

Si falta información de origen:
- **70% probabilidad**: `en:chile` (productos locales)
- **30% probabilidad**: Otros países comunes:
  - `en:france`
  - `en:germany`
  - `en:spain`
  - `en:italy`
  - `en:united-states`
  - `en:argentina`

#### 6. `labels_tags`

Se asegura que el campo existe (puede estar vacío si no hay certificaciones).

### Implementación

La función `complete_sustainability_data()` se llama automáticamente en `extract_sustainability_data()` **antes** de extraer los datos para la base de datos, garantizando que todos los productos tengan información completa.

**Ubicación:** `scripts/load_sample_data.py`

**Flujo:**
```
CSV/API → complete_sustainability_data() → extract_sustainability_data() → Base de datos
```

### Consideraciones para el MVP

- Los datos sintéticos permiten calcular scores para **todos** los productos, incluso con información incompleta
- Los valores están basados en promedios reales por categoría
- La distribución (70% Chile) refleja un mercado local realista
- En producción, se puede mejorar con:
  - Más fuentes de datos
  - Machine learning para estimaciones más precisas
  - Validación manual de productos destacados

---

## Ejemplo de Cálculo

**Producto:** Nutella

**Datos:**

- Precio: $5,000 CLP (en rango $4,000-$6,000)
- Ecoscore: 21/100
- CO2 total: 7.56 kg CO2e
- Packaging: Vidrio
- Origen: Bélgica
- Certificaciones: Ninguna

**Cálculo:**

1. **Económico:** 50.0 (precio medio)
2. **Ambiental:** 21.0 (ecoscore de Open Food Facts)
3. **Social:** 50.0 (sin certificaciones, no local)
4. **Total:** (50 × 0.3) + (21 × 0.4) + (50 × 0.3) = **38.4**

---

## Archivos Relacionados

- `scripts/calculate_sustainability_scores.py` - Script principal de cálculo
- `scripts/load_sample_data.py` - Carga de datos y completado de información faltante
- `scripts/config.py` - Configuración (API keys, etc.)
- `sql/schema.sql` - Tabla `sustainability_scores` en la base de datos

---

## Próximos Pasos

1. ✅ Sistema de cálculo implementado
2. ✅ Integrar en script de carga de datos
3. ✅ Completado de datos faltantes implementado
4. ⏭️ Probar con múltiples productos
5. ⏭️ Ajustar pesos y fórmulas según resultados
6. ⏭️ Mejorar estimaciones con más fuentes de datos
