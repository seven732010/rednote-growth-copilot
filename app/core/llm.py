from pathlib import Path
from typing import TypeVar

from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.core.exceptions import ConfigurationError, ResourceNotFoundError

T = TypeVar("T")


def ensure_openai_credentials() -> None:
    if not settings.openai_api_key:
        raise ConfigurationError("OPENAI_API_KEY 未配置，无法调用 OpenAI 服务。")


def build_llm(temperature: float | None = None) -> ChatOpenAI:
    ensure_openai_credentials()

    llm_kwargs = {
        "model": settings.openai_model,
        "temperature": settings.openai_temperature if temperature is None else temperature,
        "api_key": settings.openai_api_key,
    }

    if settings.openai_base_url:
        llm_kwargs["base_url"] = settings.openai_base_url

    return ChatOpenAI(**llm_kwargs)


def load_text_prompt(path: str | Path) -> str:
    prompt_path = settings.resolve_path(str(path))
    if not prompt_path.exists():
        raise ResourceNotFoundError(f"Prompt 文件不存在: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8")
