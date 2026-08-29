DROP INDEX IF EXISTS interview_research_reports_job_idx;

CREATE INDEX IF NOT EXISTS interview_research_reports_job_idx
    ON interview_research_reports(job_id, created_at DESC);