from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import get_transactions, get_balance, get_limits
from advice import generate_health_summary
import uvicorn

app = FastAPI()

# Enable CORS for the Telegram Web App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/dashboard/{user_id}")
async def get_dashboard_data(user_id: int):
    balance = get_balance(user_id)
    monthly_incomes = get_transactions(user_id, type='income', period='monthly')
    monthly_expenses = get_transactions(user_id, type='expense', period='monthly')
    
    total_income = sum(item[1] for item in monthly_incomes)
    total_expense = sum(item[1] for item in monthly_expenses)
    
    # Category breakdown
    categories = []
    for cat, amount in monthly_expenses:
        categories.append({"name": cat.capitalize(), "amount": amount})
    
    # Recent transactions
    from database import get_recent_transactions
    recent_raw = get_recent_transactions(user_id, limit=5)
    recent = []
    for t_type, amount, cat, ts, desc in recent_raw:
        recent.append({
            "type": t_type,
            "amount": amount,
            "category": cat.capitalize(),
            "timestamp": ts,
            "description": desc
        })
        
    return {
        "balance": balance,
        "total_income": total_income,
        "total_expense": total_expense,
        "categories": categories,
        "recent": recent
    }

@app.get("/api/health/{user_id}")
async def get_health_report(user_id: int, lang: str = "uz"):
    report = generate_health_summary(user_id, lang)
    return {"report": report}

# Serve the frontend files
app.mount("/", StaticFiles(directory="webapp", html=True), name="webapp")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
