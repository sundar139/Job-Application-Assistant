import httpx
import pytest

from app.services.ollama_client import OllamaClient, OllamaClientError, UnsupportedOllamaTaskError


class DummyResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, object]:
        return self._payload


def test_model_routing_jd_parser() -> None:
    client = OllamaClient()
    assert client.model_for_task("jd_parser") == "qwen3:8b"


def test_model_routing_fit_scorer() -> None:
    client = OllamaClient()
    assert client.model_for_task("fit_scorer") == "deepseek-r1:8b"


def test_generate_returns_non_empty_response(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    class DummyClient:
        def __init__(self, *args, **kwargs) -> None:  # noqa: ANN002, ANN003
            del args, kwargs

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
            del exc_type, exc, tb

        def post(self, url: str, json: dict[str, object]) -> DummyResponse:  # noqa: A002
            captured["url"] = url
            captured["json"] = json
            return DummyResponse({"model": "qwen3:8b", "response": "ok output", "done": True})

    monkeypatch.setattr(httpx, "Client", DummyClient)

    client = OllamaClient()
    result = client.generate("jd_parser", "parse this")
    assert result.response == "ok output"
    assert result.model == "qwen3:8b"
    assert captured["json"] == {"model": "qwen3:8b", "prompt": "parse this", "stream": False}


def test_unsupported_task_raises() -> None:
    client = OllamaClient()
    with pytest.raises(UnsupportedOllamaTaskError):
        client.generate("unknown_task", "hello")


def test_timeout_raises_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    class DummyClient:
        def __init__(self, *args, **kwargs) -> None:  # noqa: ANN002, ANN003
            del args, kwargs

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
            del exc_type, exc, tb

        def post(self, url: str, json: dict[str, object]):  # noqa: A002
            del url, json
            raise httpx.TimeoutException("timeout")

    monkeypatch.setattr(httpx, "Client", DummyClient)

    client = OllamaClient()
    with pytest.raises(OllamaClientError, match="timed out"):
        client.generate("jd_parser", "prompt")
