from langchain.chat_models import init_chat_model
from app.core.config import settings
from app.schema.jd import jdAnalysis
from app.core.prompt_loader import load_prompt

prompt = load_prompt("jd_analyzer")

llm = init_chat_model(
    model = settings.LLM_MODEL,
    model_provider=settings.LLM_PROVIDER,
    temperature = 0,
    api_key=settings.GROQ_API_KEY,
)

def analyze_jd(jd_text: str)->jdAnalysis:
    structured_llm = llm.with_structured_output(jdAnalysis)

    user_prompt = prompt["user"].format(jd_text = jd_text)

    result  = structured_llm.invoke(
        [
            ("system", prompt["system"]),
            ("user", user_prompt),
        ]
    )

    return result


