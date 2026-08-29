from app.repositories.interview_research import save_interview_research
from app.schema.research import (
    ResearchResult,
    InterviewQuestion,
)


research = ResearchResult(
    summary="Test research",
    key_findings=[],
    interview_rounds=[],
    important_topics=[],
    interview_questions=[
        InterviewQuestion(
            question="Design a URL shortener",
            question_type="system design",
            topic="system design",
        ),
        InterviewQuestion(
            question="Find the longest substring without repeating characters",
            question_type="coding",
            topic="sliding window",
        ),
    ],
    interview_experiences=[],
    work_life_balance=[],
    compensation=[],
    sources=[],
)


save_interview_research(
    company_id=1,
    role_id=None,
    research=research,
)

print("Research questions saved successfully.")