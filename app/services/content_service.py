from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.core.llm import build_llm, load_text_prompt
from app.models.schemas import (
    ContentGenerateRequest,
    ContentGenerateResponse,
)


def load_prompt_template() -> str:
    return load_text_prompt("app/prompts/content_generation_prompt.txt")


def generate_contents(request: ContentGenerateRequest) -> ContentGenerateResponse:
    template = load_prompt_template()

    parser = PydanticOutputParser(pydantic_object=ContentGenerateResponse)

    prompt = ChatPromptTemplate.from_template(template)
    llm = build_llm()

    chain = prompt | llm | parser

    result = chain.invoke(
        {
            "count": request.count,
            "topic": request.topic,
            "reason": request.reason,
            "audience": request.audience,
            "tone": request.tone,
            "format_instructions": parser.get_format_instructions(),
        }
    )

    return result
