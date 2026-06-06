import pandas as pd 
import requests
import json
from datetime import datetime
from sqlalchemy import create_engine
from deep_translator import GoogleTranslator  # pip install deep-translator

from config import api_url, path



def extract_data():
    responce = requests.get(api_url)



    Currency = responce.json()


    raw_currency_rates = []

    for i in Currency:
        raw_currency_rates.append({
            "raw_id" : i.get("id"),
            "ccy" : i.get("Ccy"),
            "ccy_nm_uz" : i.get("CcyNm_UZ"),
            "ccy_nm_ru" : i.get("CcyNm_RU"),
            "ccy_nm_en" : i.get("CcyNm_EN"),
            "nominal" : i.get("Nominal"),
            "rate" : i.get("Rate"),
            "diff" : i.get("Diff"),
            "date" : i.get("Date"),
            "loaded_at" : datetime.now(),
            "source_system" : str(Currency),
            "raw_json" : str(i)
        })


    raw_currency_rate_data = pd.DataFrame(raw_currency_rates)






    engine = create_engine(path)

    raw_currency_rate_data.to_sql(name="raw_currency_rates", if_exists="replace", con=engine, index=False) 

    return raw_currency_rate_data 



