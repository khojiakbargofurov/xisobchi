import re

# Predfined categories relevant to Uzbekistan
CATEGORIES = {
    "ovqat": ["ovqat", "restoran", "kafe", "oshxona", "food", "lunch", "dinner", "tushlik", "non"],
    "transport": ["taksi", "benzin", "avtobus", "metro", "yandex", "taxi", "fuel", "metan", "propan"],
    "bozor": ["bozor", "meva", "sabzavot", "market", "korzinka", "havas", "grocery", "do'kon", "magazin"],
    "kommunal": ["svet", "gaz", "suv", "musor", "kvartplata", "utilities", "o'zsuv", "o'ztrans", "maishiy"],
    "aloqa": ["paynet", "beeline", "ucell", "uzmobile", "mobiuz", "internet", "aloqa", "megabayt"],
    "ko'ngilochar": ["kino", "teatr", "bog'", "park", "entertainment", "game", "o'yin"],
    "daromad": ["oylik", "kirim", "maosh", "oldim", "keldi", "daromad", "bonus", "salary", "income"],
    "boshqa": []
}

INCOME_KEYWORDS = ["oylik", "kirim", "maosh", "oldim", "keldi", "daromad", "bonus", "salary", "income", "tushum", "приход", "доход", "зарплата", "получил", "пришло"]
INCOME_KEYWORDS = ["oylik", "kirim", "maosh", "oldim", "keldi", "daromad", "bonus", "salary", "income", "tushum", "приход", "доход", "зарплата", "получил", "пришло"]

def parse_transaction(text: str):
    """
    Parses strings like "10000 non", "10$ lunch", "20 euro taksi", "salary 500$"
    Returns (amount, category, currency, type, is_debt, person)
    """
    text_lower = text.lower()
    
    # Extract numbers
    numbers = re.findall(r'\d+', text)
    if not numbers:
        return None, None, None, None, False, None
    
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
