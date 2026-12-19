import io
import json
from pathlib import Path

import pytest

import app.core.config as config
import app.pipeline.rag as rag
from app.pipeline.rag import answer_question


def _disable_dotenv(dotenv_path: Path, override: bool = False) -> bool:
    return bool(dotenv_path) and override


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def test_openai_provider_sends_only_retrieved_context(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "local-test-key")
    monkeypatch.setenv("OPENAI_ALLOW_PDF_CONTEXT", "true")
    chunks = [
        {
            "source": "manual.pdf",
            "page": 4,
            "chunk_index": 1,
            "text": "The server listens on port 8501.",
        },
        {
            "source": "manual.pdf",
            "page": 5,
            "chunk_index": 1,
            "text": "The database stores user preferences.",
        },
    ]
    requests = []

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        return FakeResponse(
            json.dumps(
                {"choices": [{"message": {"content": "The server uses port 8501."}}]}
            ).encode()
        )

    monkeypatch.setattr(rag, "urlopen", fake_urlopen)

    response = answer_question("Which port does the server use?", chunks)

    request, _ = requests[0]
    sent_payload = json.loads(request.data)
    sent_context = sent_payload["messages"][1]["content"]
    assert response["used_llm"] is True
    assert response["answer"] == "The server uses port 8501."
    assert request.full_url == "https://api.openai.com/v1/chat/completions"
    assert request.get_header("Authorization") == "Bearer local-test-key"
    assert "The server listens on port 8501." in sent_context
    assert "The database stores user preferences." not in sent_context


def test_openai_provider_requires_explicit_pdf_context_consent(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "local-test-key")
    monkeypatch.setenv("OPENAI_ALLOW_PDF_CONTEXT", "false")
    chunks = [
        {
            "source": "manual.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "The server listens on port 8501.",
        }
    ]

    with pytest.raises(RuntimeError, match="sending PDF excerpts is disabled"):
        answer_question("Which port does the server use?", chunks)


def test_settings_select_openai_when_configured_without_provider(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", _disable_dotenv)
    monkeypatch.setattr(config, "_streamlit_secret", {}.get)
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "local-test-key")
    monkeypatch.setenv("OPENAI_ALLOW_PDF_CONTEXT", "true")

    settings = config.load_settings()

    assert settings.llm_provider == "openai"
    assert settings.openai_allow_pdf_context is True


def test_settings_default_to_openai_instead_of_extractive_mode(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", _disable_dotenv)
    monkeypatch.setattr(config, "_streamlit_secret", {}.get)
    for name in (
        "LLM_PROVIDER",
        "OPENAI_API_KEY",
        "OPENAI_ALLOW_PDF_CONTEXT",
        "OLLAMA_BASE_URL",
    ):
        monkeypatch.delenv(name, raising=False)

    assert config.load_settings().llm_provider == "openai"


def test_settings_reads_openai_credentials_from_streamlit_secrets(monkeypatch):
    secrets = {
        "LLM_PROVIDER": "openai",
        "OPENAI_API_KEY": "cloud-test-key",
        "OPENAI_ALLOW_PDF_CONTEXT": True,
    }
    monkeypatch.setattr(config, "load_dotenv", _disable_dotenv)
    monkeypatch.setattr(config, "_streamlit_secret", secrets.get)
    for name in ("LLM_PROVIDER", "OPENAI_API_KEY", "OPENAI_ALLOW_PDF_CONTEXT"):
        monkeypatch.delenv(name, raising=False)

    settings = config.load_settings()

    assert settings.llm_provider == "openai"
    assert settings.openai_api_key == "cloud-test-key"
    assert settings.openai_allow_pdf_context is True
