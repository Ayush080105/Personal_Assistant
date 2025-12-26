# core/auth/google_oauth.py

from google_auth_oauthlib.flow import Flow

# ✅ Backend-controlled scopes
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar",
]

# TEMP: replace with DB later
_GOOGLE_CREDS_STORE = {}


def generate_auth_url(creds: dict, callback_url: str) -> str:
    """
    Generates Google consent screen URL
    (MUST use Flow.authorization_url)
    """
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": creds["client_id"],
                "client_secret": creds["client_secret"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": creds["token_uri"],
                "redirect_uris": [callback_url],
            }
        },
        scopes=SCOPES,
    )

    flow.redirect_uri = callback_url

    auth_url, _ = flow.authorization_url(
        access_type="offline",
        prompt="consent",
    )

    return auth_url


def exchange_code_for_tokens(creds_input: dict, callback_url: str) -> dict:
    """
    Exchanges authorization_code -> access_token + refresh_token
    (Uses SAME Flow config as auth URL)
    """
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": creds_input["client_id"],
                "client_secret": creds_input["client_secret"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": creds_input["token_uri"],
                "redirect_uris": [callback_url],
            }
        },
        scopes=SCOPES,
    )

    flow.redirect_uri = callback_url
    flow.fetch_token(code=creds_input["authorization_code"])

    creds = flow.credentials

    return {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": creds.scopes,
    }


# 🔐 TEMP storage helpers (replace with DB later)

def save_google_creds(user_id: str, creds: dict):
    _GOOGLE_CREDS_STORE[user_id] = creds


def get_google_creds(user_id: str):
    return _GOOGLE_CREDS_STORE.get(user_id)
