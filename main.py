import json
from urllib.parse import urlencode
import os
import requests
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv
app = FastAPI()
load_dotenv()

APP_ID = os.getenv("APP_ID")
APP_SECRET = os.getenv("APP_SECRET")

REDIRECT_URI = "https://unexceptable-festally-gillian.ngrok-free.dev/callback"

TOKEN_FILE = "instagram_accounts.json"

def load_accounts():
    try:
        with open(TOKEN_FILE) as f:
            return json.load(f)
    except:
        return []


def save_accounts(accounts):
    with open(TOKEN_FILE, "w") as f:
        json.dump(accounts, f, indent=2)

@app.get("/login")
def login():

    params = {
        "client_id": APP_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": "instagram_business_basic,instagram_business_manage_messages,instagram_business_manage_comments,instagram_business_content_publish"
    }

    auth_url = "https://www.instagram.com/oauth/authorize?" + urlencode(params)

    return RedirectResponse(auth_url)

@app.get("/callback")
def callback(request: Request):
    code = request.query_params.get("code")
    if not code:
        return {"error": "Authorization failed"}

    code = code.split("#")[0].strip()

    payload = {
        "client_id": APP_ID,
        "client_secret": APP_SECRET,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
        "code": code
    }
    response = requests.post(
        "https://api.instagram.com/oauth/access_token",
        data=payload
    )

    token_data = response.json()

    if response.status_code != 200:
        return {"error": "Instagram API error", "details": token_data}

    access_token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    return token_data

@app.get("/accounts")
def accounts():
    return load_accounts()


@app.get("/ping")
def ping():
    return {"message": "pong"}