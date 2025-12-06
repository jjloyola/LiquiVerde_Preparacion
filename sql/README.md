# Scripts SQL - LiquiVerde

## Archivos

- `schema.sql` - Esquema completo de la base de datos con todas las tablas, índices y constraints

## Estructura de la Base de Datos

### Tablas Principales

1. **products** - Catálogo de productos
   - Información básica: nombre, código de barras, categoría, marca, descripción
   - Unidad de medida (kg, litro, unidad, etc.)

2. **stores** - Tiendas
   - Información de ubicación: nombre, dirección, coordenadas (lat/lng)
   - Datos de contacto

3. **product_stores** - Relación productos-tiendas
   - Precio por producto en cada tienda
   - Disponibilidad y stock
   - Relación muchos-a-muchos

4. **sustainability_scores** - Scores de sostenibilidad
   - Score económico (0-100)
   - Score ambiental (0-100)
   - Score social (0-100)
   - Score total (calculado automáticamente)
   - Huella de carbono, tipo de packaging, origen, etc.

5. **shopping_lists** - Listas de compras
   - Nombre de la lista
   - Presupuesto máximo

6. **list_items** - Items en listas
   - Productos agregados a cada lista
   - Cantidad y prioridad

## Relaciones

- `products` 1:N `product_stores`
- `stores` 1:N `product_stores`
- `products` 1:1 `sustainability_scores`
- `shopping_lists` 1:N `list_items`
- `products` 1:N `list_items`

## Uso

Para crear todas las tablas:

```bash
psql -U usuario -d liquiverde_db -f sql/schema.sql
```

O desde Python usando psycopg2 (ver scripts en `scripts/`).

