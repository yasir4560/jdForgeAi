from pydantic import BaseModel


class ResearchSource(BaseModel):
    title: str
    url: str
    content: str
    research_category: str


class InterviewQuestion(BaseModel):
    question: str
    question_type: str | None = None
    topic: str | None = None


class InterviewExperience(BaseModel):
    summary: str
    source_url: str
    candidate_context: str | None = None


class CompensationInfo(BaseModel):
    role: str | None = None
    location: str | None = None
    experience: str | None = None
    salary: str | None = None
    total_compensation: str | None = None
    source_url: str | None = None


class ResearchResult(BaseModel):
    summary: str

    key_findings: list[str]

    interview_rounds: list[str]

    important_topics: list[str]

    interview_questions: list[InterviewQuestion]

    interview_experiences: list[InterviewExperience]

    work_life_balance: list[str]

    compensation: list[CompensationInfo]

    sources: list[ResearchSource]