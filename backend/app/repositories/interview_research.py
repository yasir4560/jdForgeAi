from app.db.database import get_connection
from app.schema.research import ResearchResult


def save_interview_question(
    company_id: int,
    role_id: int | None,
    question: str,
    question_type: str | None = None,
    topic: str | None = None,
) -> int:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO interview_questions (
                    company_id, role_id, question, question_type, topic
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (company_id, role_id, question, question_type, topic),
            )
            return cursor.fetchone()[0]


def get_job_context(job_id: int, user_id: int) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT jd.id, jd.company_id, jd.role_id, c.name, r.title
                FROM job_descriptions AS jd
                JOIN companies AS c ON c.id = jd.company_id
                LEFT JOIN roles AS r ON r.id = jd.role_id
                WHERE jd.id = %s AND jd.user_id = %s;
                """,
                (job_id, user_id),
            )
            row = cursor.fetchone()

    if row is None:
        return None

    return {
        "job_id": row[0],
        "company_id": row[1],
        "role_id": row[2],
        "company": row[3],
        "role": row[4] or "",
    }


def _load_research(cursor, report_id: int) -> ResearchResult:
    cursor.execute(
        """
        SELECT summary, key_findings, interview_rounds, important_topics,
               work_life_balance
        FROM interview_research_reports
        WHERE id = %s;
        """,
        (report_id,),
    )
    report = cursor.fetchone()
    if report is None:
        raise LookupError(f"Research report {report_id} was not found")

    cursor.execute(
        """
        SELECT question, question_type, topic
        FROM interview_questions
        WHERE report_id = %s ORDER BY id;
        """,
        (report_id,),
    )
    questions = [
        {"question": row[0], "question_type": row[1], "topic": row[2]}
        for row in cursor.fetchall()
    ]

    cursor.execute(
        """
        SELECT e.experience, e.candidate_context, s.url
        FROM interview_experiences AS e
        LEFT JOIN research_sources AS s ON s.id = e.source_id
        WHERE e.report_id = %s ORDER BY e.id;
        """,
        (report_id,),
    )
    experiences = [
        {
            "summary": row[0],
            "candidate_context": row[1],
            "source_url": row[2] or "",
        }
        for row in cursor.fetchall()
    ]

    cursor.execute(
        """
        SELECT cp.role, cp.location, cp.experience, cp.salary,
               cp.total_compensation, s.url
        FROM compensation AS cp
        LEFT JOIN research_sources AS s ON s.id = cp.source_id
        WHERE cp.report_id = %s ORDER BY cp.id;
        """,
        (report_id,),
    )
    compensation = [
        {
            "role": row[0],
            "location": row[1],
            "experience": row[2],
            "salary": row[3],
            "total_compensation": row[4],
            "source_url": row[5],
        }
        for row in cursor.fetchall()
    ]

    cursor.execute(
        """
        SELECT title, url, content, source_type
        FROM research_sources
        WHERE report_id = %s ORDER BY id;
        """,
        (report_id,),
    )
    sources = [
        {
            "title": row[0] or "",
            "url": row[1],
            "content": row[2] or "",
            "research_category": row[3] or "",
        }
        for row in cursor.fetchall()
    ]

    return ResearchResult(
        summary=report[0],
        key_findings=report[1],
        interview_rounds=report[2],
        important_topics=report[3],
        interview_questions=questions,
        interview_experiences=experiences,
        work_life_balance=report[4],
        compensation=compensation,
        sources=sources,
    )


def get_saved_interview_research(
    job_id: int,
    user_id: int,
    max_age_days: int | None = 10,
) -> tuple[int, ResearchResult] | None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT r.id
                FROM interview_research_reports AS r
                JOIN job_descriptions AS jd ON jd.id = r.job_id
                                WHERE r.job_id = %s AND jd.user_id = %s
                                    AND (
                                            %s::integer IS NULL
                                            OR r.created_at >= CURRENT_TIMESTAMP - (%s::integer * INTERVAL '1 day')
                                    )
                ORDER BY r.created_at DESC LIMIT 1;
                """,
                                (job_id, user_id, max_age_days, max_age_days),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return row[0], _load_research(cursor, row[0])


def save_interview_research(
    company_id: int,
    role_id: int | None,
    research: ResearchResult,
    job_id: int | None = None,
    report_id: int | None = None,
) -> int:
    from psycopg.types.json import Jsonb

    if job_id is None:
        question_ids = [
            save_interview_question(
                company_id=company_id,
                role_id=role_id,
                question=question.question,
                question_type=question.question_type,
                topic=question.topic,
            )
            for question in research.interview_questions
        ]
        if not question_ids:
            raise ValueError("job_id is required to save an empty research result")
        return question_ids[-1]

    with get_connection() as conn:
        with conn.cursor() as cursor:
            if report_id is None:
                cursor.execute(
                    """
                    INSERT INTO interview_research_reports (
                        job_id, company_id, role_id, summary, key_findings,
                        interview_rounds, important_topics, work_life_balance
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (
                        job_id, company_id, role_id, research.summary,
                        Jsonb(research.key_findings),
                        Jsonb(research.interview_rounds),
                        Jsonb(research.important_topics),
                        Jsonb(research.work_life_balance),
                    ),
                )
                report_id = cursor.fetchone()[0]
            else:
                cursor.execute(
                    """
                    UPDATE interview_research_reports
                    SET summary = %s, key_findings = %s,
                        interview_rounds = %s, important_topics = %s,
                        work_life_balance = %s, created_at = CURRENT_TIMESTAMP
                    WHERE id = %s AND job_id = %s;
                    """,
                    (
                        research.summary,
                        Jsonb(research.key_findings),
                        Jsonb(research.interview_rounds),
                        Jsonb(research.important_topics),
                        Jsonb(research.work_life_balance),
                        report_id,
                        job_id,
                    ),
                )
                cursor.execute("DELETE FROM research_sources WHERE report_id = %s;", (report_id,))
                cursor.execute("DELETE FROM interview_questions WHERE report_id = %s;", (report_id,))
                cursor.execute("DELETE FROM interview_experiences WHERE report_id = %s;", (report_id,))
                cursor.execute("DELETE FROM compensation WHERE report_id = %s;", (report_id,))

            source_ids = {}
            for source in research.sources:
                cursor.execute(
                    """
                    INSERT INTO research_sources (
                        company_id, url, source_type, title, content, report_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (
                        company_id,
                        source.url,
                        source.research_category,
                        source.title,
                        source.content,
                        report_id,
                    ),
                )
                source_ids[source.url] = cursor.fetchone()[0]

            for question in research.interview_questions:
                cursor.execute(
                    """
                    INSERT INTO interview_questions (
                        company_id, role_id, question, question_type, topic,
                        report_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (
                        company_id,
                        role_id,
                        question.question,
                        question.question_type,
                        question.topic,
                        report_id,
                    ),
                )

            for experience in research.interview_experiences:
                cursor.execute(
                    """
                    INSERT INTO interview_experiences (
                        company_id, role_id, experience, candidate_context,
                        source_id, report_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (
                        company_id,
                        role_id,
                        experience.summary,
                        experience.candidate_context,
                        source_ids.get(experience.source_url),
                        report_id,
                    ),
                )

            for item in research.compensation:
                cursor.execute(
                    """
                    INSERT INTO compensation (
                        company_id, role_id, location, experience, salary,
                        total_compensation, source_id, report_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    """,
                    (
                        company_id,
                        role_id,
                        item.location,
                        item.experience,
                        item.salary,
                        item.total_compensation,
                        source_ids.get(item.source_url),
                        report_id,
                    ),
                )

            return report_id
