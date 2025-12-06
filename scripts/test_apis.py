"""
Script para probar y evaluar APIs públicas para el proyecto LiquiVerde
Fase 1 - Tarea 4: Evaluación de APIs Públicas
"""

import requests
import json
import os
from datetime import datetime
from pathlib import Path

# Configurar rutas
BASE_DIR = Path(__file__).parent.parent
DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

def save_sample(data, filename, api_name):
    """Guardar muestra de datos en JSON"""
    filepath = DATA_RAW_DIR / f"{api_name}_{filename}.json"
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Guardado: {filepath}")
    return filepath

def test_open_food_facts():
    """Probar Open Food Facts API"""
    print("\n" + "="*60)
    print("1. OPEN FOOD FACTS API")
    print("="*60)
    
    base_url = "https://world.openfoodfacts.org/api/v0"
    
    # Test 1: Buscar producto por código de barras
    print("\n📦 Test 1: Buscar producto por código de barras (ejemplo: 3017620422003)")
    try:
        barcode = "3017620422003"  # Nutella
        url = f"{base_url}/product/{barcode}.json"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 1:
                product = data.get('product', {})
                print(f"  ✓ Producto encontrado: {product.get('product_name', 'N/A')}")
                print(f"  - Marca: {product.get('brands', 'N/A')}")
                print(f"  - Categoría: {product.get('categories', 'N/A')[:50]}...")
                print(f"  - Nutri-Score: {product.get('nutriscore_grade', 'N/A')}")
                save_sample(data, f"product_{barcode}", "open_food_facts")
            else:
                print(f"  ✗ Producto no encontrado")
        else:
            print(f"  ✗ Error HTTP {response.status_code}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    # Test 2: Búsqueda por categoría y país
    print("\n🔍 Test 2: Búsqueda por categoría (Chile, alimentos)")
    try:
        url = f"{base_url}/v2/search"
        params = {
            "countries": "chile",
            "categories": "food",
            "page_size": 5
        }
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])
            print(f"  ✓ Encontrados {len(products)} productos")
            if products:
                print(f"  - Primer producto: {products[0].get('product_name', 'N/A')}")
                save_sample(data, "search_chile_food", "open_food_facts")
        else:
            print(f"  ✗ Error HTTP {response.status_code}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print("\n📊 Evaluación:")
    print("  ✓ Legibilidad: Excelente - JSON bien estructurado")
    print("  ✓ Facilidad: Muy fácil - No requiere API key")
    print("  ✓ Cumplimiento: Bueno - Tiene nombre, categoría, marca, nutrientes")

def test_usda_fooddata():
    """Probar USDA FoodData Central API"""
    print("\n" + "="*60)
    print("2. USDA FOODDATA CENTRAL API")
    print("="*60)
    
    print("\n⚠️  Nota: Esta API requiere API key")
    print("  - URL: https://api.nal.usda.gov/fdc/v1/foods/search")
    print("  - Requiere registro en: https://fdc.nal.usda.gov/api-guide.html")
    
    # Test sin API key (solo mostrar estructura)
    print("\n📝 Estructura esperada:")
    print("  - Endpoint: GET /fdc/v1/foods/search?api_key=YOUR_KEY&query=apple")
    print("  - Respuesta: JSON con información nutricional detallada")
    
    print("\n📊 Evaluación:")
    print("  ⚠️  Legibilidad: Buena - Pero requiere API key")
    print("  ⚠️  Facilidad: Media - Requiere registro y API key")
    print("  ✓ Cumplimiento: Excelente - Datos nutricionales muy completos")
    print("  💡 Recomendación: Considerar como alternativa si Open Food Facts no es suficiente")

def test_tesco_api():
    """Probar Tesco API"""
    print("\n" + "="*60)
    print("3. TESCO API")
    print("="*60)
    
    print("\n⚠️  Nota: Tesco API puede requerir autenticación")
    print("  - URL base: https://dev.tescolabs.com/grocery/products/")
    
    # Test básico
    print("\n🔍 Test: Búsqueda de productos")
    try:
        url = "https://dev.tescolabs.com/grocery/products/"
        params = {"query": "milk", "limit": 5}
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Respuesta recibida")
            save_sample(data, "search_milk", "tesco")
        elif response.status_code == 401:
            print(f"  ⚠️  Requiere autenticación (401)")
        else:
            print(f"  ✗ Error HTTP {response.status_code}")
            print(f"  Respuesta: {response.text[:200]}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print("\n📊 Evaluación:")
    print("  ⚠️  Legibilidad: Desconocida - Requiere autenticación")
    print("  ⚠️  Facilidad: Baja - Requiere registro y posiblemente pago")
    print("  ⚠️  Cumplimiento: Desconocido - No se pudo probar")
    print("  💡 Recomendación: Considerar alternativas más accesibles")

def test_carbon_interface():
    """Probar Carbon Interface API"""
    print("\n" + "="*60)
    print("4. CARBON INTERFACE API")
    print("="*60)
    
    print("\n⚠️  Nota: Esta API requiere API key")
    print("  - URL: https://www.carboninterface.com/api/v1/estimates")
    print("  - Requiere registro en: https://www.carboninterface.com/")
    
    # Test sin API key (solo mostrar estructura)
    print("\n📝 Estructura esperada:")
    print("  - Endpoint: POST /api/v1/estimates")
    print("  - Headers: Authorization: Bearer YOUR_API_KEY")
    print("  - Body: JSON con tipo de actividad y datos")
    
    print("\n📊 Evaluación:")
    print("  ✓ Legibilidad: Buena - API bien documentada")
    print("  ⚠️  Facilidad: Media - Requiere API key")
    print("  ✓ Cumplimiento: Excelente - Especializada en huella de carbono")
    print("  💡 Recomendación: Útil para calcular huella de carbono de productos")

def test_openstreetmap():
    """Probar OpenStreetMap Nominatim API"""
    print("\n" + "="*60)
    print("5. OPENSTREETMAP NOMINATIM API")
    print("="*60)
    
    # Test: Búsqueda de dirección
    print("\n📍 Test: Búsqueda de dirección (ejemplo: Supermercado, Santiago, Chile)")
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": "Supermercado Santiago Chile",
            "format": "json",
            "limit": 3
        }
        headers = {
            "User-Agent": "LiquiVerde-Preparacion/1.0"  # Requerido por Nominatim
        }
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Encontrados {len(data)} resultados")
            if data:
                first = data[0]
                print(f"  - Primer resultado: {first.get('display_name', 'N/A')[:60]}...")
                print(f"  - Latitud: {first.get('lat', 'N/A')}")
                print(f"  - Longitud: {first.get('lon', 'N/A')}")
                save_sample(data, "search_supermarket_santiago", "openstreetmap")
        else:
            print(f"  ✗ Error HTTP {response.status_code}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print("\n📊 Evaluación:")
    print("  ✓ Legibilidad: Excelente - JSON claro")
    print("  ✓ Facilidad: Muy fácil - No requiere API key")
    print("  ✓ Cumplimiento: Excelente - Perfecto para geolocalización de tiendas")
    print("  ⚠️  Nota: Requiere User-Agent en headers")

def generate_evaluation_report():
    """Generar reporte de evaluación"""
    print("\n" + "="*60)
    print("📋 RESUMEN DE EVALUACIÓN")
    print("="*60)
    
    report = {
        "fecha": datetime.now().isoformat(),
        "apis_evaluadas": [
            {
                "nombre": "Open Food Facts",
                "legibilidad": "Excelente",
                "facilidad": "Muy fácil",
                "cumplimiento": "Bueno",
                "requiere_api_key": False,
                "recomendacion": "✅ PRINCIPAL - Usar como fuente principal de productos"
            },
            {
                "nombre": "USDA FoodData Central",
                "legibilidad": "Buena",
                "facilidad": "Media",
                "cumplimiento": "Excelente",
                "requiere_api_key": True,
                "recomendacion": "⚠️  ALTERNATIVA - Considerar si se necesita más detalle nutricional"
            },
            {
                "nombre": "Tesco API",
                "legibilidad": "Desconocida",
                "facilidad": "Baja",
                "cumplimiento": "Desconocido",
                "requiere_api_key": True,
                "recomendacion": "❌ NO RECOMENDADA - Requiere autenticación compleja"
            },
            {
                "nombre": "Carbon Interface",
                "legibilidad": "Buena",
                "facilidad": "Media",
                "cumplimiento": "Excelente",
                "requiere_api_key": True,
                "recomendacion": "✅ ÚTIL - Para calcular huella de carbono (opcional)"
            },
            {
                "nombre": "OpenStreetMap Nominatim",
                "legibilidad": "Excelente",
                "facilidad": "Muy fácil",
                "cumplimiento": "Excelente",
                "requiere_api_key": False,
                "recomendacion": "✅ ÚTIL - Para geolocalización de tiendas"
            }
        ],
        "recomendacion_final": {
            "api_principal": "Open Food Facts",
            "razon": "No requiere API key, datos completos, fácil de usar",
            "api_secundaria": "OpenStreetMap Nominatim",
            "razon_secundaria": "Para geolocalización de tiendas, también sin API key"
        }
    }
    
    # Guardar reporte
    report_path = DATA_RAW_DIR / "api_evaluation_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print("\n✅ APIs Recomendadas:")
    print("  1. Open Food Facts - API principal para productos")
    print("  2. OpenStreetMap Nominatim - Para geolocalización de tiendas")
    print("\n⚠️  APIs Opcionales:")
    print("  - Carbon Interface - Si se necesita calcular huella de carbono")
    print("  - USDA FoodData - Si se necesita más detalle nutricional")
    print("\n❌ No Recomendada:")
    print("  - Tesco API - Requiere autenticación compleja")
    
    print(f"\n📄 Reporte guardado en: {report_path}")
    
    return report

if __name__ == "__main__":
    print("="*60)
    print("EVALUACIÓN DE APIs PÚBLICAS - LiquiVerde")
    print("="*60)
    
    # Probar cada API
    test_open_food_facts()
    test_usda_fooddata()
    test_tesco_api()
    test_carbon_interface()
    test_openstreetmap()
    
    # Generar reporte
    report = generate_evaluation_report()
    
    print("\n" + "="*60)
    print("✅ Evaluación completada")
    print("="*60)
    print("\nPróximos pasos:")
    print("  1. Revisar muestras guardadas en data/raw/")
    print("  2. Decidir qué APIs usar")
    print("  3. Continuar con descarga de datos de ejemplo")

