from scripts.calculate_sustainability_scores import calculate_all_scores
from scripts.load_sample_data import get_db_connection, load_sample_data


if __name__ == "__main__":
    #load_sample_data()
    
    # Conectar a la base de datos y calcular scores
    try:
        conn = get_db_connection()
        calculate_all_scores(conn, use_carbon_interface=False)
    except Exception as e:
     
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()
         
    