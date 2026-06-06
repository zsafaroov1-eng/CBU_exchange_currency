import pandas as pd 
import requests
import json
from datetime import datetime
from sqlalchemy import create_engine
from deep_translator import GoogleTranslator  # pip install deep-translator

from extract_to_raw import extract_data
from config import path


def transform_data():
    clean_currency_rates_data = extract_data()




    clean_currency_rates_data.drop_duplicates(inplace=True)

    clean_currency_rates_data["nominal"] = clean_currency_rates_data["nominal"].astype("int")
    clean_currency_rates_data["rate"] = clean_currency_rates_data["rate"].astype("float")
    clean_currency_rates_data["diff"] = clean_currency_rates_data["diff"].astype("float")
    clean_currency_rates_data["date"] = pd.to_datetime(clean_currency_rates_data["date"])
    clean_currency_rates_data["date"] = clean_currency_rates_data["date"].dt.strftime("%Y-%d-%m")
    clean_currency_rates_data["date"] = pd.to_datetime(clean_currency_rates_data["date"])




    clean_currency_rates_data["rate_per_unit"] = clean_currency_rates_data["rate"]/clean_currency_rates_data["nominal"]



    clean_currency_rates_data["change_direction"] = clean_currency_rates_data["diff"].apply(
        lambda x: "Increased" if x > 0 else ("Decreased" if x < 0 else "No Change")
    )



    translator_uz_to_en = GoogleTranslator(source='uz', target='en')
    translator_ru_to_en = GoogleTranslator(source='ru', target='en')

    def translate_en_name(x):
        
        if pd.notna(x['ccy_nm_en']):
            return x['ccy_nm_en']
        
        if pd.notna(x['ccy_nm_uz']):
            try:
                return translator_uz_to_en.translate(x['ccy_nm_uz'])
            except Exception:
                pass
                
        if pd.notna(x['ccy_nm_ru']):
            try:
                return translator_ru_to_en.translate(x['ccy_nm_ru'])
            except Exception:
                pass
                
        return None

    clean_currency_rates_data["currency_name"] = clean_currency_rates_data.apply(translate_en_name, axis=1)





    clean_currency_rates_data["is_appreciated"] = clean_currency_rates_data["diff"].apply(
        lambda x: "Yes" if x > 0 else ("No" if x < 0 else "No change")
    )

    clean_currency_rates_data["is_depreciated"] = clean_currency_rates_data["diff"].apply(
        lambda x: "Yes" if x < 0 else ("No" if x > 0 else "No change")
    )



    clean_currency_rates_data["currency_name"].dropna(inplace=True)



    clean_currency_rates_data = clean_currency_rates_data.rename(
        columns={"raw_id" : "clean_id", "ccy" : "currency_code", "rate" : "rate_uzs", "diff" : "diff_uzs", "date" : "rate_date"}
    )



    clean_currency_rates_data = clean_currency_rates_data[["clean_id", "currency_code", "currency_name", "nominal", "rate_uzs", "diff_uzs", "rate_date", "loaded_at", "rate_per_unit", "change_direction", "is_appreciated", "is_depreciated"]]




    engine = create_engine(path)

    clean_currency_rates_data.to_sql(name="clean_currency_rates", if_exists="replace", con=engine, index=False)



