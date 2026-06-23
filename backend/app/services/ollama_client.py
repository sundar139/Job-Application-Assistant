from collections.abc import Mapping

import httpx

from app.core.config import get_settings
from app.models.ollama import OllamaGenerateResponse


class OllamaClientError(Exception):
    pass


class UnsupportedOllamaTaskError(OllamaClientError):
    pass


class OllamaClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.timeout = settings.ollama_timeout_seconds
        self.task_models: Mapping[str, str] = {
            "jd_parser": settings.ollama_jd_model,
            "fit_scorer": settings.ollama_fit_model,
            "resume_writer": settings.ollama_resume_model,
            "cover_letter_writer": settings.ollama_cover_letter_model,
            "embeddings": settings.ollama_embedding_model,
        }

    def model_for_task(self, task: str) -> str:
        model = self.task_models.get(task)
        if not model:
            raise UnsupportedOllamaTaskError(f"Unsupported Ollama task: {task}")
        return model

    def generate(self, task: str, prompt: str) -> OllamaGenerateResponse:
        model = self.model_for_task(task)
        payload = {"model": model, "prompt": prompt, "stream": False}

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise OllamaClientError("Ollama request timed out") from exc
        except httpx.HTTPError as exc:
            raise OllamaClientError(f"Ollama request failed: {exc}") from exc

        body = response.json()
        output = body.get("response", "")
        if not output:
            raise OllamaClientError("Ollama response was empty")

        return OllamaGenerateResponse(
            model=body.get("model", model),
            response=output,
            done=bool(body.get("done", True)),
        )
