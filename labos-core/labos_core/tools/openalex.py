"""
OpenAlex API tool for academic paper search and citation analysis.
"""

from __future__ import annotations

import httpx
from dataclasses import dataclass
from typing import Any


@dataclass
class OpenAlexResult:
    """Result from OpenAlex API."""
    title: str
    authors: list[str]
    abstract: str
    doi: str
    year: int
    citation_count: int
    venue: str
    concepts: list[dict[str, Any]]
    openalex_id: str


class OpenAlexTool:
    """Tool for searching academic papers via OpenAlex API."""

    BASE_URL = "https://api.openalex.org"

    async def search(self, query: str, limit: int = 10) -> list[OpenAlexResult]:
        """Search for papers."""
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{self.BASE_URL}/works",
                params={"search": query, "sort": "cited_by_count:desc", "per_page": limit},
            )
            if response.status_code != 200:
                return []

            data = response.json()
            results = []
            for work in data.get("results", []):
                results.append(OpenAlexResult(
                    title=work.get("title", ""),
                    authors=[a.get("author", {}).get("display_name", "") for a in work.get("authorships", [])[:5]],
                    abstract=work.get("abstract", "")[:500],
                    doi=work.get("doi", ""),
                    year=work.get("publication_year", 0),
                    citation_count=work.get("cited_by_count", 0),
                    venue=work.get("primary_location", {}).get("source", {}).get("display_name", "") if work.get("primary_location", {}).get("source") else "",
                    concepts=[{"name": c.get("display_name", ""), "level": c.get("level", 0)} for c in work.get("concepts", [])[:5]],
                    openalex_id=work.get("id", ""),
                ))
            return results

    async def get_citation_graph(self, paper_id: str) -> dict[str, Any]:
        """Get citation graph for a paper."""
        async with httpx.AsyncClient(timeout=30) as client:
            # Get paper details
            response = await client.get(f"{self.BASE_URL}/works/{paper_id}")
            if response.status_code != 200:
                return {"error": "Paper not found"}

            work = response.json()

            # Get citations (papers that cite this one)
            cited_by = await client.get(
                f"{self.BASE_URL}/works",
                params={"filter": f"cites:{paper_id}", "per_page": 10, "sort": "cited_by_count:desc"},
            )
            citing_papers = [
                {"title": w.get("title", ""), "year": w.get("publication_year", 0), "citations": w.get("cited_by_count", 0)}
                for w in cited_by.json().get("results", []) if cited_by.status_code == 200
            ]

            # Get references (papers this one cites)
            references = work.get("referenced_works", [])[:10]

            return {
                "paper": {"title": work.get("title", ""), "citations": work.get("cited_by_count", 0)},
                "cited_by": citing_papers,
                "references_count": len(references),
            }
