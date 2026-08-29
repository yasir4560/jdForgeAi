CREATE TABLE IF NOT EXISTS compensation (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    role_id INTEGER,
    location VARCHAR(255),
    min_salary NUMERIC(12, 2),
    max_salary NUMERIC(12, 2),
    currency VARCHAR(10),
    source_id INTEGER,
    reported_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_compensation_company
        FOREIGN KEY (company_id)
        REFERENCES companies(id),

    CONSTRAINT fk_compensation_role
        FOREIGN KEY (role_id)
        REFERENCES roles(id),

    CONSTRAINT fk_compensation_source
        FOREIGN KEY (source_id)
        REFERENCES research_sources(id)
);