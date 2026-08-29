from app.agents.jd_analyzer import analyze_jd


sample_jd = """
Amazon is looking for a Software Development Engineer.

The candidate should have 2+ years of experience with Python,
FastAPI, AWS, Docker, and PostgreSQL.

Responsibilities include designing scalable backend systems,
developing APIs, and working with distributed systems.

Location: Hyderabad, India.
"""


result = analyze_jd(sample_jd)

print(result)