"""
Script para calcular scores de sostenibilidad
Fase 1 - Cálculo de scores desde datos en base de datos
"""

import requests
import json
import psycopg2
from pathlib import Path
from typing import Dict, Optional, List
import logging
from scripts.config import (
        DATABASE_URL,
        CARBON_INTERFACE_API_KEY,
        CARBON_INTERFACE_URL
        )


BASE_DIR = Path(__file__).parent.parent
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_db_connection():
    """Obtener conexión a PostgreSQL"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        logger.error(f"Error conectando a la base de datos: {e}")
        raise

def calculate_economic_score(price: float, category_prices: List[float]) -> float:
    """
    Calcular score económico (0-100)
    El más barato → 100, el más caro → 0
    
    Args:
        price: Precio del producto
        category_prices: Lista de precios de productos en la misma categoría
    """
    if category_prices and len(category_prices) > 0:
        min_price = min(category_prices)
        max_price = max(category_prices)
        
        if max_price == min_price:
            return 50.0  # Si todos tienen el mismo precio
        
        # Normalizar: precio más bajo = 100, precio más alto = 0
        score = 100 - ((price - min_price) / (max_price - min_price)) * 100
        return max(0, min(100, score))
    
    return 50.0  # Valor por defecto si no hay datos de comparación

def calculate_environmental_score(sustainability_data: Dict, carbon_footprint: Optional[float] = None) -> float:
    score = 50.0  # Base

    ecoscore = sustainability_data.get("ecoscore_score")
    if ecoscore is not None:
        return max(0, min(100, float(ecoscore)))

    co2_total = sustainability_data.get("carbon_footprint")
    if not co2_total and carbon_footprint:
        co2_total = carbon_footprint

    if co2_total:
        score = max(0, min(100, 100 - (float(co2_total) / 10) * 100))

    # Adjustments for packaging
    packaging_materials_json = sustainability_data.get("packaging_materials")
    packaging_materials = []

    if packaging_materials_json:
        try:
            if isinstance(packaging_materials_json, str):
                packaging_materials = json.loads(packaging_materials_json)
            elif isinstance(packaging_materials_json, list):
                packaging_materials = packaging_materials_json
        except:
            if isinstance(packaging_materials_json, str):
                packaging_materials = [p.strip() for p in packaging_materials_json.split(',')]

    materials_str = ' '.join(packaging_materials).lower() if packaging_materials else ''
    if "plastic" in materials_str:
        score -= 10
    if "recyclable" in materials_str or "glass" in materials_str:
        score += 5
        
    return max(0, min(100, score))

def calculate_social_score(sustainability_data: Dict) -> float:
    """
    Calcular score social (0-100)
    Basado en:
    - Certificaciones (Fair Trade, Orgánico)
    - Producto local (Chile)
    - Labels y etiquetas
    """
    score = 50.0  # Base
    
    # Usar flags booleanos si están disponibles
    is_fair_trade = sustainability_data.get("is_fair_trade", False)
    is_organic = sustainability_data.get("is_organic", False)
    
    if is_fair_trade:
        score += 20  # Fair Trade
    
    if is_organic:
        score += 15  # Orgánico
    
    # Verificar labels_tags como fallback
    if not is_fair_trade or not is_organic:
        labels_tags_json = sustainability_data.get("labels_tags")
        labels = []
        
        if labels_tags_json:
            try:
                if isinstance(labels_tags_json, str):
                    labels = json.loads(labels_tags_json)
                elif isinstance(labels_tags_json, list):
                    labels = labels_tags_json
            except (json.JSONDecodeError, TypeError):
                if isinstance(labels_tags_json, str):
                    labels = [l.strip() for l in labels_tags_json.split(',')]
        
        labels_lower = [label.lower() for label in labels]
        
        if not is_fair_trade and any("fair" in label or "trade" in label for label in labels_lower):
            score += 20  # Fair Trade
        
        if not is_organic and any("organic" in label or "bio" in label or "ecologique" in label for label in labels_lower):
            score += 15  # Orgánico
    
    # Producto local (Chile)
    countries_tags_json = sustainability_data.get("countries_tags")
    countries = []
    
    if countries_tags_json:
        try:
            if isinstance(countries_tags_json, str):
                countries = json.loads(countries_tags_json)
            elif isinstance(countries_tags_json, list):
                countries = countries_tags_json
        except (json.JSONDecodeError, TypeError):
            if isinstance(countries_tags_json, str):
                countries = [c.strip() for c in countries_tags_json.split(',')]
    
    countries_lower = [c.lower() for c in countries]
    
    if "chile" in countries_lower or "en:chile" in countries_lower or "cl" in countries_lower:
        score += 15  # Producto local
    
    # Verificar origin_country como fallback
    origin_country = sustainability_data.get("origin_country", "")
    if origin_country and ("chile" in origin_country.lower() or "chileno" in origin_country.lower()):
        score += 10
    
    return max(0, min(100, score))

def calculate_sustainability_scores(
    sustainability_data: Dict,
    price: float,
    category_prices: List[float],
    use_carbon_interface: bool = False
) -> Dict:
    """
    Calcular los 3 scores de sostenibilidad y el total
    
    Args:
        sustainability_data: Datos de product_sustainability_data
        price: Precio del producto
        category_prices: Lista de precios de productos en la misma categoría
        use_carbon_interface: Si usar Carbon Interface API (opcional)
    """
    # Score económico
    economic_score = calculate_economic_score(price, category_prices)
    
    # Score ambiental
    carbon_footprint = None
    if use_carbon_interface:
        # Nota: Para usar Carbon Interface necesitaríamos el nombre del producto
        # Por ahora usamos los datos de product_sustainability_data
        pass
    
    environmental_score = calculate_environmental_score(sustainability_data, carbon_footprint)
    
    # Score social
    social_score = calculate_social_score(sustainability_data)
    
    # Score total (promedio ponderado)
    total_score = (economic_score * 0.3 + environmental_score * 0.4 + social_score * 0.3)
    
    # Determinar si es local
    countries_tags_json = sustainability_data.get("countries_tags")
    countries = []
    
    if countries_tags_json:
        try:
            if isinstance(countries_tags_json, str):
                countries = json.loads(countries_tags_json)
            elif isinstance(countries_tags_json, list):
                countries = countries_tags_json
        except (json.JSONDecodeError, TypeError):
            if isinstance(countries_tags_json, str):
                countries = [c.strip() for c in countries_tags_json.split(',')]
    
    is_local = "chile" in [c.lower() for c in countries] or "en:chile" in [c.lower() for c in countries] or "cl" in [c.lower() for c in countries]
    
    return {
        "economic_score": round(economic_score, 2),
        "environmental_score": round(environmental_score, 2),
        "social_score": round(social_score, 2),
        "total_score": round(total_score, 2),
        "is_local": is_local
    }

def calculate_all_scores(conn, use_carbon_interface: bool = False):
    """
    Calcular scores de sostenibilidad para todos los productos en la base de datos
    
    Args:
        conn: Conexión a PostgreSQL
        use_carbon_interface: Si usar Carbon Interface API (opcional)
    """
    logger.info("="*60)
    logger.info("CALCULANDO SCORES DE SOSTENIBILIDAD")
    logger.info("="*60)
    
    cursor = conn.cursor()
    
    try:
        # 1. Obtener todos los productos con sus datos de sostenibilidad
        query = """
            SELECT 
                p.id,
                p.category,
                psd.carbon_footprint,
                psd.ecoscore_score,
                psd.ecoscore_grade,
                psd.packaging_type,
                psd.packaging_materials,
                psd.packaging_recyclable,
                psd.origin_country,
                psd.countries_tags,
                psd.is_fair_trade,
                psd.is_organic,
                psd.labels_tags
            FROM products p
            INNER JOIN product_sustainability_data psd ON p.id = psd.product_id
            ORDER BY p.id
        """
        
        cursor.execute(query)
        products = cursor.fetchall()
        
        if not products:
            logger.warning("No se encontraron productos con datos de sostenibilidad")
            return
        
        logger.info(f"Procesando {len(products)} productos...")
        
        # 2. Obtener precios por categoría para calcular score económico
        cursor.execute("""
            SELECT category, price
            FROM products p
            INNER JOIN product_stores ps ON p.id = ps.product_id
            WHERE ps.availability = TRUE
            ORDER BY p.category, ps.price
        """)
        
        prices_by_category = {}
        for category, price in cursor.fetchall():
            if category:
                category_lower = category.lower()
                if category_lower not in prices_by_category:
                    prices_by_category[category_lower] = []
                prices_by_category[category_lower].append(float(price))
        
        # 3. Calcular scores para cada producto
        scores_inserted = 0
        scores_updated = 0
        
        for product_row in products:
            product_id, category, carbon_footprint, ecoscore_score, ecoscore_grade, \
            packaging_type, packaging_materials, packaging_recyclable, origin_country, \
            countries_tags, is_fair_trade, is_organic, labels_tags = product_row
            
            # Construir diccionario de datos de sostenibilidad
            sustainability_data = {
                "carbon_footprint": float(carbon_footprint) if carbon_footprint else None,
                "ecoscore_score": int(ecoscore_score) if ecoscore_score else None,
                "ecoscore_grade": ecoscore_grade,
                "packaging_type": packaging_type,
                "packaging_materials": packaging_materials,
                "packaging_recyclable": packaging_recyclable,
                "origin_country": origin_country,
                "countries_tags": countries_tags,
                "is_fair_trade": is_fair_trade,
                "is_organic": is_organic,
                "labels_tags": labels_tags
            }
            
            # Obtener precio promedio del producto (de todas las tiendas)
            cursor.execute("""
                SELECT AVG(price)
                FROM product_stores
                WHERE product_id = %s AND availability = TRUE
            """, (product_id,))
            
            price_result = cursor.fetchone()
            if not price_result or not price_result[0]:
                logger.warning(f"  Producto {product_id}: Sin precio disponible, usando score económico por defecto")
                price = 0
                category_prices = []
            else:
                price = float(price_result[0])
                category_lower = category.lower() if category else 'default'
                category_prices = prices_by_category.get(category_lower, [])
            
            # Calcular scores
            scores = calculate_sustainability_scores(
                sustainability_data,
                price,
                category_prices,
                use_carbon_interface=use_carbon_interface
            )
            
            # Insertar o actualizar en sustainability_scores
            insert_query = """
                INSERT INTO sustainability_scores (
                    product_id, economic_score, environmental_score, social_score, is_local
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (product_id) DO UPDATE SET
                    economic_score = EXCLUDED.economic_score,
                    environmental_score = EXCLUDED.environmental_score,
                    social_score = EXCLUDED.social_score,
                    is_local = EXCLUDED.is_local,
                    updated_at = CURRENT_TIMESTAMP
            """
            
            cursor.execute(insert_query, (
                product_id,
                scores['economic_score'],
                scores['environmental_score'],
                scores['social_score'],
                scores['is_local']
            ))
            
            if cursor.rowcount > 0:
                if cursor.rowcount == 1:
                    scores_inserted += 1
                else:
                    scores_updated += 1
            
            if (scores_inserted + scores_updated) % 10 == 0:
                logger.info(f"  Procesados {scores_inserted + scores_updated}/{len(products)} productos...")
        
        conn.commit()
        
        logger.info("="*60)
        logger.info(f"✓ Scores calculados: {scores_inserted + scores_updated} productos")
        logger.info(f"  Nuevos: {scores_inserted}")
        logger.info(f"  Actualizados: {scores_updated}")
        logger.info("="*60)
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error calculando scores: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cursor.close()
