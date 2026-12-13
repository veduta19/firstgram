
import os
from fastapi import FastAPI
from supabase import create_client, Client

app = FastAPI(title="VedBet API")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

supabase: Client | None = None

if SUPABASE_URL and SUPABASE_SECRET_KEY:
    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_SECRET_KEY
    )


@app.get("/")
def home():
    return {
        "status": "online",
        "message": "VedBet server is running!"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/database-status")
def database_status():
    if supabase is None:
        return {
            "status": "error",
            "message": "Supabase configuration is missing"
        }

    try:
        supabase.table("profiles").select(
            "id"
        ).limit(1).execute()

        return {
            "status": "connected",
            "message": "Supabase connection successful!"
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }

