CREATE TABLE IF NOT EXISTS job_descriptions (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    role_id INTEGER,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    source_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_jd_company
        FOREIGN KEY (company_id)
        REFERENCES companies(id),

    CONSTRAINT fk_jd_role
        FOREIGN KEY (role_id)
        REFERENCES roles(id)
);