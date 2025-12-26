from fastapi import FastAPI, Form, HTTPException
from core.graph.graph import build_graph
from core.auth.google_oauth import (
    generate_auth_url,
    exchange_code_for_tokens,
    save_google_creds,
    get_google_creds,
)

# --------------------------------------------------
# APP SETUP
# --------------------------------------------------

app = FastAPI(title="Personal Assistant (LangGraph + Google OAuth)")
assistant_graph = build_graph()

CALLBACK_URL = "http://localhost:8000/auth/google/callback"


# TEMP user handling (replace later)
USER_ID = "demo_user"
PENDING_USER_ID = "demo_user_pending"

# --------------------------------------------------
# 1️⃣ CONNECT GOOGLE
# --------------------------------------------------

@app.post("/connect-google")
def connect_google(
    client_id: str = Form(...),
    client_secret: str = Form(...),
    token_uri: str = Form(...)
):
    if token_uri != "https://oauth2.googleapis.com/token":
        raise HTTPException(
            status_code=400,
            detail="token_uri must be https://oauth2.googleapis.com/token"
        )

    creds = {
        "client_id": client_id,
        "client_secret": client_secret,
        "token_uri": token_uri,
    }

    auth_url = generate_auth_url(creds, CALLBACK_URL)

    # Store pending creds (DO NOT restart server after this)
    save_google_creds(PENDING_USER_ID, creds)

    return {
        "status": "authorization_required",
        "auth_url": auth_url,
        "message": "Open this URL once to connect your Google account"
    }

# --------------------------------------------------
# 2️⃣ GOOGLE OAUTH CALLBACK (FIXED)
# --------------------------------------------------

@app.get("/auth/google/callback")
def google_callback(code: str):
    try:
        pending_creds = get_google_creds(PENDING_USER_ID)

        if not pending_creds:
            return {
                "error": "Pending credentials not found",
                "hint": "Do NOT restart backend between /connect-google and consent"
            }

        pending_creds["authorization_code"] = code

        final_creds = exchange_code_for_tokens(
            pending_creds,
            CALLBACK_URL
        )

        save_google_creds(USER_ID, final_creds)

        return {
            "status": "connected",
            "message": "Google account connected successfully. You can now use the assistant."
        }

    except Exception as e:
        return {
            "error": "OAuth callback failed",
            "details": str(e)
        }

# --------------------------------------------------
# 3️⃣ CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat")
def chat(message: str = Form(...)):
    google_creds = get_google_creds(USER_ID)

    if not google_creds:
        raise HTTPException(
            status_code=401,
            detail="Google not connected. Call /connect-google first."
        )

    state = {
        "user_input": message,
        "google_creds": google_creds,
    }

    result = assistant_graph.invoke(state)

    return {
        "response": result.get("response"),
        "intent": result.get("intent"),
        "tool_used": result.get("tool_to_call"),
    }
