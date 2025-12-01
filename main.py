from fastapi import FastAPI, Query
from typing import Optional
import pandas as pd

# Create FastAPI application
app = FastAPI(
    title="Subscription Database API",
    description="Serves data from Subscription Dataset.xlsx",
    version="1.0.0",
)

# Excel filename must match exactly what is uploaded to GitHub
EXCEL_PATH = "Subscription Dataset.xlsx"

# Load Excel data once when the app starts
try:
    df = pd.read_excel(EXCEL_PATH, header=0)  # adjust header row later if needed
    df.columns = [str(c).strip() for c in df.columns]  # clean column names
    load_error = None
except Exception as e:
    df = None
    load_error = str(e)


@app.get("/")
def root():
    """
    Root endpoint to verify API and Excel loading.
    """
    if load_error:
        return {
            "status": "error",
            "detail": load_error,
            "file": EXCEL_PATH
        }
    return {"status": "ok", "rows_loaded": len(df)}


@app.get("/accounts")
def list_accounts(
    state: Optional[str] = None,
    city: Optional[str] = None,
    limit: int = 50
):
    """
    Return accounts with optional filtering by State or City.
    """
    if df is None:
        return {"error": f"Excel failed to load: {load_error}"}

    data = df.copy()

    if state and "State" in data.columns:
        data = data[data["State"].astype(str).str.upper() == state.upper()]

    if city and "City" in data.columns:
        data = data[data["City"].astype(str).str.upper() == city.upper()]

    return data.head(limit).to_dict(orient="records")


@app.get("/accounts/{vip_outlet_id}")
def get_account_by_vip(vip_outlet_id: int):
    """
    Return a single account using VIP Outlet ID.
    """
    if df is None:
        return {"error": f"Excel failed to load: {load_error}"}

    vip_col = "VIP Outlet ID"
    if vip_col not in df.columns:
        return {"error": f"Column '{vip_col}' not found in dataset"}

    subset = df[df[vip_col] == vip_outlet_id]

    if subset.empty:
        return {"error": f"No record found for VIP Outlet ID: {vip_outlet_id}"}

    return subset.iloc[0].to_dict()
