import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "AI Freelance Business Opportunity Discovery & Outreach Agent"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # LLM Settings
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "mock")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "")

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./sql_app.db")

    # Providers
    SEARCH_PROVIDER: str = os.getenv("SEARCH_PROVIDER", "mock")
    EMAIL_PROVIDER: str = os.getenv("EMAIL_PROVIDER", "mock")

settings = Settings()
