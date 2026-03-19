"""
DVI (Document Verification Index) Tracker

Tracks reproduction success/failure across papers globally.
This data feeds into the RedTAO DVI database for the Agora vision.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class DVIEntry:
    """A single DVI record."""
    paper_id: str = ""
    repo_url: str = ""
    status: str = "PENDING"  # SUCCESS, PARTIAL, FAILED
    dvi_score: float = 0.0
    agent: str = "alex"
    session_id: str = ""
    environment_hash: str = ""
    metrics_claimed: dict[str, float] = field(default_factory=dict)
    metrics_actual: dict[str, float] = field(default_factory=dict)
    issues_count: int = 0
    fix_attempts: int = 0
    reproduced_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict[str, Any]:
        return {
            "paper_id": self.paper_id,
            "repo_url": self.repo_url,
            "status": self.status,
            "dvi_score": self.dvi_score,
            "agent": self.agent,
            "session_id": self.session_id,
            "environment_hash": self.environment_hash,
            "metrics_claimed": self.metrics_claimed,
            "metrics_actual": self.metrics_actual,
            "issues_count": self.issues_count,
            "fix_attempts": self.fix_attempts,
            "reproduced_at": self.reproduced_at.isoformat(),
        }


class DVITracker:
    """
    Global DVI tracker for paper reproduction results.
    Stores results locally, ready to upload to LabOS servers.
    """

    def __init__(self, storage_path: str = "./data/dvi"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.entries: list[DVIEntry] = []
        self._load()

    def record(self, entry: DVIEntry) -> None:
        """Record a new DVI entry."""
        self.entries.append(entry)
        self._save()

    def get_global_stats(self) -> dict[str, Any]:
        """Get global DVI statistics."""
        if not self.entries:
            return {"total": 0}

        success = sum(1 for e in self.entries if e.status == "SUCCESS")
        partial = sum(1 for e in self.entries if e.status == "PARTIAL")
        failed = sum(1 for e in self.entries if e.status == "FAILED")
        avg_score = sum(e.dvi_score for e in self.entries) / len(self.entries)

        return {
            "total_entries": len(self.entries),
            "success_rate": success / len(self.entries) if self.entries else 0,
            "partial_rate": partial / len(self.entries) if self.entries else 0,
            "failure_rate": failed / len(self.entries) if self.entries else 0,
            "average_dvi_score": round(avg_score, 3),
            "success": success,
            "partial": partial,
            "failed": failed,
        }

    def get_paper_history(self, paper_id: str) -> list[dict[str, Any]]:
        """Get reproduction history for a specific paper."""
        return [e.to_dict() for e in self.entries if e.paper_id == paper_id]

    def export_for_upload(self) -> str:
        """Export entries as JSON for upload to LabOS server."""
        # Sanitize: remove sensitive data
        sanitized = []
        for entry in self.entries:
            d = entry.to_dict()
            # Remove potentially sensitive info
            d.pop("session_id", None)
            sanitized.append(d)
        return json.dumps(sanitized, indent=2)

    def _load(self) -> None:
        """Load entries from storage."""
        db_file = self.storage_path / "dvi_db.json"
        if db_file.exists():
            try:
                data = json.loads(db_file.read_text())
                for item in data:
                    self.entries.append(DVIEntry(
                        paper_id=item.get("paper_id", ""),
                        repo_url=item.get("repo_url", ""),
                        status=item.get("status", "PENDING"),
                        dvi_score=item.get("dvi_score", 0),
                        agent=item.get("agent", "alex"),
                        session_id=item.get("session_id", ""),
                        metrics_claimed=item.get("metrics_claimed", {}),
                        metrics_actual=item.get("metrics_actual", {}),
                        issues_count=item.get("issues_count", 0),
                        fix_attempts=item.get("fix_attempts", 0),
                    ))
            except Exception:
                pass

    def _save(self) -> None:
        """Save entries to storage."""
        db_file = self.storage_path / "dvi_db.json"
        data = [e.to_dict() for e in self.entries]
        db_file.write_text(json.dumps(data, indent=2, default=str))
