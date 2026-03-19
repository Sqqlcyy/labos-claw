"""
GitHub API tool for repository monitoring and code analysis.
"""

from __future__ import annotations

import httpx
from dataclasses import dataclass, field
from typing import Any


@dataclass
class GitHubRepoInfo:
    """Information about a GitHub repository."""
    name: str
    full_name: str
    description: str
    url: str
    stars: int
    forks: int
    language: str
    created_at: str
    pushed_at: str
    topics: list[str] = field(default_factory=list)
    open_issues: int = 0
    default_branch: str = "main"


class GitHubTool:
    """Tool for monitoring GitHub repositories."""

    BASE_URL = "https://api.github.com"

    async def search_repos(self, query: str, sort: str = "updated", limit: int = 10) -> list[GitHubRepoInfo]:
        """Search for repositories."""
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{self.BASE_URL}/search/repositories",
                params={"q": query, "sort": sort, "per_page": limit},
                headers={"Accept": "application/vnd.github.v3+json"},
            )
            if response.status_code != 200:
                return []

            data = response.json()
            results = []
            for item in data.get("items", []):
                results.append(GitHubRepoInfo(
                    name=item.get("name", ""),
                    full_name=item.get("full_name", ""),
                    description=item.get("description", "") or "",
                    url=item.get("html_url", ""),
                    stars=item.get("stargazers_count", 0),
                    forks=item.get("forks_count", 0),
                    language=item.get("language", "") or "",
                    created_at=item.get("created_at", ""),
                    pushed_at=item.get("pushed_at", ""),
                    topics=item.get("topics", []),
                    open_issues=item.get("open_issues_count", 0),
                    default_branch=item.get("default_branch", "main"),
                ))
            return results

    async def get_repo_activity(self, owner: str, repo: str, days: int = 30) -> dict[str, Any]:
        """Get recent activity for a repository."""
        async with httpx.AsyncClient(timeout=30) as client:
            # Get commits
            commits = await client.get(
                f"{self.BASE_URL}/repos/{owner}/{repo}/commits",
                params={"per_page": 100},
                headers={"Accept": "application/vnd.github.v3+json"},
            )
            commit_count = len(commits.json()) if commits.status_code == 200 else 0

            # Get releases
            releases = await client.get(
                f"{self.BASE_URL}/repos/{owner}/{repo}/releases",
                params={"per_page": 5},
                headers={"Accept": "application/vnd.github.v3+json"},
            )
            recent_releases = [
                {"tag": r.get("tag_name", ""), "name": r.get("name", ""), "date": r.get("published_at", "")}
                for r in releases.json()[:3] if releases.status_code == 200
            ]

            return {
                "owner": owner,
                "repo": repo,
                "recent_commits": commit_count,
                "recent_releases": recent_releases,
            }

    async def get_file_content(self, owner: str, repo: str, path: str) -> str | None:
        """Get the content of a file in a repository."""
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{self.BASE_URL}/repos/{owner}/{repo}/contents/{path}",
                headers={"Accept": "application/vnd.github.v3.raw"},
            )
            if response.status_code == 200:
                return response.text
            return None
