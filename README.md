# LiquiVerde - Preparación (Base de Datos)

Este repositorio contiene la preparación de la base de datos y dataset de ejemplo para el proyecto LiquiVerde.

## Estructura del Proyecto

```
Preparacion/
├── scripts/          # Scripts Python para carga de datos
├── sql/              # Scripts SQL y migraciones
├── data/
│   ├── raw/          # Datos crudos de APIs
│   └── processed/    # Datos procesados y listos para insertar
├── venv/             # Entorno virtual de Python
├── requirements.txt  # Dependencias del proyecto
└── README.md         # Este archivo
```

## Configuración Inicial

### 1. Activar el entorno virtual

En macOS/Linux:
```bash
source venv/bin/activate
```

En Windows:
```bash
venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Crea un archivo `.env` basado en `.env.example`:

```bash
cp .env.example .env
```

Luego edita `.env` con tus credenciales de PostgreSQL.

## Uso

Ver [README_PLANIFICACION.md](./README_PLANIFICACION.md) para la planificación completa de la Fase 1.

## Desactivar el entorno virtual

Cuando termines de trabajar:
```bash
deactivate
```

