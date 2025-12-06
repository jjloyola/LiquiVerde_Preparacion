"""
Configuración para scripts de carga de datos
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
BASE_DIR = Path(__file__).parent.parent
env_file = BASE_DIR / ".env"
load_dotenv(env_file)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://usuario:contraseña@localhost:5432/liquiverde_db")

# Carbon Interface API
CARBON_INTERFACE_API_KEY = os.getenv("CARBON_INTERFACE_API_KEY", "4MNdhI6royqdd5Ah1F2Fg")
CARBON_INTERFACE_URL = "https://www.carboninterface.com/api/v1/estimates"

# Open Food Facts (no requiere API key)
OPEN_FOOD_FACTS_BASE_URL = "https://world.openfoodfacts.org/api/v0"

# OpenStreetMap Nominatim (no requiere API key)
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
NOMINATIM_USER_AGENT = "LiquiVerde-Preparacion/1.0"

