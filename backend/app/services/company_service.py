from app.db.database import get_connection


def get_or_create_company(name: str) -> int:

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT id
                FROM companies
                WHERE LOWER(name) = LOWER(%s);
                """,
                (name,)
            )

            company = cursor.fetchone()

            if company:
                return company[0]

            cursor.execute(
                """
                INSERT INTO companies (name)
                VALUES (%s)
                RETURNING id;
                """,
                (name,)
            )

            return cursor.fetchone()[0]