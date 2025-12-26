import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Google OAuth Test", layout="centered")
st.title("🧪 Personal Assistant – Google OAuth Test")

# --------------------------------------------------
# INIT SESSION STATE
# --------------------------------------------------

if "auth_url" not in st.session_state:
    st.session_state.auth_url = None

# --------------------------------------------------
# 1️⃣ CONNECT GOOGLE
# --------------------------------------------------

st.header("1️⃣ Connect Google Account")

client_id = st.text_input("Google Client ID")
client_secret = st.text_input("Google Client Secret", type="password")
token_uri = st.text_input(
    "Token URI",
    value="https://oauth2.googleapis.com/token"
)

if st.button("Connect Google"):
    if not client_id or not client_secret:
        st.error("Client ID and Secret are required")
    else:
        res = requests.post(
            f"{BACKEND_URL}/connect-google",
            data={
                "client_id": client_id.strip(),
                "client_secret": client_secret.strip(),
                "token_uri": token_uri.strip(),
            },
        )

        if res.status_code == 200:
            data = res.json()
            st.session_state.auth_url = data["auth_url"]
            st.success("Authorization required")
        else:
            st.error(res.text)

# Show auth URL ONLY if it exists
if st.session_state.auth_url:
    st.markdown(
        f"""
        ### 🔗 Step 2: Authorize Google
        [Click here to connect Google]({st.session_state.auth_url})
        """,
        unsafe_allow_html=True,
    )

st.divider()

# --------------------------------------------------
# 2️⃣ CHAT
# --------------------------------------------------

st.header("2️⃣ Chat with Assistant")

message = st.text_input("Enter a message", placeholder="Show my unread emails")

if st.button("Send Message"):
    if not message:
        st.error("Message cannot be empty")
    else:
        res = requests.post(
            f"{BACKEND_URL}/chat",
            data={"message": message},
        )

        if res.status_code == 200:
            st.success("Response")
            st.json(res.json())
        else:
            st.error(res.text)
