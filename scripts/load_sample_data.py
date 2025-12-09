"""
Script para cargar datos de muestra en PostgreSQL
Fase 1 - Tareas 8-10: Carga de datos de Open Food Facts y generación de datos sintéticos
"""

import requests
import json
import csv
import sys
import time
import random
import psycopg2
from psycopg2.extras import execute_values
from psycopg2 import sql
from pathlib import Path
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
import logging

from scripts.config import (
    DATABASE_URL,
    NOMINATIM_URL,
    NOMINATIM_USER_AGENT
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

csv.field_size_limit(15 * 1024 * 1024)  

BASE_DIR = Path(__file__).parent.parent
DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

# Categorías para búsqueda de productos
CATEGORIES = [
    "beverages",
    "snacks",
    "dairy",
    "fruits",
    "vegetables",
    "meat",
    "bread",
    "cereals",
    "chocolate",
    "spreads"
]

# Rangos de precios por categoría (en CLP)
PRICE_RANGES = {
    "dairy": (1000, 3000),
    "snacks": (1500, 4000),
    "beverages": (1000, 3500),
    "fruits": (500, 2500),
    "vegetables": (500, 2500),
    "meat": (5000, 15000),
    "bread": (1000, 3000),
    "cereals": (2000, 6000),
    "chocolate": (1500, 5000),
    "spreads": (2000, 6000),
    "default": (1000, 5000)
}

# Tiendas a crear
STORES_TO_CREATE = [
    {"name": "Jumbo", "city": "Santiago", "address": "Jumbo Las Condes"},
    {"name": "Lider", "city": "Santiago", "address": "Lider Providencia"},
    {"name": "Tottus", "city": "Santiago", "address": "Tottus Ñuñoa"},
    {"name": "Unimarc", "city": "Santiago", "address": "Unimarc Centro"},
    {"name": "Santa Isabel", "city": "Santiago", "address": "Santa Isabel Vitacura"}
]

# Valores de CO2 estimados por categoría (kg CO2e por kg de producto)
CO2_BY_CATEGORY = {
    "meat": 27.0,
    "dairy": 3.2,
    "beverages": 0.5,
    "snacks": 2.5,
    "fruits": 0.4,
    "vegetables": 0.3,
    "bread": 1.2,
    "cereals": 1.5,
    "chocolate": 2.0,
    "spreads": 1.8,
    "default": 2.0
}

# Packaging por defecto según categoría
DEFAULT_PACKAGING = {
    "beverages": ["en:glass", "en:plastic-bottle"],
    "dairy": ["en:plastic", "en:cardboard"],
    "snacks": ["en:plastic", "en:cardboard"],
    "fruits": ["en:cardboard", "en:plastic-bag"],
    "vegetables": ["en:plastic-bag", "en:cardboard"],
    "meat": ["en:plastic", "en:styrofoam"],
    "bread": ["en:plastic-bag", "en:paper"],
    "cereals": ["en:cardboard", "en:plastic"],
    "chocolate": ["en:plastic", "en:cardboard"],
    "spreads": ["en:glass", "en:plastic"],
    "default": ["en:plastic"]
}


def get_db_connection():
    """Obtener conexión a PostgreSQL"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        logger.error(f"Error conectando a la base de datos: {e}")
        raise


def _parse_tags(tags_str: str) -> List[str]:
    """
    Parsear string de tags separados por comas en lista
    
    Args:
        tags_str: String con tags separados por comas
        
    Returns:
        Lista de tags
    """
    if not tags_str:
        return []
    
    # Dividir por comas y limpiar
    tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
    return tags


def download_products_from_open_food_facts(input_filename:str) -> List[Dict]:
    """
    Cargar productos desde el archivo CSV de Open Food Facts
    
    Args:
        num_products: Número de productos a cargar
        
    Returns:
        Lista de productos cargados en formato similar a la API
    """

    
    csv_file = DATA_RAW_DIR / input_filename
    
    if not csv_file.exists():
        logger.error(f"✗ Archivo CSV no encontrado: {csv_file}")
        return []
    
    all_products = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            # Leer el CSV con tab como separador
            reader = csv.DictReader(f, delimiter='\t')
            
            for row_num, row in enumerate(reader, start=2):  # start=2 porque la línea 1 es el header
                
                # Extraer código de barras
                code = row.get('code', '').strip()
                if not code:
                    continue
                
                # Extraer nombre del producto (intentar varios campos)
                product_name = (
                    row.get('product_name', '').strip() or
                    row.get('abbreviated_product_name', '').strip() or
                    row.get('generic_name', '').strip() or
                    ''
                )
                
                # Si no tiene nombre, saltar este producto
                if not product_name:
                    continue
                
                # Construir diccionario similar al formato de la API
                product = {
                    'code': code,
                    'product_name': product_name,
                    'url': row.get('url', ''),
                    'categories': row.get('categories', ''),
                    'categories_tags': _parse_tags(row.get('categories_tags', '')),
                    'categories_en': _parse_tags(row.get('categories_en', '')),
                    'brands': row.get('brands', '') or row.get('brand_owner', ''),
                    'quantity': row.get('quantity', ''),
                    'ingredients_text': row.get('ingredients_text', ''),
                    'image_url': row.get('image_url', ''),
                    'image_small_url': row.get('image_small_url', ''),
                    'countries_tags': _parse_tags(row.get('countries_tags', '')),
                    'labels_tags': _parse_tags(row.get('labels_tags', '')),
                }
                
                # Extraer ecoscore
                ecoscore_score = row.get('environmental_score_score', '')
                ecoscore_grade = row.get('environmental_score_grade', '')
                
                if ecoscore_score:
                    try:
                        product['ecoscore_score'] = int(ecoscore_score)
                    except (ValueError, TypeError):
                        pass
                
                # Handle ecoscore_grade: must be a single character (a-e) or None
                if ecoscore_grade:
                    ecoscore_grade_clean = ecoscore_grade.strip()
                    if len(ecoscore_grade_clean) == 1 and ecoscore_grade_clean.lower() in ['a', 'b', 'c', 'd', 'e']:
                        product['ecoscore_grade'] = ecoscore_grade_clean.lower()
                    else:
                        # Invalid grade (e.g., "unknown", empty, or invalid character)
                        # Will be calculated later from ecoscore_score
                        logger.debug(f"Ecoscore grade inválido '{ecoscore_grade}' para producto {code}, se calculará desde ecoscore_score")
                        product['ecoscore_grade'] = None
                else:
                    product['ecoscore_grade'] = None
                
                # Extraer packaging
                packaging_tags = _parse_tags(row.get('packaging_tags', ''))
                if packaging_tags:
                    product['packaging_materials_tags'] = packaging_tags
                
                # Agregar producto
                all_products.append(product)
                
                if len(all_products) % 10 == 0:
                    logger.info(f"  Procesados {len(all_products)} productos...")
        
        # Eliminar duplicados por código de barras
        # Incluir productos con ecoscore_score válido (ecoscore_grade puede ser None y se calculará después)
        unique_products = {}
        for product in all_products:
            barcode = product.get('code')
            # Incluir si tiene barcode y ecoscore_score válido
            # ecoscore_grade puede ser None y se calculará en complete_sustainability_data
            if barcode and barcode not in unique_products : #and product.get('ecoscore_score') is not None
                unique_products[barcode] = product
        
        products_list = list(unique_products.values())[:]
        
        # Guardar respaldo
        backup_file = DATA_RAW_DIR / f"open_food_facts_loaded_{len(products_list)}_products.json"
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(products_list, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ Respaldo guardado en: {backup_file}")
        
        logger.info(f"✓ Total de productos únicos cargados: {len(products_list)}")
        return products_list
        
    except Exception as e:
        logger.error(f"✗ Error leyendo CSV: {e}")
        import traceback
        traceback.print_exc()
        return []


def extract_product_data_unified(product_json: Dict) -> Dict:
    """
    Extraer y transformar todos los datos del producto para la tabla products unificada
    Incluye información básica, datos de sostenibilidad y prepara para scores
    
    Args:
        product_json: JSON del producto de Open Food Facts
        
    Returns:
        Diccionario con todos los datos para insertar en tabla products unificada
    """
    # Completar información faltante necesaria para calcular el scoring
    complete_sustainability_data(product_json)
    
    # Extraer categoría (primera categoría disponible)
    categories = product_json.get('categories', '')
    category = categories.split(',')[0].strip() if categories else None
    if not category:
        category = product_json.get('categories_tags', [''])[0].replace('en:', '').replace('-', ' ').title() if product_json.get('categories_tags') else None
    
    # Extraer unidad de quantity (ej: "400 g" -> "g")
    quantity = product_json.get('quantity', '')
    unit = None
    if quantity:
        # Buscar unidad al final (g, kg, ml, l, etc.)
        for u in ['kg', 'g', 'l', 'ml', 'cl', 'unidad', 'unidades']:
            if u in quantity.lower():
                unit = u
                break
    
    # Extraer imagen
    image_url = (
        product_json.get('image_url') or 
        product_json.get('image_front_url') or 
        product_json.get('image_small_url') or
        None
    )
    
    # Extraer datos de ecoscore
    ecoscore_data = product_json.get('ecoscore_data', {})
    agribalyse = ecoscore_data.get('agribalyse', {})
    
    # Priorizar carbon_footprint del producto (ya completado) sobre agribalyse
    carbon_footprint = product_json.get('carbon_footprint')
    if not carbon_footprint:
        carbon_footprint = agribalyse.get('co2_total')
        if carbon_footprint:
            carbon_footprint = float(carbon_footprint)
    else:
        carbon_footprint = float(carbon_footprint) if isinstance(carbon_footprint, (int, float)) else None
    
    ecoscore_score = product_json.get('ecoscore_score')
    ecoscore_grade = product_json.get('ecoscore_grade')
    
    # Procesar packaging
    packaging_materials_tags = product_json.get('packaging_materials_tags', [])
    # Asegurar que es una lista
    if isinstance(packaging_materials_tags, str):
        packaging_materials_tags = [packaging_materials_tags]
    packaging_type = None
    if packaging_materials_tags:
        # Determinar tipo principal de packaging
        materials_str = ' '.join(packaging_materials_tags).lower()
        if 'plastic' in materials_str or 'plastique' in materials_str:
            packaging_type = 'plástico'
        elif 'glass' in materials_str or 'verre' in materials_str:
            packaging_type = 'vidrio'
        elif 'cardboard' in materials_str or 'carton' in materials_str or 'pap' in materials_str:
            packaging_type = 'cartón'
        elif 'metal' in materials_str or 'metal' in materials_str:
            packaging_type = 'metal'
        else:
            packaging_type = packaging_materials_tags[0].replace('en:', '').replace('-', ' ')
    
    packaging_materials = json.dumps(packaging_materials_tags) if packaging_materials_tags else None
    
    # Verificar si es reciclable
    packaging_recycling_tags = product_json.get('packaging_recycling_tags', [])
    packaging_recyclable = len(packaging_recycling_tags) > 0
    
    # Extraer origen
    countries_tags = product_json.get('countries_tags', [])
    # Asegurar que es una lista
    if isinstance(countries_tags, str):
        countries_tags = [countries_tags]
    
    origin_country = None
    if countries_tags:
        # Tomar el primer país (generalmente el país de origen)
        origin_country = countries_tags[0].replace('en:', '').replace('-', ' ').title()
    
    countries_tags_json = json.dumps(countries_tags) if countries_tags else None
    
    # Detectar certificaciones
    labels_tags = product_json.get('labels_tags', [])
    # Asegurar que es una lista
    if isinstance(labels_tags, str):
        labels_tags = [labels_tags]
    
    labels_str = ' '.join(labels_tags).lower() if labels_tags else ''
    
    is_fair_trade = 'fair' in labels_str or 'trade' in labels_str
    is_organic = 'organic' in labels_str or 'bio' in labels_str or 'ecocert' in labels_str
    
    labels_tags_json = json.dumps(labels_tags) if labels_tags else None
    
    # Retornar todos los datos unificados
    return {
        # Información básica
        'name': product_json.get('product_name', 'Producto sin nombre')[:255],
        'barcode': product_json.get('code'),
        'category': category[:100] if category else None,
        'brand': product_json.get('brands', '').split(',')[0].strip()[:100] if product_json.get('brands') else None,
        'description': (
            product_json.get('ingredients_text') or 
            product_json.get('product_name') or 
            'Sin descripción'
        )[:1000],
        'unit': unit[:50] if unit else None,
        'image_url': image_url,
        # Datos de sostenibilidad
        'carbon_footprint': carbon_footprint,
        'ecoscore_score': ecoscore_score,
        'ecoscore_grade': ecoscore_grade,
        'packaging_type': packaging_type,
        'packaging_materials': packaging_materials,
        'packaging_recyclable': packaging_recyclable,
        'origin_country': origin_country,
        'countries_tags': countries_tags_json,
        'is_fair_trade': is_fair_trade,
        'is_organic': is_organic,
        'labels_tags': labels_tags_json,
        'data_source': 'open_food_facts'
        # Scores se calcularán después con calculate_sustainability_scores
    }


def complete_sustainability_data(product_json: Dict) -> None:
    """
    Completar información faltante necesaria para calcular el score de sostenibilidad.
    Si falta información crítica, se genera sintéticamente basándose en la categoría.
    
    Args:
        product_json: Diccionario del producto (se modifica in-place)
    """
    # 1. Completar ecoscore_score si no existe
    if product_json.get('ecoscore_score') is None:
        # Intentar calcular desde carbon_footprint o estimar por categoría
        carbon_footprint = product_json.get('carbon_footprint')
        
        if carbon_footprint:
            # Calcular score desde carbon_footprint (menos CO2 = mayor score)
            # Normalizar: 0 kg = 100, 10 kg = 0
            ecoscore = max(0, min(100, 100 - (carbon_footprint / 10) * 100))
            product_json['ecoscore_score'] = int(ecoscore)
        else:
            # Estimar por categoría
            categories = product_json.get('categories', '')
            if isinstance(categories, list):
                categories = ', '.join(categories)
            categories = str(categories).lower()
            
            categories_tags = product_json.get('categories_tags', [])
            if isinstance(categories_tags, str):
                categories_tags = [categories_tags]
            categories_tags_str = ' '.join(categories_tags).lower() if categories_tags else ''
            
            all_categories = f"{categories} {categories_tags_str}"
            
            # Buscar categoría y obtener CO2 estimado
            category_co2 = CO2_BY_CATEGORY.get('default', 2.0)
            for cat_key, co2_value in CO2_BY_CATEGORY.items():
                if cat_key in all_categories:
                    category_co2 = co2_value
                    break
            
            # Calcular score desde CO2 estimado
            ecoscore = max(0, min(100, 100 - (category_co2 / 10) * 100))
            product_json['ecoscore_score'] = int(ecoscore)
            
            # También asignar carbon_footprint estimado
            product_json['carbon_footprint'] = round(category_co2, 2)
    
    # 2. Completar ecoscore_grade si no existe
    if not product_json.get('ecoscore_grade'):
        ecoscore = product_json.get('ecoscore_score', 50)
        if ecoscore >= 80:
            product_json['ecoscore_grade'] = 'a'
        elif ecoscore >= 60:
            product_json['ecoscore_grade'] = 'b'
        elif ecoscore >= 40:
            product_json['ecoscore_grade'] = 'c'
        elif ecoscore >= 20:
            product_json['ecoscore_grade'] = 'd'
        else:
            product_json['ecoscore_grade'] = 'e'
    
    # 3. Completar packaging_materials_tags si no existe
    packaging_materials = product_json.get('packaging_materials_tags', [])
    if not packaging_materials or (isinstance(packaging_materials, list) and len(packaging_materials) == 0):
        categories = product_json.get('categories', '')
        if isinstance(categories, list):
            categories = ', '.join(categories)
        categories = str(categories).lower()
        
        categories_tags = product_json.get('categories_tags', [])
        if isinstance(categories_tags, str):
            categories_tags = [categories_tags]
        categories_tags_str = ' '.join(categories_tags).lower() if categories_tags else ''
        
        all_categories = f"{categories} {categories_tags_str}"
        
        # Buscar packaging por defecto según categoría
        packaging = DEFAULT_PACKAGING.get('default', ['en:plastic'])
        for cat_key, pack_value in DEFAULT_PACKAGING.items():
            if cat_key in all_categories:
                packaging = pack_value
                break
        
        # Seleccionar uno aleatorio de la lista
        product_json['packaging_materials_tags'] = [random.choice(packaging)]
    
    # 4. Completar countries_tags si no existe
    countries_tags = product_json.get('countries_tags', [])
    if isinstance(countries_tags, str):
        countries_tags = [countries_tags]
    if not countries_tags or len(countries_tags) == 0:
        # Asignar un país aleatorio común (70% Chile para productos locales, 30% otros)
        if random.random() < 0.7:
            product_json['countries_tags'] = ['en:chile']
        else:
            common_countries = ['en:france', 'en:germany', 'en:spain', 'en:italy', 'en:united-states', 'en:argentina']
            product_json['countries_tags'] = [random.choice(common_countries)]
    
    # 5. Asegurar que labels_tags existe (puede estar vacío)
    if 'labels_tags' not in product_json:
        product_json['labels_tags'] = []
    
    # 6. Completar carbon_footprint si no existe pero tenemos ecoscore
    if not product_json.get('carbon_footprint') and product_json.get('ecoscore_score') is not None:
        # Estimar carbon_footprint desde ecoscore (inverso del cálculo anterior)
        ecoscore = product_json.get('ecoscore_score', 50)
        # Fórmula inversa: carbon = (100 - ecoscore) / 10
        estimated_co2 = (100 - ecoscore) / 10
        product_json['carbon_footprint'] = round(max(0.1, min(30.0, estimated_co2)), 2)




def insert_product(conn, product_data: Dict) -> Optional[int]:
    """
    Insertar producto en la tabla products
    
    Args:
        conn: Conexión a PostgreSQL
        product_data: Datos del producto
        
    Returns:
        ID del producto insertado o None si hay error
    """
    cursor = conn.cursor()
    
    try:
        query = """
            INSERT INTO products (product_name, barcode, category, brand, description, unit, image_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (barcode) DO UPDATE SET
                product_name = EXCLUDED.product_name,
                category = EXCLUDED.category,
                brand = EXCLUDED.brand,
                description = EXCLUDED.description,
                unit = EXCLUDED.unit,
                image_url = EXCLUDED.image_url,
                updated_at = CURRENT_TIMESTAMP
            RETURNING id
        """
        
        cursor.execute(query, (
            product_data['name'],
            product_data['barcode'],
            product_data['category'],
            product_data['brand'],
            product_data['description'],
            product_data['unit'],
            product_data['image_url']
        ))
        
        product_id = cursor.fetchone()[0]
        conn.commit()
        return product_id
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error insertando producto {product_data.get('barcode')}: {e}")
        return None
    finally:
        cursor.close()


def insert_products_batch(conn, products_data: List[Dict]) -> Dict[str, int]:
    """
    Insertar múltiples productos en la tabla products unificada usando inserción por lotes
    
    Args:
        conn: Conexión a PostgreSQL
        products_data: Lista de diccionarios con todos los datos del producto (básicos + sostenibilidad)
        
    Returns:
        Diccionario mapeando barcode -> product_id
    """
    if not products_data:
        return {}
    
    cursor = conn.cursor()
    barcode_to_id = {}
    
    try:
        # Preparar datos para inserción (todos los campos de la tabla unificada)
        values = [
            (
                p['name'],
                p['barcode'],
                p['category'],
                p['brand'],
                p['description'],
                p['unit'],
                p['image_url'],
                # Datos de sostenibilidad
                p.get('carbon_footprint'),
                p.get('ecoscore_score'),
                p.get('ecoscore_grade'),
                p.get('packaging_type'),
                p.get('packaging_materials'),
                p.get('packaging_recyclable', False),
                p.get('origin_country'),
                p.get('countries_tags'),
                p.get('is_fair_trade', False),
                p.get('is_organic', False),
                p.get('labels_tags'),
                p.get('data_source', 'open_food_facts')
                # Scores se calcularán después
            )
            for p in products_data
        ]
        
        # Insertar usando execute_values con ON CONFLICT
        query = """
            INSERT INTO products (
                product_name, barcode, category, brand, description, unit, image_url,
                carbon_footprint, ecoscore_score, ecoscore_grade,
                packaging_type, packaging_materials, packaging_recyclable,
                origin_country, countries_tags, is_fair_trade, is_organic, labels_tags, data_source
            )
            VALUES %s
            ON CONFLICT (barcode) DO UPDATE SET
                product_name = EXCLUDED.product_name,
                category = EXCLUDED.category,
                brand = EXCLUDED.brand,
                description = EXCLUDED.description,
                unit = EXCLUDED.unit,
                image_url = EXCLUDED.image_url,
                carbon_footprint = EXCLUDED.carbon_footprint,
                ecoscore_score = EXCLUDED.ecoscore_score,
                ecoscore_grade = EXCLUDED.ecoscore_grade,
                packaging_type = EXCLUDED.packaging_type,
                packaging_materials = EXCLUDED.packaging_materials,
                packaging_recyclable = EXCLUDED.packaging_recyclable,
                origin_country = EXCLUDED.origin_country,
                countries_tags = EXCLUDED.countries_tags,
                is_fair_trade = EXCLUDED.is_fair_trade,
                is_organic = EXCLUDED.is_organic,
                labels_tags = EXCLUDED.labels_tags,
                data_source = EXCLUDED.data_source,
                updated_at = CURRENT_TIMESTAMP
        """
        
        execute_values(cursor, query, values)
        
        # Obtener IDs de los productos insertados/actualizados
        barcodes = [p['barcode'] for p in products_data if p.get('barcode')]
        if barcodes:
            cursor.execute(
                "SELECT id, barcode FROM products WHERE barcode = ANY(%s)",
                (barcodes,)
            )
            results = cursor.fetchall()
            for product_id, barcode in results:
                barcode_to_id[barcode] = product_id
        
        conn.commit()
        return barcode_to_id
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error insertando productos por lotes: {e}")
        import traceback
        traceback.print_exc()
        return {}
    finally:
        cursor.close()




def get_store_coordinates(store_name: str, city: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Obtener coordenadas de una tienda usando OpenStreetMap Nominatim
    
    Args:
        store_name: Nombre de la tienda
        city: Ciudad
        
    Returns:
        Tupla (latitude, longitude) o (None, None) si hay error
    """
    try:
        query = f"{store_name} {city} Chile"
        params = {
            "q": query,
            "format": "json",
            "limit": 1
        }
        headers = {
            "User-Agent": NOMINATIM_USER_AGENT
        }
        
        response = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                lat = float(data[0].get('lat', 0))
                lon = float(data[0].get('lon', 0))
                return (lat, lon)
        
        return (None, None)
        
    except Exception as e:
        logger.warning(f"Error obteniendo coordenadas para {store_name}: {e}")
        return (None, None)


def generate_stores(conn) -> List[int]:
    """
    Generar tiendas en la base de datos usando OpenStreetMap para coordenadas
    
    Args:
        conn: Conexión a PostgreSQL
        
    Returns:
        Lista de IDs de tiendas creadas
    """
    logger.info("Generando tiendas...")
    cursor = conn.cursor()
    store_ids = []
    
    for store_info in STORES_TO_CREATE:
        try:
            # Obtener coordenadas
            lat, lon = get_store_coordinates(store_info['name'], store_info['city'])
            
            # Si no se obtuvieron coordenadas, usar coordenadas aproximadas de Santiago
            if lat is None or lon is None:
                lat = -33.4489 + random.uniform(-0.1, 0.1)
                lon = -70.6693 + random.uniform(-0.1, 0.1)
                logger.warning(f"  Usando coordenadas aproximadas para {store_info['name']}")
            
            query = """
                INSERT INTO stores (name, address, city, country, latitude, longitude)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                RETURNING id
            """
            
            cursor.execute(query, (
                store_info['name'],
                store_info['address'],
                store_info['city'],
                'Chile',
                Decimal(str(lat)),
                Decimal(str(lon))
            ))
            
            result = cursor.fetchone()
            if result:
                store_id = result[0]
                store_ids.append(store_id)
                logger.info(f"  ✓ Tienda creada: {store_info['name']} (ID: {store_id})")
            else:
                # Ya existe, obtener su ID
                cursor.execute("SELECT id FROM stores WHERE name = %s", (store_info['name'],))
                result = cursor.fetchone()
                if result:
                    store_ids.append(result[0])
            
            time.sleep(1)  # Rate limiting para Nominatim
            
        except Exception as e:
            logger.error(f"  ✗ Error creando tienda {store_info['name']}: {e}")
            continue
    
    conn.commit()
    cursor.close()
    logger.info(f"✓ {len(store_ids)} tiendas creadas/obtenidas")
    return store_ids


def generate_synthetic_prices(conn, product_ids: List[int], store_ids: List[int]):
    """
    Generar precios sintéticos para productos en diferentes tiendas
    
    Args:
        conn: Conexión a PostgreSQL
        product_ids: Lista de IDs de productos
        store_ids: Lista de IDs de tiendas
    """
    logger.info("Generando precios sintéticos...")
    cursor = conn.cursor()
    
    try:
        # Obtener categorías de productos
        cursor.execute("SELECT id, category FROM products WHERE id = ANY(%s)", (product_ids,))
        products_with_categories = cursor.fetchall()
        
        price_inserts = []
        
        for product_id, category in products_with_categories:
            # Determinar rango de precios según categoría
            category_lower = category.lower() if category else 'default'
            price_range = PRICE_RANGES.get(category_lower, PRICE_RANGES['default'])
            
            # Generar precio para cada tienda con variación
            for store_id in store_ids:
                # Precio base con variación aleatoria
                base_price = random.uniform(price_range[0], price_range[1])
                # Variación por tienda (±20%)
                variation = random.uniform(0.8, 1.2)
                price = round(base_price * variation, 2)
                
                # Disponibilidad (mayoría True, algunos False)
                availability = random.random() > 0.15  # 85% disponible
                
                # Stock aleatorio (opcional)
                stock = random.randint(0, 100) if availability else 0
                
                price_inserts.append((
                    product_id,
                    store_id,
                    Decimal(str(price)),
                    'CLP',
                    availability,
                    stock
                ))
        
        # Insertar en lote
        if price_inserts:
            query = """
                INSERT INTO product_stores (product_id, store_id, price, currency, availability, stock_quantity)
                VALUES %s
                ON CONFLICT (product_id, store_id) DO UPDATE SET
                    price = EXCLUDED.price,
                    availability = EXCLUDED.availability,
                    stock_quantity = EXCLUDED.stock_quantity,
                    last_updated = CURRENT_TIMESTAMP
            """
            
            execute_values(cursor, query, price_inserts)
            conn.commit()
            logger.info(f"✓ {len(price_inserts)} precios generados")
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error generando precios: {e}")
    finally:
        cursor.close()


def load_sample_data(input_filename:str):
    """Función principal que orquesta todo el proceso"""
    logger.info("="*60)
    logger.info("CARGA DE DATOS DE MUESTRA - LiquiVerde")
    logger.info("="*60)
    
    # Conectar a PostgreSQL
    try:
        conn = get_db_connection()
        logger.info("✓ Conexión a PostgreSQL establecida")
    except Exception as e:
        logger.error(f"✗ No se pudo conectar a PostgreSQL: {e}")
        return
    
    try:
        # 1. Descargar productos de Open Food Facts
        products = download_products_from_open_food_facts(input_filename)
        
        if not products:
            logger.error("No se descargaron productos. Abortando.")
            return
        
        # 2. Insertar productos con todos sus datos (unificados) por lotes
        logger.info("\nInsertando productos en la base de datos...")
        product_ids = []
        BATCH_SIZE = 5000  # Tamaño del lote para commits
        
        # Preparar todos los datos primero (unificados)
        products_data = []
        
        for i, product_json in enumerate(products, 1):
            # Extraer todos los datos unificados (básicos + sostenibilidad)
            product_data = extract_product_data_unified(product_json)
            products_data.append(product_data)
            
            if i % 100 == 0:
                logger.info(f"  Preparados {i}/{len(products)} productos...")
        
        # Insertar por lotes
        logger.info(f"Insertando {len(products_data)} productos en lotes de {BATCH_SIZE}...")
        
        for batch_start in range(0, len(products_data), BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, len(products_data))
            batch_products = products_data[batch_start:batch_end]
            
            # Insertar productos con todos sus datos en un solo paso
            barcode_to_id = insert_products_batch(conn, batch_products)
            
            # Recopilar IDs insertados
            for barcode, product_id in barcode_to_id.items():
                product_ids.append(product_id)
            
            logger.info(f"  Procesados {batch_end}/{len(products_data)} productos...")
        
        logger.info(f"✓ {len(product_ids)} productos insertados correctamente")
        
        # 3. Generar tiendas
        store_ids = generate_stores(conn)
        
        if not store_ids:
            logger.error("No se pudieron crear tiendas. Abortando.")
            return

        
        # 4. Generar precios sintéticos
        generate_synthetic_prices(conn, product_ids, store_ids)
        
        # 5. Validar integridad
        logger.info("\nValidando integridad de datos...")
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM products")
        products_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM products WHERE carbon_footprint IS NOT NULL OR ecoscore_score IS NOT NULL")
        sustainability_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM stores")
        stores_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM product_stores")
        prices_count = cursor.fetchone()[0]
        
        cursor.close()
        
        logger.info("="*60)
        logger.info("RESUMEN DE CARGA:")
        logger.info(f"  Productos: {products_count}")
        logger.info(f"  Datos de sostenibilidad: {sustainability_count}")
        logger.info(f"  Tiendas: {stores_count}")
        logger.info(f"  Precios/Disponibilidad: {prices_count}")
        logger.info("="*60)
        logger.info("✅ Carga de datos completada exitosamente")
        
    except Exception as e:
        logger.error(f"Error en el proceso principal: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()
        logger.info("Conexión cerrada")

