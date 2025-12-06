# Data Loading Scripts

## Overview
This document describes the functionality and usage of data loading scripts used in the LiquiVerde project.

### Scripts:
1. `load_sample_data.py`
   - **Purpose:** Load example product data into the database.
   - **Dependencies:** Requires a connection to PostgreSQL (`psycopg2`).
   - **Execution:** Run the script using Python after activating your virtual environment. The script handles product data loading, store creation, and synthetic price generation.

2. `calculate_sustainability_scores.py`
   - **Purpose:** Calculate sustainability scores for products based on data in the database.
   - **Dependencies:** Requires a connection to PostgreSQL.
   - **Execution:** Execute after the database is populated with product and sustainability data.

### Instructions for Use
- Ensure all dependencies are installed as per `requirements.txt`.
- Activate your virtual environment using `source venv/bin/activate`.
- Run scripts from the command line within the project directory.

## Notes
- Handle missing or malformed data gracefully within scripts to prevent execution errors.
- Employ logging to track script progress and identify errors.
