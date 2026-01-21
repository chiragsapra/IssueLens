from database import get_connection

class IssueRepository:
    def get_issues_by_repo(self, repo: str):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT title, body, created_at
            FROM issues
            WHERE repo = ?
            ORDER BY created_at DESC
            """,
            (repo,)
        )

        rows = cursor.fetchall()
        conn.close()
        return rows
