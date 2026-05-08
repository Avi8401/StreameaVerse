import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    DEBUG = os.getenv("FLASK_ENV", "production").lower() == "development"
    PORT = int(os.getenv("PORT", "8000"))
    API_CORS_ORIGINS = [origin.strip() for origin in os.getenv("API_CORS_ORIGINS", "").split(",") if origin.strip()]

    USE_IN_MEMORY_SERVICES = os.getenv("USE_IN_MEMORY_SERVICES", "false").lower() == "true"

    AZURE_STORAGE_ACCOUNT_NAME = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "")
    AZURE_STORAGE_CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME", "media-assets")
    AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")

    COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "")
    COSMOS_DATABASE_NAME = os.getenv("COSMOS_DATABASE_NAME", "multimedia-db")
    COSMOS_CONTAINER_NAME = os.getenv("COSMOS_CONTAINER_NAME", "assets")
    COSMOS_KEY = os.getenv("COSMOS_KEY", "")

    APPINSIGHTS_CONNECTION_STRING = os.getenv("APPINSIGHTS_CONNECTION_STRING", "")
