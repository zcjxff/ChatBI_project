from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"缺少环境变量：{name}")
    return value


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_version: str
    mysql_host: str
    mysql_port: int
    mysql_database: str
    mysql_user: str
    mysql_password: str


@dataclass(frozen=True)
class LLMSettings:
    model: str
    api_key: str


@dataclass(frozen=True)
class ChatBIDatabaseSettings:
    host: str
    port: int
    database: str
    user: str
    password: str


def load_settings() -> Settings:
    load_dotenv(ENV_FILE)
    return Settings(
        app_name="CommerceLens API",
        app_version="0.1.0",
        mysql_host=required_env("MYSQL_HOST"),
        mysql_port=int(required_env("MYSQL_PORT")),
        mysql_database=required_env("MYSQL_DATABASE"),
        mysql_user=required_env("MYSQL_USER"),
        mysql_password=required_env("MYSQL_PASSWORD"),
    )


def load_llm_settings() -> LLMSettings:
    load_dotenv(ENV_FILE)
    return LLMSettings(
        model=os.getenv("DASHSCOPE_MODEL", "qwen3.7-plus"),
        api_key=required_env("DASHSCOPE_API_KEY"),
    )


def load_chatbi_database_settings() -> ChatBIDatabaseSettings:
    load_dotenv(ENV_FILE)
    return ChatBIDatabaseSettings(
        host=required_env("MYSQL_HOST"),
        port=int(required_env("MYSQL_PORT")),
        database=required_env("MYSQL_DATABASE"),
        user=required_env("CHATBI_MYSQL_USER"),
        password=required_env("CHATBI_MYSQL_PASSWORD"),
    )


settings = load_settings()
