

import os
import hmac
import hashlib
import json
import time

from urllib.parse import parse_qsl

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client

app = FastAPI(title="VedBet API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://veduta19.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

supabase = None

if SUPABASE_URL and SUPABASE_SECRET_KEY:
    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_SECRET_KEY
    )


class TelegramAuth(BaseModel):
    init_data: str
class BetRequest(BaseModel):
    init_data: str
    match_id: str
    match_name: str
    selection: str
    odds: float
    stake: int

def verify_telegram_data(init_data):
    if not BOT_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="Bot configuration missing"
        )

    values = dict(parse_qsl(init_data))

    received_hash = values.pop("hash", None)

    if not received_hash:
        raise HTTPException(
            status_code=401,
            detail="Invalid Telegram data"
        )

    data_check_string = "\n".join(
        f"{key}={value}"
        for key, value in sorted(values.items())
    )

    secret_key = hmac.new(
        b"WebAppData",
        BOT_TOKEN.encode(),
        hashlib.sha256
    ).digest()

    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode(),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        calculated_hash,
        received_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Telegram verification failed"
        )

    auth_date = int(values.get("auth_date", 0))

    if time.time() - auth_date > 86400 or auth_date > time.time() + 60:
        raise HTTPException(
            status_code=401,
            detail="Telegram data expired"
        )

    user = json.loads(values.get("user", "{}"))

    if not user.get("id"):
        raise HTTPException(
            status_code=401,
            detail="Telegram user not found"
        )

    return user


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
        return {"status": "error"}

    try:
        supabase.table("profiles").select(
            "id"
        ).limit(1).execute()

        return {"status": "connected"}

    except Exception:
        return {"status": "error"}


@app.post("/auth/telegram")
def telegram_login(data: TelegramAuth):
    if supabase is None:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    user = verify_telegram_data(data.init_data)

    telegram_id = user["id"]
    username = user.get("username")

    try:
        result = (
            supabase.table("profiles")
            .select("*")
            .eq("telegram_id", telegram_id)
            .limit(1)
            .execute()
        )

        if result.data:
            profile = result.data[0]
        else:
            try:
                supabase.table("profiles").insert({
                    "telegram_id": telegram_id,
                    "username": username
                }).execute()
            except Exception:
                pass

            result = (
                supabase.table("profiles")
                .select("*")
                .eq("telegram_id", telegram_id)
                .limit(1)
                .execute()
            )

            if not result.data:
                raise HTTPException(
                    status_code=500,
                    detail="Profile creation failed"
                )

            profile = result.data[0]

        return {
            "status": "success",
            "profile": {
                "id": profile["id"],
                "telegram_id": profile["telegram_id"],
                "username": profile["username"],
                "balance": profile["balance"]
            }
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


@app.post("/bets/place")
def place_bet(data: BetRequest):
    if supabase is None:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    user = verify_telegram_data(data.init_data)
    telegram_id = user["id"]

    if data.stake <= 0 or data.odds < 1:
        raise HTTPException(
            status_code=400,
            detail="Invalid stake or odds"
        )

    try:
        profile_result = (
            supabase.table("profiles")
            .select("id")
            .eq("telegram_id", telegram_id)
            .limit(1)
            .execute()
        )

        if not profile_result.data:
            raise HTTPException(
                status_code=404,
                detail="Profile not found"
            )

        profile_id = profile_result.data[0]["id"]

        result = supabase.rpc(
            "place_virtual_bet",
            {
                "p_user_id": profile_id,
                "p_match_id": data.match_id,
                "p_match_name": data.match_name,
                "p_selection": data.selection,
                "p_odds": data.odds,
                "p_stake": data.stake
            }
        ).execute()

        return result.data

    except HTTPException:
        raise

    except Exception as error:
        if "Insufficient balance" in str(error):
            raise HTTPException(
                status_code=400,
                detail="Insufficient balance"
            )

        raise HTTPException(
            status_code=500,
            detail="Bet placement failed"
        )
