from app.workflows.jd_analysis import jd_analysis_graph


sample_jd = """
Amazon is looking for a Software Development Engineer.

The candidate should have 2+ years of experience with Python,
FastAPI, AWS, Docker, and PostgreSQL.

Responsibilities include designing scalable backend systems,
developing APIs, and working with distributed systems.

Location: Hyderabad, India.
"""


result = jd_analysis_graph.invoke({
    "jd_text": sample_jd,
    "analysis": None
})

print(result["analysis"])