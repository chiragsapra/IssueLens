import os
from typing import List, Tuple

from openai import OpenAI

from repositories.issues_repo import IssueRepository
from utils.chunking import chunk_list
from dotenv import load_dotenv
load_dotenv()

class AnalysisService:
    """
    Handles analysis of cached GitHub issues using an LLM.
    """

    def __init__(self):
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise RuntimeError("GITHUB_TOKEN is not set")

        self.issue_repo = IssueRepository()
        self.llm_client = OpenAI(
            api_key=github_token,
            base_url="https://models.inference.ai.azure.com",
        )

    # -------------------------
    # Internal LLM call
    # -------------------------
    def _call_llm(self, prompt: str) -> str:
        """
        Sends a prompt to the LLM and returns generated text.
        """
        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a senior software engineer analyzing GitHub issues."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content

        except Exception as exc:
            print("GitHub Models error:", exc)
            raise RuntimeError(str(exc))

    # -------------------------
    # Public API
    # -------------------------
    def analyze_repo(self, repo: str, user_prompt: str) -> str:
        """
        Fetch cached issues for a repo, analyze them using an LLM,
        and return a synthesized natural-language analysis.
        """

        issues: List[Tuple[str, str, str]] = self.issue_repo.get_issues_by_repo(repo)

        if not issues:
            raise ValueError("No cached issues found for this repository")

        partial_analyses: List[str] = []

        for chunk in chunk_list(issues, chunk_size=10):
            issues_text = "\n\n".join(
                f"- Title: {title}\n"
                f"  Body: {body or 'No description'}\n"
                f"  Created: {created_at}"
                for title, body, created_at in chunk
            )

            prompt = f"""
Repository: {repo}

User request:
{user_prompt}

Issues:
{issues_text}
"""

            partial_analyses.append(self._call_llm(prompt))

        # Final synthesis step if multiple chunks were processed
        if len(partial_analyses) > 1:
            synthesis_prompt = f"""
Combine the following analyses into one clear, concise, and actionable summary.
Remove duplicates and prioritize the most important findings.

Analyses:
{chr(10).join(partial_analyses)}
"""
            return self._call_llm(synthesis_prompt)

        return partial_analyses[0]
