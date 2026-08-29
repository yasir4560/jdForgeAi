from pydantic import BaseModel, Field


class ResumeGapAnalysis(BaseModel):
    overall_match_score: int = Field(ge=0, le=100)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    focus_areas: list[str] = Field(default_factory=list)
    improvement_suggestions: list[str] = Field(default_factory=list)
