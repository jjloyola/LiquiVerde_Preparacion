-- 0) Extensiones
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Wrapper IMMUTABLE para poder usar unaccent en índices y columnas generadas
CREATE OR REPLACE FUNCTION immutable_unaccent(text)
RETURNS text
LANGUAGE sql
IMMUTABLE
AS $func$
  SELECT public.unaccent($1);
$func$;




-- Índice trigram solo para nombre
CREATE INDEX idx_products_name_trgm
ON public.products
USING GIN (immutable_unaccent(lower(product_name)) gin_trgm_ops);



