"""
Script para descargar productos de ejemplo de Open Food Facts
Fase 1 - Tarea 4: Descargar muestras de datos
"""

import requests
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

# Códigos de barras de productos comunes (ejemplos variados)
SAMPLE_BARCODES = [
    "3017620422003",  # Nutella
    "7800000000000",  # Producto chileno común (ejemplo)
    "8410033000000",  # Producto español común
    "3017620429484",  # Otro producto Ferrero
    "7622210951230",  # Oreo
    "3017620422003",  # Nutella (duplicado para prueba)
]

# Categorías para búsqueda
CATEGORIES = [
    "beverages",
    "snacks",
    "dairy",
    "fruits",
    "vegetables",
    "meat",
    "bread",
    "cereals"
]

def download_product_by_barcode(barcode):
    """Descargar un producto por código de barras"""
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 1:
                return data.get('product', {})
        return None
    except Exception as e:
        print(f"  ✗ Error descargando {barcode}: {e}")
        return None

def search_products_by_category(category, page_size=10):
    """Buscar productos por categoría"""
    url = "https://world.openfoodfacts.org/api/v2/search"
    params = {
        "categories": category,
        "page_size": page_size,
        "sort_by": "popularity"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('products', [])
        return []
    except Exception as e:
        print(f"  ✗ Error buscando categoría {category}: {e}")
        return []

def download_sample_products():
    """Descargar productos de ejemplo"""
    print("="*60)
    print("DESCARGA DE PRODUCTOS DE EJEMPLO - Open Food Facts")
    print("="*60)
    
    all_products = []
    
    # Método 1: Por códigos de barras específicos
    print("\n📦 Método 1: Descargar productos por código de barras")
    print(f"  Probando {len(SAMPLE_BARCODES)} códigos de barras...")
    
    for barcode in SAMPLE_BARCODES:
        print(f"  - Código {barcode}...", end=" ")
        product = download_product_by_barcode(barcode)
        if product:
            all_products.append(product)
            print(f"✓ {product.get('product_name', 'N/A')[:30]}")
        else:
            print("✗ No encontrado")
        time.sleep(0.5)  # Rate limiting
    
    # Método 2: Por categorías
    print(f"\n🔍 Método 2: Buscar productos por categorías")
    print(f"  Buscando en {len(CATEGORIES)} categorías...")
    
    for category in CATEGORIES[:3]:  # Solo las primeras 3 para no exceder
        print(f"  - Categoría: {category}...", end=" ")
        products = search_products_by_category(category, page_size=5)
        if products:
            all_products.extend(products)
            print(f"✓ {len(products)} productos encontrados")
        else:
            print("✗ Sin resultados")
        time.sleep(1)  # Rate limiting
    
    # Guardar todos los productos
    if all_products:
        # Eliminar duplicados por código de barras
        unique_products = {}
        for product in all_products:
            barcode = product.get('code') or product.get('id')
            if barcode and barcode not in unique_products:
                unique_products[barcode] = product
        
        products_list = list(unique_products.values())
        
        output_file = DATA_RAW_DIR / "open_food_facts_sample_products.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products_list, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Total de productos únicos descargados: {len(products_list)}")
        print(f"📄 Guardado en: {output_file}")
        
        # Mostrar resumen
        print("\n📊 Resumen de productos:")
        categories_found = {}
        for product in products_list:
            cat = product.get('categories', '').split(',')[0] if product.get('categories') else 'Sin categoría'
            categories_found[cat] = categories_found.get(cat, 0) + 1
        
        for cat, count in sorted(categories_found.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  - {cat[:40]}: {count} productos")
        
        return products_list
    else:
        print("\n⚠️  No se descargaron productos")
        return []

if __name__ == "__main__":
    products = download_sample_products()
    print("\n" + "="*60)
    print("✅ Descarga completada")
    print("="*60)

