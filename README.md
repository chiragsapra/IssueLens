# IssueLens

IssueLens is a FastAPI-based backend service that fetches GitHub issues, caches them locally, and uses an LLM (via GitHub Models) to analyze issues and generate actionable insights for repository maintainers.

The service is designed with clean architecture principles, separating data ingestion, persistence, and AI-powered analysis.

---

## Features

- Fetch and cache open GitHub issues for any public repository
- Persistent local storage using SQLite
- Natural-language issue analysis using GitHub Models (LLM)
- Context-safe chunking for large issue sets
- Clean, service-oriented architecture
- Ready for extension (Redis, async, streaming, etc.)

---

## Tech Stack

- **Python 3.10+**
- **FastAPI**
- **SQLite**
- **GitHub REST API**
- **GitHub Models (OpenAI-compatible API)**

---

## Prerequisites

- Python 3.10 or higher
- GitHub account with **GitHub Models enabled**
- GitHub Personal Access Token

---

## Environment Variables

Create a `.env` file in the project root or export variables directly.

### Required

```env
GITHUB_TOKEN=ghp_your_github_token_here
GITHUB_LLM_MODEL=gpt-4o-mini
```

## Installation
1. Clone the repository
git clone https://github.com/your-username/issuelens.git
cd issuelens

2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # macOS / Linux

3. Install dependencies
```
fastapi==0.110.0
uvicorn==0.29.0
requests==2.31.0
openai==1.12.0
python-dotenv==1.0.1
```

4. Running the Server
```
uvicorn app.main:app --reload
```

The API will be available at:
http://127.0.0.1:8000


## API Endpoints
1. **Fetch and cache GitHub issues**

*POST /issues*

```
Request
{
  "repo": "fastapi/fastapi"
}

Response
{
  "repo": "fastapi/fastapi",
  "issues_fetched": 42,
  "cached_successfully": true
}
```

2. **Analyze cached issues using LLM**

*POST /analyze*

```
Request
{
  "repo": "fastapi/fastapi",
  "prompt": "Find common themes and recommend what should be fixed first"
}

Response
{
  "analysis": "<LLM-generated analysis text>"
}
```

## SQLite
I’ll use SQLite for caching because it’s:

1. **Simple**
2. **Persistent across restarts**
3. **Built-in (no external service needed)**


## Prompt to develope this

1. **Prompts you sent to AI coding tools for help**
- create fast api endpoint in python which will fetch all open issues from a given GitHub repository and cache them locally.
- Fetch all open issues from the GitHub REST API.
```
Extract :
id
title
body
html_url
created_at
```

2. **Prompts used to design the code, fix errors, or generate logic**
- Cache these issues locally using SQlite.
- Error handling with message for debugging.

3. **Prompts used for constructing the final LLM request inside the analyze endpoint**
- Code that will accept a repo name and a natural-language prompt, retrieve cached issues for that repo, and analyze them using an LLM. Request format.
```
{
    "repo": "owner/repository-name",
    "prompt": "Find themes across recent issues and recommend what the maintainers should fix first"
}
```
- Look up cached issues for the given repo combine the prompt + cached issues into an LLM request and let the LLM generate the analysis and return the LLM’s output in a readable response.
- Add edge cases handling.
- Add the chunk of 10 when required.
