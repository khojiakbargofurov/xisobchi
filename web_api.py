from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import get_transactions, get_balance, get_limits
from advice import generate_health_summary
import uvicorn
import logging
import os

# Configure logging for API
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(level=getattr(logging, LOG_LEVEL))
logger = logging.getLogger(__name__)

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
    try:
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
            
        return JSONResponse(
            content={
                "balance": balance,
                "total_income": total_income,
                "total_expense": total_expense,
                "categories": categories,
                "recent": recent
            },
            headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"}
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard data for {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/api/health/{user_id}")
async def get_health_report(user_id: int, lang: str = "uz"):
    report = generate_health_summary(user_id, lang)
    return {"report": report}

# Serve the frontend files
app.mount("/", StaticFiles(directory="webapp", html=True), name="webapp")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
