from extract_to_raw import extract_data
from transform_to_clean import transform_data

from datetime import datetime

def run():
    try:
        extract_data() 
        
        transform_data() 
        
        print("ETL muvaffaqiyatli tugadi!")

    except Exception as e:
        error_message = f"Xatolik yuz berdi: {e}"
        print(error_message)
        
        # Xatoni log fayliga yozib qo'yamiz
        with open("logs/etl_log.txt", "a") as f:
            f.write(f"[{datetime.now()}] {error_message}\n")


run()