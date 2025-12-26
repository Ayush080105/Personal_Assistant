import os
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv

load_dotenv()

llm = AzureChatOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),          # ✅ FIXED
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"), # ✅ base endpoint only
    deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT"),  # ✅ deployment name
    api_version="2025-01-01-preview",
)
