from fastapi import FastAPI
from pydantic import BaseModel

from coding_evidence import (
    get_github_profile,
    generate_github_evidence,
    get_leetcode_profile,
    generate_leetcode_evidence,
)

app = FastAPI(title="CareerLens Coding Evidence API")


class CodingRequest(BaseModel):
    github_url: str
    leetcode_username: str | None = None


@app.get("/")
def home():
    return {
        "message": "CareerLens Coding Evidence API is running"
    }


@app.post("/coding-evidence")
def coding_evidence(request: CodingRequest):

    github_profile = get_github_profile(
        request.github_url
    )

    github_evidence = []

    if "error" not in github_profile:
        github_evidence = generate_github_evidence(
            github_profile
        )

    leetcode_evidence = []

    if request.leetcode_username:
        leetcode_profile = get_leetcode_profile(
            request.leetcode_username
        )

        leetcode_evidence = generate_leetcode_evidence(
            leetcode_profile
        )

    return {
        "github": github_profile,
        "leetcode": (
            leetcode_profile
            if request.leetcode_username
            else None
        ),
        "evidence": (
            github_evidence
            + leetcode_evidence
        ),
    }