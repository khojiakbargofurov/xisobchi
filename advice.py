from database import get_transactions, get_balance, get_limits
from strings import get_str
from datetime import datetime

def generate_health_summary(user_id, lang="uz"):
    incomes = get_transactions(user_id, type='income', period='monthly')
    expenses = get_transactions(user_id, type='expense', period='monthly')
    
    if not incomes and not expenses:
        return get_str("no_expenses", lang)
    
    total_income = sum(item[1] for item in incomes)
    total_expense = sum(item[1] for item in expenses)
    balance = get_balance(user_id)
    
    summary = get_str("summary_header", lang)
    summary += f"💰 **{get_str('balance', lang)}**: {balance:,.0f} so'm\n"
    summary += f"📈 **{get_str('total_income', lang)}**: {total_income:,.0f} so'm\n"
    summary += f"📉 **{get_str('total_expense', lang)}**: {total_expense:,.0f} so'm\n\n"
    
    if expenses:
        summary += get_str("summary_categories", lang)
        for category, amount in sorted(expenses, key=lambda x: x[1], reverse=True)[:3]:
            percentage = (amount / total_expense) * 100 if total_expense > 0 else 0
            summary += f"- **{category.capitalize()}**: {amount:,.0f} so'm ({percentage:.1f}%)\n"
    
    summary += get_str("summary_status", lang)
    if total_expense > total_income and total_income > 0:
        summary += "🔴 " + get_str("summary_spent_high", lang)
    else:
        summary += "🟢 " + get_str("summary_spent_normal", lang)
        
    return summary

def generate_dashboard(user_id, lang="uz"):
    balance = get_balance(user_id)
    limits = get_limits(user_id)
    
    # Monthly totals
    monthly_incomes = get_transactions(user_id, type='income', period='monthly')
    monthly_expenses = get_transactions(user_id, type='expense', period='monthly')
    total_income = sum(item[1] for item in monthly_incomes)
    total_expense = sum(item[1] for item in monthly_expenses)
    
    expense_dict = {cat.lower(): amt for cat, amt in monthly_expenses}
    
    dashboard = f"📊 **{get_str('dashboard_title', lang)}**\n\n"
    dashboard += f"💵 **{get_str('balance', lang)}**: {balance:,.0f} so'm\n"
    dashboard += f"📈 **{get_str('this_month', lang)}**: +{total_income:,.0f} / -{total_expense:,.0f}\n\n"
    
    # Top 3 categories
    if monthly_expenses:
        dashboard += f"📂 **{get_str('top_spending', lang)}**:\n"
        for category, amount in sorted(monthly_expenses, key=lambda x: x[1], reverse=True)[:3]:
            percent = (amount / total_expense) * 100 if total_expense > 0 else 0
            dashboard += f"- {category.capitalize()}: {amount:,.0f} ({percent:.1f}%)\n"
        dashboard += "\n"

    # Limits
    if limits:
        dashboard += f"🛡 **{get_str('limits_title', lang)}**:\n"
        for category, limit_amt in limits:
            current_amt = expense_dict.get(category.lower(), 0)
            percent = (current_amt / limit_amt) * 100 if limit_amt > 0 else 0
            
            # Progress bar
            filled = int(percent / 10)
            bar = "🟦" * min(filled, 10) + "⬜" * max(0, 10 - filled)
            if percent >= 100:
                bar = "🟥" * 10
            elif percent >= 80:
                bar = "🟧" * filled + "⬜" * (10 - filled)
                
            dashboard += f"📍 **{category.capitalize()}**: {current_amt:,.0f} / {limit_amt:,.0f}\n{bar} ({percent:.1f}%)\n"
        dashboard += "\n"
            
    # Recent transactions
    from database import get_recent_transactions
    recent = get_recent_transactions(user_id, limit=3)
    if recent:
        dashboard += f"🕒 **{get_str('recent_ops', lang)}**:\n"
        for t_type, amount, cat, ts, desc in recent:
            icon = "➕" if t_type == 'income' else "➖"
            date_str = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").strftime("%H:%M")
            dashboard += f"{icon} {amount:,.0f} | {cat.capitalize()} ({date_str})\n"
    elif not monthly_expenses and not monthly_incomes:
        if lang == "uz":
            dashboard += "\n📝 **Boshlash uchun ko'rsatma:**\n"
            dashboard += "1. Xarajatni yozing: `15000 tushlik`\n"
            dashboard += "2. Daromadni yozing: `5 mln oylik tushum`\n\n"
            dashboard += "💡 *Ma'lumotlar qo'shilgach, bu yerda grafiklar va tahlillar paydo bo'ladi!*"
        else:
            dashboard += "\n📝 **Инструкция по началу:**\n"
            dashboard += "1. Запишите расход: `15000 обед`\n"
            dashboard += "2. Запишите доход: `2.5 млн зарплата`\n\n"
            dashboard += "💡 *Как только появятся данные, здесь будут графики и аналитика!*"
            
        
    return dashboard

def get_saving_tips(user_id, lang="uz"):
    expenses = get_transactions(user_id, type='expense', period='monthly')
    if not expenses:
        return [get_str("no_tips", lang)]
    
    tips = []
    cultural_tips = get_str("cultural_tips", lang)
    
    # Suggest tips based on top categories
    for category, _ in sorted(expenses, key=lambda x: x[1], reverse=True)[:2]:
        tips.append(cultural_tips.get(category, get_str("tip_default", lang)))
    
    # Generic tips
    tips.append(get_str("generic_tip_1", lang))
    tips.append(get_str("generic_tip_2", lang))
    
    return tips[:5]
