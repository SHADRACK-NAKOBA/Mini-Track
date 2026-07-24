"""App configuration, loaded from the environment (and a local .env if present)."""
from dataclasses import dataclass, field
from functools import lru_cache
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_keys: frozenset[str] = field(default_factory=frozenset)
    log_level: str = "INFO"


def _load_api_keys() -> frozenset[str]:
    raw = os.environ.get("MINITRACK_API_KEYS", "")
    return frozenset(key.strip() for key in raw.split(",") if key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings(
        api_keys=_load_api_keys(),
        log_level=os.environ.get("MINITRACK_LOG_LEVEL", "INFO"),
    )
