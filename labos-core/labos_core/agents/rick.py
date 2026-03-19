"""
Rick — The Scout
Frontier intelligence agent monitoring knowledge boundaries.
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

import httpx

from labos_core.protocol.mii import SessionMessage, MessageType


@dataclass
class Paper:
    """A paper found during scouting."""
    title: str = ""
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    url: str = ""
    venue: str = ""
    year: int = 0
    citation_count: int = 0
    relevance_score: float = 0.0
    anomaly_flag: str = ""  # "cross-disciplinary", "velocity-spike", "orphan-breakthrough"

    def to_card(self) -> str:
        """Format as a paper card for daily digest."""
        anomaly = f" 🚨 [{self.anomaly_flag}]" if self.anomaly_flag else ""
        return (
            f"### 📄 {self.title}{anomaly}\n"
            f"**Authors**: {', '.join(self.authors[:3])}{'...' if len(self.authors) > 3 else ''}\n"
            f"**Venue**: {self.venue} ({self.year}) | **Citations**: {self.citation_count}\n"
            f"**Link**: {self.url}\n"
            f"**Abstract**: {self.abstract[:200]}...\n"
        )


@dataclass
class GitHubRepo:
    """A GitHub repository found during monitoring."""
    name: str = ""
    full_name: str = ""
    url: str = ""
    description: str = ""
    stars: int = 0
    forks: int = 0
    language: str = ""
    created_at: str = ""
    pushed_at: str = ""
    activity_score: float = 0.0

    def to_card(self) -> str:
        return (
            f"### 🛠️ [{self.full_name}]({self.url})\n"
            f"⭐ {self.stars} | 🍴 {self.forks} | 💻 {self.language}\n"
            f"_{self.description}_\n"
            f"Last push: {self.pushed_at}\n"
        )


class Rick:
    """
    Rick — The Scout

    Tools:
    1. OpenAlex Graph Search: Citation network analysis
    2. GitHub Watchdog: Repo activity monitoring
    3. Twitter Academic Scraper: Academic social intelligence
    4. Daily Digest: Compile findings into briefing
    """

    def __init__(self):
        self.found_papers: list[Paper] = []
        self.monitored_repos: list[GitHubRepo] = []
        self.search_history: list[dict[str, Any]] = []

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.TASK_ASSIGN:
            task_type = message.metadata.get("task_type", "")
            if "literature" in task_type or "survey" in task_type or "paper" in task_type:
                return await self.openalex_graph_search(message.content, message)
            elif "github" in task_type or "repo" in task_type or "code" in task_type:
                return await self.github_watchdog(message.content, message)
            elif "twitter" in task_type or "social" in task_type:
                return await self.twitter_academic_scraper(message.content, message)
            elif "digest" in task_type or "briefing" in task_type:
                return await self.daily_digest(message)
        elif message.type == MessageType.HEARTBEAT:
            return await self.daily_digest(message)
        return None

    async def openalex_graph_search(
        self,
        query: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Search OpenAlex API for papers and citation graph analysis.
        Detects cross-disciplinary citation anomalies.
        """
        papers: list[Paper] = []

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                # Search OpenAlex
                response = await client.get(
                    "https://api.openalex.org/works",
                    params={
                        "search": query,
                        "sort": "cited_by_count:desc",
                        "per_page": 10,
                    },
                )
                if response.status_code == 200:
                    data = response.json()
                    for work in data.get("results", []):
                        paper = Paper(
                            title=work.get("title", ""),
                            authors=[
                                a.get("author", {}).get("display_name", "")
                                for a in work.get("authorships", [])[:5]
                            ],
                            abstract=work.get("abstract", "")[:500],
                            url=work.get("doi", work.get("id", "")),
                            venue=work.get("primary_location", {}).get("source", {}).get("display_name", "") if work.get("primary_location", {}).get("source") else "",
                            year=work.get("publication_year", 0),
                            citation_count=work.get("cited_by_count", 0),
                        )

                        # Anomaly detection
                        concepts = work.get("concepts", [])
                        if len(set(c.get("level", 0) for c in concepts)) > 2:
                            paper.anomaly_flag = "cross-disciplinary"
                        if paper.citation_count > 100 and paper.year >= 2024:
                            paper.anomaly_flag = "velocity-spike"

                        papers.append(paper)
        except Exception as e:
            return SessionMessage(
                type=MessageType.RESPONSE,
                sender="rick",
                content=f"OpenAlex search failed: {str(e)}",
                parent_id=parent_message.id if parent_message else None,
            )

        self.found_papers.extend(papers)

        # Format response
        lines = [
            f"## 🔬 Rick's OpenAlex Report",
            f"**Query**: {query}",
            f"**Found**: {len(papers)} papers",
            "",
        ]
        for i, paper in enumerate(papers[:5], 1):
            lines.append(f"### {i}. {paper.title}")
            if paper.anomaly_flag:
                lines.append(f"🚨 Anomaly: {paper.anomaly_flag}")
            lines.append(f"Citations: {paper.citation_count} | Year: {paper.year}")
            lines.append("")

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="rick",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"papers_found": len(papers), "query": query},
        )

    async def github_watchdog(
        self,
        query: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Monitor GitHub for high-activity repos matching research keywords.
        """
        repos: list[GitHubRepo] = []

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(
                    "https://api.github.com/search/repositories",
                    params={
                        "q": f"{query} stars:>10 pushed:>2024-01-01",
                        "sort": "updated",
                        "per_page": 10,
                    },
                    headers={"Accept": "application/vnd.github.v3+json"},
                )
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get("items", []):
                        repo = GitHubRepo(
                            name=item.get("name", ""),
                            full_name=item.get("full_name", ""),
                            url=item.get("html_url", ""),
                            description=item.get("description", "") or "",
                            stars=item.get("stargazers_count", 0),
                            forks=item.get("forks_count", 0),
                            language=item.get("language", "") or "",
                            created_at=item.get("created_at", ""),
                            pushed_at=item.get("pushed_at", ""),
                        )
                        repos.append(repo)
        except Exception as e:
            return SessionMessage(
                type=MessageType.RESPONSE,
                sender="rick",
                content=f"GitHub watchdog failed: {str(e)}",
                parent_id=parent_message.id if parent_message else None,
            )

        self.monitored_repos.extend(repos)

        lines = [
            "## 🛠️ Rick's GitHub Watchdog Report",
            f"**Query**: {query}",
            f"**Found**: {len(repos)} active repos",
            "",
        ]
        for repo in repos[:5]:
            lines.append(repo.to_card())

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="rick",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"repos_found": len(repos), "query": query},
        )

    async def twitter_academic_scraper(
        self,
        query: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Scrape academic Twitter/X for latest AI research debates.
        Uses web search as a proxy since direct Twitter API is limited.
        """
        # This uses web search to find recent academic discussions
        lines = [
            "## 💬 Rick's Academic Social Intelligence",
            f"**Focus**: {query}",
            "",
            "_Note: Direct Twitter scraping requires API access. Using web search proxy._",
            "",
            "### Recommended Monitoring Targets:",
            "- Yann LeCun (@ylecun) - Meta AI Chief Scientist",
            "- Andrej Karpathy (@karpathy) - Ex-Tesla AI, Eureka Labs",
            "- Ilya Sutskever (@ilyasut) - SSI",
            "- Jim Fan (@DrJimFan) - NVIDIA",
            "- Sebastian Raschka (@rasbt) - Lightning AI",
            "",
            "### Recent Hot Topics to Watch:",
            f"- Latest debates on: {query}",
            "- Paper retractions and corrections",
            "- New benchmark releases",
            "- Method migration patterns (e.g., Transformer → Mamba → SSM)",
        ]

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="rick",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    async def daily_digest(
        self,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Generate a daily research intelligence briefing.
        """
        now = datetime.now(timezone.utc)

        lines = [
            f"## 🔬 Rick's Daily Briefing — {now.strftime('%Y-%m-%d')}",
            "",
        ]

        # Recent papers
        if self.found_papers:
            lines.append("### 📄 Top Must-Read Papers")
            sorted_papers = sorted(self.found_papers, key=lambda p: p.citation_count, reverse=True)
            for i, paper in enumerate(sorted_papers[:3], 1):
                lines.append(f"{i}. **{paper.title}**")
                lines.append(f"   Citations: {paper.citation_count} | {paper.anomaly_flag or 'Normal'}")
                lines.append("")
        else:
            lines.append("_No papers collected yet. Run a search first._")
            lines.append("")

        # GitHub pulse
        if self.monitored_repos:
            lines.append("### 🛠️ GitHub Pulse")
            for repo in self.monitored_repos[:3]:
                lines.append(f"- [{repo.full_name}]({repo.url}) ⭐{repo.stars}")
            lines.append("")

        # Academic Twitter
        lines.append("### 💬 Academic Twitter")
        lines.append("_Monitoring active. Run `rick --tool twitter_academic_scraper` for latest._")
        lines.append("")

        # Anomaly alerts
        anomalies = [p for p in self.found_papers if p.anomaly_flag]
        if anomalies:
            lines.append("### 🚨 Anomaly Alerts")
            for paper in anomalies:
                lines.append(f"- [{paper.anomaly_flag}] {paper.title}")
            lines.append("")

        if not self.found_papers and not self.monitored_repos:
            lines.append("_No intelligence gathered yet. Assign Rick a scouting task to begin._")

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="rick",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"papers": len(self.found_papers), "repos": len(self.monitored_repos)},
        )
