# Database Example Population

## Overview
This document provides guidelines on how to populate the LiquiVerde database with example data for testing and demonstration purposes.

### Steps to Populate Database:
1. **Connect to PostgreSQL**
   - Ensure your environment is configured to connect to your PostgreSQL instance using the connection details in your `.env` file.

2. **Run Data Loading Script**
   - Execute `scripts/load_sample_data.py` to download and insert example product data.

3. **Generate Sample Stores and Pricing**
   - Use built-in functionality in the script to create example stores and generate synthetic pricing.

4. **Verify Data Integrity**
   - Check that all expected data is present in the database using sample queries.

### Example Queries
- Count total products: `SELECT COUNT(*) FROM products;`
- List products with missing sustainability data: `SELECT * FROM products WHERE id NOT IN (SELECT product_id FROM product_sustainability_data);`
- Verify store creation: `SELECT * FROM stores;`
