from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.auth.dependencies import get_current_user_id
from app.schema.api import InterviewResearchResponse, JobUploadResponse
from app.services.jd_parser import extract_text_from_pdf
from app.services.interview_research_service import (
    get_interview_research,
    get_or_generate_interview_research,
)
from app.workflows.jd_analysis import jd_analysis_graph
from app.services.role_service import get_or_create_role
from app.services.company_service import get_or_create_company
from app.db.database import get_connection

router = APIRouter(tags=["jobs"])


@router.post("/api/jobs/upload", response_model=JobUploadResponse)
def upload_jd(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
):
    allowed_types = {"application/pdf"}
    filename = (file.filename or "").lower()

    if file.content_type not in allowed_types and not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    text = extract_text_from_pdf(file.file)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from PDF.",
        )

    result = jd_analysis_graph.invoke({"jd_text": text, "analysis": None})

    analysis = result["analysis"]

    company_id = get_or_create_company(analysis.company)
    role_id = get_or_create_role(company_id, analysis.role)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO job_descriptions (
                    user_id,
                    company_id,
                    role_id,
                    title,
                    content,
                    source_type
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    user_id,
                    company_id,
                    role_id,
                    analysis.role,
                    text,
                    "pdf",
                ),
            )

            job_id = cursor.fetchone()[0]

    return {
        "message": "Jd Uploaded successfully",
        "filename": file.filename,
        "content_type": file.content_type,
        "user_id": user_id,
        "id": job_id,
        "analysis": analysis,
    }



def _research_response(
    job_id: int,
    user_id: int,
    generate: bool,
) -> InterviewResearchResponse:
    try:
        if generate:
            return get_or_generate_interview_research(job_id, user_id)
        return get_interview_research(job_id, user_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail="Research provider unavailable. Please try again.",
        ) from exc


@router.post(
    "/api/jobs/{job_id}/research/generate",
    response_model=InterviewResearchResponse,
)
def generate_research(
    job_id: int,
    user_id: int = Depends(get_current_user_id),
):
    return _research_response(job_id, user_id, generate=True)


@router.get(
    "/api/jobs/{job_id}/research",
    response_model=InterviewResearchResponse,
)
def retrieve_research(
    job_id: int,
    user_id: int = Depends(get_current_user_id),
):
    return _research_response(job_id, user_id, generate=False)