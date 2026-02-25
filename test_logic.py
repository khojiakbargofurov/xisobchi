from database import init_db, add_transaction, get_transactions
from processors import parse_transaction
from advice import generate_health_summary
import os

def test_everything():
    print("🚀 Starting Logic Verification...")
    
    # 1. Test Database
    if os.path.exists("finance_bot.db"):
        os.remove("finance_bot.db")
    init_db()
    
    # 2. Test Parser
    test_cases = [
        ("10000 non", 10000, "boshqa", "expense"),
        ("taksi uchun 15000", 15000, "transport", "expense"),
        ("oylik 5000000", 5000000, "daromad", "income"),
    ]
    
    user_id = 999
    for text, expected_amount, expected_cat, expected_type in test_cases:
        amount, category, currency, trans_type = parse_transaction(text)
        print(f"Text: '{text}' -> Parsed: {amount} {currency}, Category: {category}, Type: {trans_type}")
        assert amount == expected_amount
        assert trans_type == expected_type
        add_transaction(user_id, trans_type, amount, category, text)
        
    # 3. Test Summary Logic
    summary = generate_health_summary(user_id)
    print("\nGenerated Summary:\n", summary)
    
    print("\n✅ Verification Complete!")

if __name__ == "__main__":
    test_everything()
