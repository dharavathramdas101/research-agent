import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REPORTS_DIR = OUTPUTS_DIR / "reports"
MEMORY_DIR = OUTPUTS_DIR / "memory"


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    tavily_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"
    langchain_api_key: str | None = None
    langchain_tracing_v2: str = "false"
    langchain_project: str = "research-agent"
    redis_url: str = "redis://localhost:6379/0"
    api_key: str = "dev-key"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv(PROJECT_ROOT / ".env")

    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    tavily_api_key = os.getenv("TAVILY_API_KEY", "").strip()

    missing = []
    if not groq_api_key:
        missing.append("GROQ_API_KEY")
    if not tavily_api_key:
        missing.append("TAVILY_API_KEY")
    if missing:
        raise ConfigError(f"Missing required environment variable(s): {', '.join(missing)}")

    return Settings(
        groq_api_key=groq_api_key,
        tavily_api_key=tavily_api_key,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip(),
        langchain_api_key=os.getenv("LANGCHAIN_API_KEY"),
        langchain_tracing_v2=os.getenv("LANGCHAIN_TRACING_V2", "false"),
        langchain_project=os.getenv("LANGCHAIN_PROJECT", "research-agent"),
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0").strip(),
        api_key=os.getenv("API_KEY", "dev-key").strip(),
    )
