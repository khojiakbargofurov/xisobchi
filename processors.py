import re

# Predfined categories relevant to Uzbekistan
CATEGORIES = {
    "ovqat": ["ovqat", "restoran", "kafe", "oshxona", "food", "lunch", "dinner", "tushlik", "non", "osh", "somsa", "shashlik", "choyxona", "еда", "ресторан", "кафе", "обед", "ужин", "завтрак"],
    "transport": ["taksi", "benzin", "avtobus", "metro", "yandex", "taxi", "fuel", "metan", "propan", "zapravka", "ekap", "такси", "бензин", "автобус", "метро", "заправка"],
    "bozor": ["bozor", "meva", "sabzavot", "market", "korzinka", "havas", "grocery", "do'kon", "magazin", "supermarket", "makro", "baraka", "рынок", "магазин", "фрукты", "овощи"],
    "kommunal": ["svet", "gaz", "suv", "musor", "kvartplata", "utilities", "o'zsuv", "o'ztrans", "maishiy", "kredit", "svetga", "gazga", "suvga", "коммуналка", "свет", "газ", "вода"],
    "aloqa": ["paynet", "beeline", "ucell", "uzmobile", "mobiuz", "internet", "aloqa", "megabayt", "tarif", "simkarta", "интернет", "связь", "билайн"],
    "ko'ngilochar": ["kino", "teatr", "bog'", "park", "entertainment", "game", "o'yin", "playstation", "kino", "кино", "театр", "парк", "игра"],
    "daromad": ["oylik", "kirim", "maosh", "oldim", "keldi", "daromad", "bonus", "salary", "income", "tushum", "award", "приход", "доход", "зарплата", "получил", "пришло"],
}

INCOME_KEYWORDS = CATEGORIES["daromad"]

def parse_transaction(text: str):
    """
    Parses strings like "10 000 non", "10$ lunch", "20 euro taksi", "salary 500$"
    Returns (amount, category, currency, trans_type)
    """
    text_lower = text.lower()
    
    # Clean up formatted numbers like 1.000.000 or 1 000 000
    # We look for a pattern that might be a price before stripping spaces
    # Example: "1 000 000 non" -> "1000000 non"
    clean_text = re.sub(r'(\d)\s+(\d)', r'\1\2', text_lower)
    clean_text = re.sub(r'(\d),(\d{3})', r'\1\2', clean_text)
    clean_text = re.sub(r'(\d)\.(\d{3})', r'\1\2', clean_text)
    
    # Handle text multipliers like "ming", "mln" (1.5 mln -> 1500000)
    clean_text = re.sub(r'(\d+(?:\.\d+)?)\s*(ming|тысяч|т|k)\b', lambda m: str(float(m.group(1)) * 1000), clean_text)
    clean_text = re.sub(r'(\d+(?:\.\d+)?)\s*(mln|million|миллион|млн|m)\b', lambda m: str(float(m.group(1)) * 1000000), clean_text)
    clean_text = re.sub(r'(\d+(?:\.\d+)?)\s*(milliard|mlrd|миллиард|млрд|b)\b', lambda m: str(float(m.group(1)) * 1000000000), clean_text)
    
    # Extract numbers
    numbers = re.findall(r'\d+(?:\.\d+)?', clean_text)
    if not numbers:
        return None, None, None, None
    
    amount = float(numbers[0])
    
    # Detect currency
    currency = "UZS"
    if "$" in text_lower or "usd" in text_lower:
        currency = "USD"
    elif "€" in text_lower or "euro" in text_lower:
        currency = "EUR"

    # Detect type
    trans_type = "expense"
    if any(kw in text_lower for kw in INCOME_KEYWORDS):
        trans_type = "income"

    # Simple keyword matching for categorization
    category = "boshqa"
    if trans_type == "income":
        category = "daromad"
    else:
        for cat, keywords in CATEGORIES.items():
            if any(kw in text_lower for kw in keywords):
                category = cat
                break
            
    return amount, category, currency, trans_type

def get_cultural_context(category):
    tips = {
        "bozor": "Chorsu yoki Oloy kabi mahalliy bozorlarda xarid qilish supermarketlardan ko'ra arzonroq tushishi mumkin, ayniqsa savdolashsangiz.",
        "ovqat": "Kafe xarajatlarini tejash uchun ko'proq uydan 'tushlik' olib kelishga harakat qiling.",
        "kommunal": "Energiya tejovchi LED lampalardan foydalanish va hisoblagichlarni kuzatib borish kommunal to'lovlarni kamaytiradi.",
        "transport": "Yaqin masofalarga Yandex taksi o'rniga metro yoki avtobusdan foydalanishni ko'rib chiqing.",
        "aloqa": "Internet trafikni tejash uchun mobil operatoringizda 'cheksiz ijtimoiy tarmoqlar' paketlari bor-yo'qligini tekshiring."
    }
    return tips.get(category, "Har bir kichik tejov sizni maqsadingizga yaqinlashtiradi!")
