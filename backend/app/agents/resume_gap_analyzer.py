import json
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings
from app.core.prompt_loader import load_prompt
from app.schema.resume_gap import ResumeGapAnalysis

prompt = load_prompt("resume_gap_analyzer")

llm = init_chat_model(
    model=settings.LLM_MODEL,
    model_provider=settings.LLM_PROVIDER,
    temperature=0,
    api_key=settings.GROQ_API_KEY,
)


def analyze_resume_gap(resume_text: str, jd_text: str) -> ResumeGapAnalysis:
    """Analyze the gap between resume and job description using structured output."""
    
    # For Groq, use response_format with json_schema
    user_prompt = prompt["user"].format(
        resume_text=resume_text,
        jd_text=jd_text,
    )

    # Get the JSON schema from Pydantic model
    schema = ResumeGapAnalysis.model_json_schema()
    
    # Create a schema instruction for the prompt
    schema_instruction = f"""
You must respond with ONLY valid JSON (no markdown, no code blocks) that matches this schema:
{json.dumps(schema, indent=2)}

Return the analysis as a single JSON object with no additional text or formatting.
"""
    
    # Combine system prompt with schema instruction
    full_system = prompt["system"] + "\n\n" + schema_instruction
    
    # Call the LLM with explicit response format
    try:
        response = llm.invoke(
            [
                SystemMessage(content=full_system),
                HumanMessage(content=user_prompt),
            ],
            response_format={"type": "json_object"}  # For models that support it
        )
    except (TypeError, AttributeError):
        # Fallback if response_format is not supported
        response = llm.invoke(
            [
                SystemMessage(content=full_system),
                HumanMessage(content=user_prompt),
            ]
        )
    
    # Parse the response
    try:
        content = response.content
        # Try to extract JSON if there's markdown formatting
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        parsed = json.loads(content)
        return ResumeGapAnalysis(**parsed)
    except (json.JSONDecodeError, ValueError) as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {e}\nResponse: {response.content}")
