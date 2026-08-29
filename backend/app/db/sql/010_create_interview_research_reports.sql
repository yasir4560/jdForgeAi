ALTER TABLE job_descriptions
    ADD COLUMN IF NOT EXISTS user_id INTEGER REFERENCES users(id);

CREATE TABLE IF NOT EXISTS interview_research_reports (
    id SERIAL PRIMARY KEY,
    job_id INTEGER NOT NULL REFERENCES job_descriptions(id) ON DELETE CASCADE,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    role_id INTEGER REFERENCES roles(id),
    summary TEXT NOT NULL,
    key_findings JSONB NOT NULL DEFAULT '[]'::jsonb,
    interview_rounds JSONB NOT NULL DEFAULT '[]'::jsonb,
    important_topics JSONB NOT NULL DEFAULT '[]'::jsonb,
    work_life_balance JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE research_sources
    ADD COLUMN IF NOT EXISTS content TEXT,
    ADD COLUMN IF NOT EXISTS report_id INTEGER REFERENCES interview_research_reports(id) ON DELETE CASCADE;

ALTER TABLE interview_questions
    ADD COLUMN IF NOT EXISTS question_type VARCHAR(100),
    ADD COLUMN IF NOT EXISTS topic VARCHAR(100),
    ADD COLUMN IF NOT EXISTS report_id INTEGER REFERENCES interview_research_reports(id) ON DELETE CASCADE;

ALTER TABLE interview_experiences
    ADD COLUMN IF NOT EXISTS candidate_context TEXT,
    ADD COLUMN IF NOT EXISTS report_id INTEGER REFERENCES interview_research_reports(id) ON DELETE CASCADE;

ALTER TABLE compensation
    ADD COLUMN IF NOT EXISTS role VARCHAR(255),
    ADD COLUMN IF NOT EXISTS experience VARCHAR(255),
    ADD COLUMN IF NOT EXISTS salary TEXT,
    ADD COLUMN IF NOT EXISTS total_compensation TEXT,
    ADD COLUMN IF NOT EXISTS report_id INTEGER REFERENCES interview_research_reports(id) ON DELETE CASCADE;

CREATE INDEX IF NOT EXISTS interview_research_reports_job_idx
    ON interview_research_reports(job_id, created_at DESC);
