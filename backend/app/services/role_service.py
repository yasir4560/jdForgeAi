from app.db.database import get_connection


def get_or_create_role(company_id: int, title: str) -> int:

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT id
                FROM roles
                WHERE company_id = %s
                AND LOWER(title) = LOWER(%s);
                """,
                (company_id, title)
            )

            role = cursor.fetchone()

            if role:
                return role[0]

            cursor.execute(
                """
                INSERT INTO roles (company_id, title)
                VALUES (%s, %s)
                RETURNING id;
                """,
                (company_id, title)
            )

            return cursor.fetchone()[0]