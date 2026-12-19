import os
from dataclasses import dataclass, field
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError


@dataclass(frozen=True)
class Settings:
    max_upload_size_mb: int
    llm_provider: str
    ollama_base_url: str
    ollama_model: str
    ollama_timeout_seconds: float
    openai_api_key: str = field(repr=False)
    openai_base_url: str
    openai_model: str
    openai_allow_pdf_context: bool


def load_settings() -> Settings:
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env", override=False)

    try:
        max_upload_size_mb = int(_setting_value("MAX_UPLOAD_SIZE_MB", "50"))
        ollama_timeout_seconds = float(
            _setting_value("OLLAMA_TIMEOUT_SECONDS", "120")
        )
        openai_allow_pdf_context = _read_boolean("OPENAI_ALLOW_PDF_CONTEXT", "false")
    except ValueError as error:
        raise ValueError(
            "Upload size, Ollama timeout, or OpenAI consent setting is invalid"
        ) from error

    if max_upload_size_mb <= 0:
        raise ValueError("MAX_UPLOAD_SIZE_MB must be greater than zero")
    if ollama_timeout_seconds <= 0:
        raise ValueError("OLLAMA_TIMEOUT_SECONDS must be greater than zero")

    openai_api_key = _setting_value("OPENAI_API_KEY", "")
    ollama_base_url = _setting_value("OLLAMA_BASE_URL", "").rstrip("/")
    llm_provider = _setting_value("LLM_PROVIDER", "openai").lower()

    if llm_provider not in {"offline", "ollama", "openai"}:
        raise ValueError("LLM_PROVIDER must be offline, ollama, or openai")

    return Settings(
        max_upload_size_mb=max_upload_size_mb,
        llm_provider=llm_provider,
        ollama_base_url=ollama_base_url,
        ollama_model=_setting_value("OLLAMA_MODEL", "llama3.2"),
        ollama_timeout_seconds=ollama_timeout_seconds,
        openai_api_key=openai_api_key,
        openai_base_url=_setting_value(
            "OPENAI_BASE_URL", "https://api.openai.com/v1"
        ).rstrip("/"),
        openai_model=_setting_value("OPENAI_MODEL", "gpt-4o-mini"),
        openai_allow_pdf_context=openai_allow_pdf_context,
    )


def _read_boolean(name: str, default: str) -> bool:
    value = _setting_value(name, default).lower()
    if value not in {"1", "true", "yes", "0", "false", "no"}:
        raise ValueError(f"{name} must be true or false")
    return value in {"1", "true", "yes"}


def _setting_value(name: str, default: str) -> str:
    environment_value = os.getenv(name)
    if environment_value and environment_value.strip():
        return environment_value.strip()

    secret_value = _streamlit_secret(name)
    if secret_value is None:
        return default
    return str(secret_value).strip()


def _streamlit_secret(name: str) -> object | None:
    try:
        return st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None