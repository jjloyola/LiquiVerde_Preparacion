# Database Schema Documentation

## Overview
This document outlines the schema of the LiquiVerde database, including tables, relationships, and key constraints.

### Tables
1. `products`: Stores information about products.
   - Primary Key: `id`
   - Columns: `name`, `barcode`, `category`, `brand`, `description`, `unit`, `image_url`

2. `stores`: Represents various physical and online stores.
   - Primary Key: `id`
   - Columns: `name`, `address`, `city`, `country`, `latitude`, `longitude`

3. `product_stores`: Links products to stores, tracking prices and availability.
   - Primary Key: Composite of `product_id` and `store_id`
   - Columns: `price`, `currency`, `availability`, `stock_quantity`

4. `product_sustainability_data`: Raw sustainability data sourced from APIs.
   - Primary Key: `product_id`
   - Columns: `carbon_footprint`, `ecoscore_score`, `ecoscore_grade`, `packaging_type`, `packaging_materials`, `packaging_recyclable`, `origin_country`, `countries_tags`, `is_fair_trade`, `is_organic`, `labels_tags`, `data_source`

5. `sustainability_scores`: Stores calculated sustainability scores.
   - Primary Key: `product_id`
   - Columns: `economic_score`, `environmental_score`, `social_score`, `total_score`, `is_local`

6. `shopping_lists` and `list_items`: Manage shopping lists and their items.
   - Primary Keys: `id` for each table

### Key Constraints
- Foreign keys link `product_id` and `store_id` to their respective tables.
- Check constraints enforce score values between 0 and 100.
