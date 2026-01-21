from pydantic import BaseModel

class RepoRequest(BaseModel):
    repo: str

class AnalyzeRequest(BaseModel):
    repo: str
    prompt: str

class AnalyzeResponse(BaseModel):
    analysis: str
