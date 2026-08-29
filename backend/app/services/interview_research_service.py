from app.repositories.interview_research import (
    get_job_context,
    get_saved_interview_research,
    save_interview_research,
)
from app.schema.api import InterviewResearchResponse
from app.workflows.interview_research import interview_research_graph


def get_or_generate_interview_research(
    job_id: int,
    user_id: int,
) -> InterviewResearchResponse:
    context = get_job_context(job_id, user_id)
    if context is None:
        raise LookupError("Job not found")

    cached = get_saved_interview_research(job_id, user_id, max_age_days=10)
    if cached is not None:
        report_id, research = cached
        return InterviewResearchResponse(
            report_id=report_id,
            job_id=job_id,
            company_id=context["company_id"],
            role_id=context["role_id"],
            research=research,
        )

    previous = get_saved_interview_research(job_id, user_id, max_age_days=None)
    previous_report_id = previous[0] if previous is not None else None
    previous_research = previous[1] if previous is not None else None

    result = interview_research_graph.invoke(
        {
            "company": context["company"],
            "role": context["role"],
            "search_results": [],
            "research": None,
            "previous_research": previous_research,
        }
    )
    research = result["research"]
    report_id = save_interview_research(
        job_id=job_id,
        company_id=context["company_id"],
        role_id=context["role_id"],
        research=research,
        report_id=previous_report_id,
    )

    return InterviewResearchResponse(
        report_id=report_id,
        job_id=job_id,
        company_id=context["company_id"],
        role_id=context["role_id"],
        research=research,
    )


def get_interview_research(
    job_id: int,
    user_id: int,
) -> InterviewResearchResponse:
    context = get_job_context(job_id, user_id)
    if context is None:
        raise LookupError("Job not found")

    saved = get_saved_interview_research(job_id, user_id, max_age_days=None)
    if saved is None:
        raise LookupError("Research not found")
    report_id, research = saved

    return InterviewResearchResponse(
        report_id=report_id,
        job_id=job_id,
        company_id=context["company_id"],
        role_id=context["role_id"],
        research=research,
    )
