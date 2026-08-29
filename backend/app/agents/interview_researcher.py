import json

from groq import Groq

from app.core.config import settings
from app.core.prompt_loader import load_prompt
from app.schema.research import ResearchResult


prompt = load_prompt("interview_researcher")


client = Groq(
    api_key=settings.GROQ_API_KEY
)


schema = ResearchResult.model_json_schema()
MAX_SOURCE_CONTENT_CHARS = 700


def research_interview(
    company: str,
    role: str,
    search_results: list[dict],
    previous_research: ResearchResult | None = None,
) -> ResearchResult:

    sources_context = json.dumps(
    [
        {
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", "")[:MAX_SOURCE_CONTENT_CHARS],
            "research_category": result.get(
                "research_category",
                ""
            ),
        }
        for result in search_results
    ],
    ensure_ascii=True,
)

    user_prompt = prompt["user"].format(
    company=company,
    role=role,
    search_results=sources_context,
    output_schema=json.dumps(schema, separators=(",", ":")),
)
    previous_context = previous_research.model_dump_json() if previous_research else "None"
    user_prompt += f"\nPrevious research to merge without duplicating:\n{previous_context}"
    user_prompt += "\nReturn only valid JSON."

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": prompt["system"]
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_completion_tokens=2500,
    )

    result_data = json.loads(response.choices[0].message.content)
    for field in (
        "key_findings",
        "interview_rounds",
        "important_topics",
        "interview_questions",
        "interview_experiences",
        "work_life_balance",
        "compensation",
    ):
        result_data.setdefault(field, [])

    result_data.setdefault(
        "sources",
        [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "research_category": item.get("research_category", ""),
            }
            for item in search_results
            if item.get("url")
        ],
    )

    return ResearchResult.model_validate(result_data)