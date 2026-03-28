from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Literal
import os

import yaml
from pydantic import AnyHttpUrl, BaseModel, ValidationError


class Environment(str, Enum):
    LOCAL = "local"
    TEST = "test"
    PROD = "prod"


class AppSettings(BaseModel):
    app_name: str = "algo-service"
    app_env: Environment = Environment.LOCAL

    dependency_service_base_url: AnyHttpUrl
    model_store_url: AnyHttpUrl

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


Settings = AppSettings

_CONFIG_DIR = Path(__file__).parent


def _detect_env() -> Environment:
    raw = os.getenv("APP_APP_ENV", Environment.LOCAL.value)
    try:
        return Environment(raw)
    except ValueError:
        return Environment.LOCAL


def _load_yaml_for_env(env: Environment) -> dict:
    path = _CONFIG_DIR / f"{env.value}.yml"
    if not path.exists():
        raise FileNotFoundError(f"Config file not found for env '{env.value}': {path}")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid config format in {path}, expected a mapping.")
    return data


def _apply_env_overrides(env: Environment, data: dict) -> dict:
    overrides: dict[str, str] = {}
    if "APP_DEPENDENCY_SERVICE_BASE_URL" in os.environ:
        overrides["dependency_service_base_url"] = os.environ["APP_DEPENDENCY_SERVICE_BASE_URL"]
    if "APP_MODEL_STORE_URL" in os.environ:
        overrides["model_store_url"] = os.environ["APP_MODEL_STORE_URL"]
    if "APP_LOG_LEVEL" in os.environ:
        overrides["log_level"] = os.environ["APP_LOG_LEVEL"]

    merged = {**data, **overrides}
    merged.setdefault("app_name", "algo-service")
    merged["app_env"] = env
    return merged


@lru_cache
def get_settings() -> AppSettings:
    env = _detect_env()
    raw = _load_yaml_for_env(env)
    merged = _apply_env_overrides(env, raw)
    try:
        return AppSettings.model_validate(merged)
    except ValidationError as exc:
        raise RuntimeError(f"Invalid configuration for env '{env.value}': {exc}") from exc

