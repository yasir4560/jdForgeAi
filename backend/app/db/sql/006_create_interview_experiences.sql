CREATE TABLE IF NOT EXISTS interview_experiences (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    role_id INTEGER,
    experience TEXT NOT NULL,
    source_id INTEGER,
    reported_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_experience_company
        FOREIGN KEY (company_id)
        REFERENCES companies(id),

    CONSTRAINT fk_experience_role
        FOREIGN KEY (role_id)
        REFERENCES roles(id),

    CONSTRAINT fk_experience_source
        FOREIGN KEY (source_id)
        REFERENCES research_sources(id)
);