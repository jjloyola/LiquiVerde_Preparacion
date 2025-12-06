# Diseño de Base de Datos - LiquiVerde

## Diagrama de Relaciones

```
┌─────────────┐         ┌──────────────────┐         ┌─────────┐
│  products   │────────<│  product_stores  │>────────│ stores  │
│             │   1:N   │                  │   N:1   │         │
└──────┬──────┘         └──────────────────┘         └─────────┘
       │
       │ 1:1
       │
       ▼
┌──────────────────────┐
│ sustainability_scores│
└──────────────────────┘

┌──────────────────┐         ┌──────────────┐         ┌─────────────┐
│ shopping_lists   │────────<│  list_items  │>────────│  products   │
│                  │   1:N   │              │   N:1   │             │
└──────────────────┘         └──────────────┘         └─────────────┘
```

## Descripción de Tablas

### 1. products

**Propósito:** Catálogo central de productos

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `name` (VARCHAR) - Nombre del producto
- `barcode` (VARCHAR, UNIQUE) - Código de barras (puede ser NULL)
- `category` (VARCHAR) - Categoría del producto (ej: "Alimentos", "Bebidas")
- `brand` (VARCHAR) - Marca del producto
- `unit` (VARCHAR) - Unidad de medida (kg, litro, unidad, etc.)

**Relaciones:**

- 1:N con `product_stores` (un producto puede estar en múltiples tiendas)
- 1:1 con `sustainability_scores` (cada producto tiene un score de sostenibilidad)
- 1:N con `list_items` (un producto puede estar en múltiples listas)

---

### 2. stores

**Propósito:** Información de tiendas físicas y online

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `name` (VARCHAR) - Nombre de la tienda
- `address` (TEXT) - Dirección completa
- `latitude`, `longitude` (DECIMAL) - Coordenadas geográficas (para mapas)
- `city`, `country` (VARCHAR) - Ubicación

**Relaciones:**

- 1:N con `product_stores` (una tienda puede tener múltiples productos)

---

### 3. product_stores

**Propósito:** Relación muchos-a-muchos entre productos y tiendas con información de precio y disponibilidad

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `product_id` (INTEGER, FK → products) - Producto
- `store_id` (INTEGER, FK → stores) - Tienda
- `price` (DECIMAL) - Precio del producto en esta tienda
- `currency` (VARCHAR) - Moneda (default: CLP)
- `availability` (BOOLEAN) - Si está disponible
- `stock_quantity` (INTEGER) - Cantidad en stock

**Constraints:**

- `UNIQUE(product_id, store_id)` - Un producto solo puede aparecer una vez por tienda

**Relaciones:**

- N:1 con `products`
- N:1 con `stores`

---

### 4. sustainability_scores

**Propósito:** Scores de sostenibilidad por producto (económico, ambiental, social)

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `product_id` (INTEGER, FK → products, UNIQUE) - Producto (relación 1:1)
- `economic_score` (DECIMAL 0-100) - Score económico (precio, relación precio/calidad)
- `environmental_score` (DECIMAL 0-100) - Score ambiental (huella de carbono, packaging)
- `social_score` (DECIMAL 0-100) - Score social (comercio justo, producción local)
- `total_score` (DECIMAL, GENERATED) - Promedio de los 3 scores (calculado automáticamente)
- `carbon_footprint` (DECIMAL) - Huella de carbono en kg CO2 equivalente
- `packaging_type` (VARCHAR) - Tipo de empaque
- `is_fair_trade`, `is_organic`, `is_local` (BOOLEAN) - Flags de sostenibilidad

**Relaciones:**

- 1:1 con `products` (cada producto tiene un único score)

**Nota:** El `total_score` se calcula automáticamente como el promedio de los 3 scores.

---

### 5. shopping_lists

**Propósito:** Listas de compras creadas por usuarios

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `name` (VARCHAR) - Nombre de la lista
- `budget_max` (DECIMAL) - Presupuesto máximo para la lista
- `currency` (VARCHAR) - Moneda (default: CLP)

**Relaciones:**

- 1:N con `list_items` (una lista tiene múltiples items)

---

### 6. list_items

**Propósito:** Productos agregados a las listas de compras

**Campos clave:**

- `id` (SERIAL, PK) - Identificador único
- `list_id` (INTEGER, FK → shopping_lists) - Lista a la que pertenece
- `product_id` (INTEGER, FK → products) - Producto agregado
- `quantity` (DECIMAL) - Cantidad deseada
- `priority` (INTEGER 1-10) - Prioridad (1=baja, 10=alta)

**Constraints:**

- `UNIQUE(list_id, product_id)` - Un producto solo puede aparecer una vez por lista

**Relaciones:**

- N:1 con `shopping_lists`
- N:1 con `products`

---

## Consideraciones de Diseño

### Índices

Se han creado índices en:

- `products.barcode` - Para búsquedas rápidas por código de barras
- `products.category` - Para filtros por categoría
- `product_stores.price` - Para ordenamiento y comparación de precios
- `sustainability_scores.total_score` - Para ordenamiento por sostenibilidad

### Constraints

- Foreign keys con `ON DELETE CASCADE` para mantener integridad referencial
- Checks en scores (0-100) y prioridad (1-10)
- UNIQUE constraints en relaciones muchos-a-muchos

### Campos Calculados

- `sustainability_scores.total_score` - Calculado automáticamente como promedio

### Timestamps

- Todas las tablas tienen `created_at` y/o `updated_at` para auditoría

---

## Casos de Uso Soportados

1. **Búsqueda de productos** - Por nombre, categoría, código de barras
2. **Comparación de precios** - Entre diferentes tiendas
3. **Optimización de listas** - Basada en precio, disponibilidad y sostenibilidad
4. **Scoring de sostenibilidad** - Cálculo multiobjetivo (económico, ambiental, social)
5. **Gestión de listas** - Crear, agregar productos, establecer prioridades
