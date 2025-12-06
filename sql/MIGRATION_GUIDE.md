# Guía de Migración - Separación de Tablas de Sostenibilidad

## Situación Actual

Tienes la tabla `sustainability_scores` que mezcla datos crudos y scores calculados. Necesitamos separarla en dos tablas:

1. **`product_sustainability_data`** - Datos crudos de APIs
2. **`sustainability_scores`** - Solo scores calculados

## Opciones de Migración

### Opción 1: Eliminar y Recrear (Recomendado si NO tienes datos importantes)

**Cuándo usar:** Si acabas de crear las tablas y no has insertado datos importantes, o si puedes perder los datos actuales.

**Pasos:**

1. Abre DBeaver y conéctate a tu base de datos
2. Abre el archivo `sql/migrate_to_two_tables.sql`
3. Ejecuta el script completo (Ctrl+Enter o botón Execute)
4. Luego ejecuta el archivo `sql/schema.sql` completo para recrear todas las tablas con el nuevo esquema

**Ventajas:**
- Más simple y rápido
- Asegura que el esquema esté 100% correcto
- Sin riesgo de inconsistencias

**Desventajas:**
- Pierdes todos los datos existentes

---

### Opción 2: Migración con ALTER TABLE (Si TIENES datos que mantener)

**Cuándo usar:** Si ya tienes datos en `sustainability_scores` que quieres conservar.

**Pasos:**

1. Abre DBeaver y conéctate a tu base de datos
2. Abre el archivo `sql/migrate_alter_tables.sql`
3. Ejecuta el script paso a paso:
   - Primero ejecuta la creación de `product_sustainability_data`
   - Luego la migración de datos
   - Después las modificaciones a `sustainability_scores`
   - Finalmente los índices y comentarios

**Ventajas:**
- Conserva los datos existentes
- Migración gradual

**Desventajas:**
- Más complejo
- Requiere verificar que los datos se migraron correctamente

---

## Verificación Post-Migración

Después de cualquiera de las dos opciones, verifica que:

```sql
-- Verificar que product_sustainability_data existe
SELECT COUNT(*) FROM product_sustainability_data;

-- Verificar que sustainability_scores tiene la estructura correcta
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'sustainability_scores'
ORDER BY ordinal_position;

-- Verificar que total_score usa promedio ponderado
SELECT 
    economic_score,
    environmental_score,
    social_score,
    total_score,
    (economic_score * 0.3 + environmental_score * 0.4 + social_score * 0.3) as calculated_total
FROM sustainability_scores
LIMIT 5;
```

---

## Recomendación

Si estás en fase de desarrollo y no tienes datos de producción:
- **Usa la Opción 1** (eliminar y recrear)

Si ya tienes datos importantes:
- **Usa la Opción 2** (migración con ALTER TABLE)

---

## Notas Importantes

- **Backup:** Siempre haz un backup antes de migrar:
  ```sql
  -- En DBeaver: Click derecho en la base de datos → Backup
  ```

- **Transacciones:** Los scripts están diseñados para ejecutarse en transacciones, pero verifica que todo esté correcto antes de hacer COMMIT.

- **Dependencias:** Asegúrate de que no haya foreign keys bloqueando las operaciones.

