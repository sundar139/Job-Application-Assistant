from pydantic import BaseModel


class OllamaGenerateResponse(BaseModel):
    model: str
    response: str
    done: bool
