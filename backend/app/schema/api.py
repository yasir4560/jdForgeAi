from pydantic import BaseModel

from app.schema.jd import jdAnalysis
from app.schema.resume_gap import ResumeGapAnalysis
from app.schema.research import ResearchResult


class JobUploadResponse(BaseModel):
    message: str
    id: int
    filename: str | None
    content_type: str | None
    user_id: int
    analysis: jdAnalysis


class ResumeUploadResponse(BaseModel):
    message: str
    id: int
    filename: str | None
    content_type: str | None
    user_id: int


class ResumeGapResponse(BaseModel):
    message: str
    id: int | None = None
    job_id: int
    resume_id: int
    analysis: ResumeGapAnalysis


class InterviewResearchResponse(BaseModel):
    report_id: int | None
    job_id: int
    company_id: int
    role_id: int | None
    research: ResearchResult
