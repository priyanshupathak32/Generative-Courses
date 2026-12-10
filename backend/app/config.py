import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.groq_api_key = self._require("GROQ_API_KEY")
        self.groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.database_url = os.getenv("DATABASE_URL")
        self.max_generation_retries = int(os.getenv("MAX_GENERATION_RETRIES", "3"))
        self.supabase_url = self._require("SUPABASE_URL")
        self.supabase_anon_key = self._require("SUPABASE_ANON_KEY")

    @staticmethod
    def _require(key: str) -> str:
        value = os.getenv(key)
        if not value:
            raise RuntimeError(f"Missing required environment variable: {key}")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()