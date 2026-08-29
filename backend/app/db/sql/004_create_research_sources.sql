CREATE TABLE IF NOT EXISTS research_sources (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    url VARCHAR(1000) NOT NULL,
    source_type VARCHAR(100),
    title VARCHAR(500),
    published_at TIMESTAMP,
    researched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_source_company
        FOREIGN KEY (company_id)
        REFERENCES companies(id)
);