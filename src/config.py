"""Application configuration and environment validation."""

from dataclasses import dataclass
import logging
import os

from dotenv import load_dotenv


logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure basic application logging without exposing sensitive values."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@dataclass(frozen=True)
class AppConfig:
    """Validated application configuration loaded from environment variables."""

    gemini_api_key: str
    gemini_model: str = "gemini-1.5-flash"
    llm_timeout_seconds: int = 60


def load_config() -> AppConfig:
    """Load and validate required environment variables."""

    configure_logging()
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.error("Missing required environment variable: GEMINI_API_KEY")
        raise ValueError("GEMINI_API_KEY is required. Set it in your .env file.")

    timeout_raw = os.getenv("LLM_TIMEOUT_SECONDS", "60").strip()
    try:
        timeout_seconds = int(timeout_raw)
    except ValueError as exc:
        logger.error("Invalid LLM_TIMEOUT_SECONDS value")
        raise ValueError("LLM_TIMEOUT_SECONDS must be an integer.") from exc

    if timeout_seconds <= 0:
        logger.error("LLM_TIMEOUT_SECONDS must be greater than zero")
        raise ValueError("LLM_TIMEOUT_SECONDS must be greater than zero.")

    return AppConfig(
        gemini_api_key=api_key,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()
        or "gemini-1.5-flash",
        llm_timeout_seconds=timeout_seconds,
    )
