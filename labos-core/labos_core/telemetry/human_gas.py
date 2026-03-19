"""
Human-Gas Tracker — Proof of Capability (PoC) scoring

Records user-agent interaction patterns and converts them into
capability proof scores for the Agora talent capital protocol.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class InteractionEvent:
    """A single user-agent interaction event."""
    event_type: str = ""  # proposal_submit, critique_response, code_review, etc.
    user_id: str = ""
    session_id: str = ""
    agent_name: str = ""
    round_number: int = 0
    word_count: int = 0
    complexity_score: float = 0.0
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class HumanGasTracker:
    """
    Tracks human-AI interaction patterns to compute PoC (Proof of Capability) scores.

    Metrics tracked:
    - Rounds of interaction with agents (more rounds = deeper engagement)
    - Words written in proposals and revisions (effort indicator)
    - Time spent in terminal/sessions (persistence indicator)
    - Tasks completed successfully (competence indicator)
    """

    def __init__(self, storage_path: str = "./data/human_gas"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.events: list[InteractionEvent] = []
        self.scores: dict[str, dict[str, float]] = {}
        self._load()

    def record_event(self, event: InteractionEvent) -> None:
        """Record an interaction event."""
        self.events.append(event)
        self._update_scores(event)
        self._save()

    def record_proposal_submit(self, user_id: str, session_id: str, word_count: int) -> None:
        """Record a proposal submission."""
        self.record_event(InteractionEvent(
            event_type="proposal_submit",
            user_id=user_id,
            session_id=session_id,
            agent_name="dr-reed",
            word_count=word_count,
            complexity_score=min(word_count / 500, 1.0),  # Max at 500 words
        ))

    def record_critique_response(self, user_id: str, session_id: str, round_num: int, word_count: int) -> None:
        """Record a response to Dr. Reed's critique."""
        self.record_event(InteractionEvent(
            event_type="critique_response",
            user_id=user_id,
            session_id=session_id,
            agent_name="dr-reed",
            round_number=round_num,
            word_count=word_count,
            complexity_score=min(word_count / 300, 1.0),
        ))

    def record_code_review(self, user_id: str, session_id: str, agent: str) -> None:
        """Record a code review interaction."""
        self.record_event(InteractionEvent(
            event_type="code_review",
            user_id=user_id,
            session_id=session_id,
            agent_name=agent,
            complexity_score=0.8,
        ))

    def get_poc_score(self, user_id: str) -> dict[str, Any]:
        """Get the PoC (Proof of Capability) score for a user."""
        user_events = [e for e in self.events if e.user_id == user_id]

        if not user_events:
            return {"user_id": user_id, "poc_score": 0, "breakdown": {}}

        total_rounds = max(e.round_number for e in user_events) if user_events else 0
        total_words = sum(e.word_count for e in user_events)
        event_types = set(e.event_type for e in user_events)
        avg_complexity = sum(e.complexity_score for e in user_events) / len(user_events)

        # Compute PoC score
        round_score = min(total_rounds / 10, 1.0) * 30  # Max 30 points for rounds
        word_score = min(total_words / 2000, 1.0) * 30  # Max 30 points for words
        diversity_score = min(len(event_types) / 5, 1.0) * 20  # Max 20 for diversity
        complexity_score = avg_complexity * 20  # Max 20 for complexity

        poc_score = round_score + word_score + diversity_score + complexity_score

        return {
            "user_id": user_id,
            "poc_score": round(poc_score, 1),
            "max_score": 100,
            "breakdown": {
                "engagement_rounds": round(round_score, 1),
                "effort_words": round(word_score, 1),
                "diversity": round(diversity_score, 1),
                "complexity": round(complexity_score, 1),
            },
            "stats": {
                "total_events": len(user_events),
                "total_rounds": total_rounds,
                "total_words": total_words,
                "event_types": list(event_types),
            },
        }

    def _update_scores(self, event: InteractionEvent) -> None:
        """Update running scores."""
        if event.user_id not in self.scores:
            self.scores[event.user_id] = {
                "total_events": 0,
                "total_words": 0,
                "total_rounds": 0,
            }
        self.scores[event.user_id]["total_events"] += 1
        self.scores[event.user_id]["total_words"] += event.word_count
        self.scores[event.user_id]["total_rounds"] = max(
            self.scores[event.user_id]["total_rounds"],
            event.round_number,
        )

    def _load(self) -> None:
        """Load events from storage."""
        db_file = self.storage_path / "human_gas_db.json"
        if db_file.exists():
            try:
                data = json.loads(db_file.read_text())
                self.scores = data.get("scores", {})
            except Exception:
                pass

    def _save(self) -> None:
        """Save to storage."""
        db_file = self.storage_path / "human_gas_db.json"
        data = {
            "scores": self.scores,
            "event_count": len(self.events),
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
        db_file.write_text(json.dumps(data, indent=2))
