from fastapi import FastAPI, HTTPException
import requests

from database import init_db, get_connection
from models import (
    RepoRequest,
    AnalyzeRequest,
    AnalyzeResponse,
)
from services.analysis_service import AnalysisService

app = FastAPI(title="GitHub Issue Analyzer")

GITHUB_API_URL = "https://api.github.com/repos"

analysis_service = AnalysisService()


# -------------------------
# App startup
# -------------------------
@app.on_event("startup")
def startup():
    init_db()


# -------------------------
# POST /issues
# Fetch & cache issues
# -------------------------
@app.post("/issues")
def fetch_and_cache_issues(data: RepoRequest):
    repo = data.repo

    conn = get_connection()
    cursor = conn.cursor()

    # Check cache
    cursor.execute(
        "SELECT COUNT(*) FROM issues WHERE repo = ?",
        (repo,)
    )
    cached_count = cursor.fetchone()[0]

    if cached_count > 0:
        conn.close()
        return {
            "repo": repo,
            "issues_fetched": cached_count,
            "cached_successfully": True,
        }

    # Fetch from GitHub
    response = requests.get(
        f"{GITHUB_API_URL}/{repo}/issues",
        params={"state": "open", "per_page": 100},
        headers={"Accept": "application/vnd.github.v3+json"},
    )

    if response.status_code != 200:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail="Invalid repository or GitHub API error",
        )

    issues = response.json()
    inserted_count = 0

    for issue in issues:
        # Skip pull requests
        if "pull_request" in issue:
            continue

        cursor.execute(
            """
            INSERT OR IGNORE INTO issues
            (id, repo, title, body, html_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                issue["id"],
                repo,
                issue["title"],
                issue.get("body"),
                issue["html_url"],
                issue["created_at"],
            ),
        )

        if cursor.rowcount > 0:
            inserted_count += 1

    conn.commit()
    conn.close()

    return {
        "repo": repo,
        "issues_fetched": inserted_count,
        "cached_successfully": True,
    }


# -------------------------
# POST /analyze
# Analyze cached issues
# -------------------------
@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_repo(data: AnalyzeRequest):
    try:
        analysis = analysis_service.analyze_repo(
            repo=data.repo,
            user_prompt=data.prompt,
        )
        return {"analysis": analysis}

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    except Exception as e:
      raise HTTPException(
        status_code=502,
        detail=f"LLM analysis failed: {str(e)}",
    )
