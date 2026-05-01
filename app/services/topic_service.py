import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.core.llm import build_llm, load_text_prompt
from app.core.exceptions import ExternalServiceError
from app.models.schemas import (
    TopicGenerateRequest,
    TopicGenerateResponse,
)


def load_prompt_template() -> str:
    return load_text_prompt("app/prompts/topic_generation_prompt.txt")


def _extract_json_payload(result_text: str) -> str:
    text = result_text.strip()
    if text.startswith("```"):
        parts = text.split("```")
        for part in parts:
            cleaned = part.strip()
            if cleaned.startswith("{"):
                return cleaned
            if cleaned.startswith("json"):
                maybe_json = cleaned[4:].strip()
                if maybe_json.startswith("{"):
                    return maybe_json
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def generate_topics(request: TopicGenerateRequest) -> TopicGenerateResponse:
    template = load_prompt_template()

    prompt = ChatPromptTemplate.from_template(template)
    llm = build_llm()
    parser = PydanticOutputParser(pydantic_object=TopicGenerateResponse)

    chain = prompt | llm | parser

    try:
        return chain.invoke(
            {
                "count": request.count,
                "audience": request.audience,
                "summary": request.summary,
                "top_keywords": ", ".join(request.top_keywords),
                "top_tags": ", ".join(request.top_tags),
                "title_patterns": ", ".join(request.title_patterns),
                "insight_points": "\n".join(f"- {point}" for point in request.insight_points),
                "format_instructions": parser.get_format_instructions(),
            }
        )
    except Exception:
        fallback_chain = prompt | llm
        raw_output = fallback_chain.invoke(
            {
                "count": request.count,
                "audience": request.audience,
                "summary": request.summary,
                "top_keywords": ", ".join(request.top_keywords),
                "top_tags": ", ".join(request.top_tags),
                "title_patterns": ", ".join(request.title_patterns),
                "insight_points": "\n".join(f"- {point}" for point in request.insight_points),
                "format_instructions": parser.get_format_instructions(),
            }
        )

    result_text = raw_output.content if hasattr(raw_output, "content") else str(raw_output)

    try:
        parsed = json.loads(_extract_json_payload(result_text))
        return TopicGenerateResponse.model_validate(parsed)
    except Exception as exc:
        raise ExternalServiceError(
            f"LLM 返回内容无法解析为 TopicGenerateResponse: {exc}"
        ) from exc
