from pydantic import BaseModel

class jdAnalysis(BaseModel):
    company: str
    role: str
    experience: str | None = None
    location: str | None = None
    employment_type: str | None = None
    skills: list[str] = []
    responsibilities: list[str] = []
    qualifications: list[str] = []
    preferred_qualifications: list[str] = []
