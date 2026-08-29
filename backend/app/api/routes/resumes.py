import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.auth.dependencies import get_current_user_id
from app.db.database import get_connection
from app.schema.api import ResumeGapResponse, ResumeUploadResponse
from app.agents.resume_gap_analyzer import analyze_resume_gap
from app.services.jd_parser import extract_text_from_pdf

router = APIRouter(tags=["resumes"])


@router.post("/api/resumes/upload", response_model=ResumeUploadResponse)
def upload_resume(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
):
    allowed_types = {"application/pdf"}
    filename = (file.filename or "").lower()

    if file.content_type not in allowed_types and not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported for now.")

    text = extract_text_from_pdf(file.file)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from PDF.",
        )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_resumes (
                    user_id,
                    filename,
                    source_type,
                    content
                )
                VALUES (%s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    user_id,
                    file.filename,
                    "pdf",
                    text,
                ),
            )
            resume_id = cursor.fetchone()[0]

    return {
        "message": "Resume uploaded successfully",
        "id": resume_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "user_id": user_id,
    }


@router.get("/api/resumes/me")
def get_my_resumes(
    user_id: int = Depends(get_current_user_id),
):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, filename, source_type, created_at
                FROM user_resumes
                WHERE user_id = %s
                ORDER BY created_at DESC;
                """,
                (user_id,),
            )
            rows = cursor.fetchall()

    return {
        "items": [
            {
                "id": row[0],
                "filename": row[1],
                "source_type": row[2],
                "created_at": row[3].isoformat() if row[3] else None,
            }
            for row in rows
        ]
    }


@router.post("/api/resumes/{resume_id}/jobs/{job_id}/analyze-gap", response_model=ResumeGapResponse)
def analyze_resume_gap_for_job(
    resume_id: int,
    job_id: int,
    user_id: int = Depends(get_current_user_id),
):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, content
                FROM user_resumes
                WHERE id = %s AND user_id = %s;
                """,
                (resume_id, user_id),
            )
            resume = cursor.fetchone()

            if not resume:
                raise HTTPException(status_code=404, detail="Resume not found for this user.")

            cursor.execute(
                """
                SELECT id, content, user_id
                FROM job_descriptions
                WHERE id = %s AND user_id = %s;
                """,
                (job_id, user_id),
            )
            job = cursor.fetchone()

            if not job:
                raise HTTPException(status_code=404, detail="Job not found for this user.")

            analysis = analyze_resume_gap(resume[1], job[1])

            cursor.execute(
                """
                INSERT INTO resume_gap_analysis (
                    user_id,
                    job_id,
                    resume_id,
                    overall_match_score,
                    matched_skills,
                    missing_skills,
                    focus_areas,
                    improvement_suggestions
                )
                VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb)
                RETURNING id;
                """,
                (
                    user_id,
                    job_id,
                    resume_id,
                    analysis.overall_match_score,
                    json.dumps(analysis.matched_skills),
                    json.dumps(analysis.missing_skills),
                    json.dumps(analysis.focus_areas),
                    json.dumps(analysis.improvement_suggestions),
                ),
            )

            analysis_id = cursor.fetchone()[0]

    return {
        "message": "Resume JD gap analysis generated successfully",
        "id": analysis_id,
        "job_id": job_id,
        "resume_id": resume_id,
        "analysis": analysis,
    }


@router.get("/api/resumes/{resume_id}/jobs/{job_id}/gap", response_model=ResumeGapResponse)
def get_resume_gap_for_job(
    resume_id: int,
    job_id: int,
    user_id: int = Depends(get_current_user_id),
):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, overall_match_score, matched_skills,
                       missing_skills, focus_areas, improvement_suggestions
                FROM resume_gap_analysis
                WHERE user_id = %s AND job_id = %s AND resume_id = %s
                ORDER BY created_at DESC
                LIMIT 1;
                """,
                (user_id, job_id, resume_id),
            )
            result = cursor.fetchone()

            if not result:
                raise HTTPException(
                    status_code=404,
                    detail="Resume gap analysis not found for this resume and job.",
                )

            analysis_id, score, matched_skills, missing_skills, focus_areas, suggestions = result

    return {
        "message": "Resume gap analysis retrieved successfully",
        "id": analysis_id,
        "job_id": job_id,
        "resume_id": resume_id,
        "analysis": {
            "overall_match_score": score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "focus_areas": focus_areas,
            "improvement_suggestions": suggestions,
        },
    }
