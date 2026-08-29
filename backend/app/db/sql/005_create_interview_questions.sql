CREATE TABLE IF NOT EXISTS interview_questions (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    role_id INTEGER,
    question TEXT NOT NULL,
    category VARCHAR(100),
    difficulty VARCHAR(50),
    source_id INTEGER,
    reported_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_question_company
        FOREIGN KEY (company_id)
        REFERENCES companies(id),

    CONSTRAINT fk_question_role
        FOREIGN KEY (role_id)
        REFERENCES roles(id),

    CONSTRAINT fk_question_source
        FOREIGN KEY (source_id)
        REFERENCES research_sources(id)
);