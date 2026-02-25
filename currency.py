import requests
import logging
from datetime import datetime, timedelta

CBU_API_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"

# Simple cache system
_rates_cache = {}
_cache_expiry = None

def get_exchange_rates():
    global _rates_cache, _cache_expiry
    
    # Check if cache is still valid
    if _cache_expiry and datetime.now() < _cache_expiry:
        return _rates_cache

    try:
        response = requests.get(CBU_API_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            rates = {}
            for item in data:
                if item['Ccy'] in ['USD', 'EUR']:
                    rates[item['Ccy']] = float(item['Rate'])
            
            _rates_cache = rates
            _cache_expiry = datetime.now() + timedelta(hours=1)
            return rates
    except Exception as e:
        logging.error(f"Error fetching exchange rates: {e}")
    
    return _rates_cache

def convert_to_uzs(amount, currency_code):
    rates = get_exchange_rates()
    rate = rates.get(currency_code.upper())
    
    if rate:
        return amount * rate, rate
    return amount, 1.0
