"""
Quest System — RPG-style Task Decomposition

Dr. Reed decomposes research proposals into:
Epic → Quest → Task → Subtask

Each quest is assigned to a specific agent.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


class QuestStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    ON_HOLD = "on_hold"


@dataclass
class Task:
    """A single actionable task within a quest."""
    id: str = field(default_factory=lambda: f"task-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    assigned_to: str = ""
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: str = ""
    error: str = ""
    dependencies: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "assigned_to": self.assigned_to,
            "status": self.status.value,
            "priority": self.priority,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error": self.error,
            "dependencies": self.dependencies,
        }


@dataclass
class Quest:
    """A collection of related tasks forming a research quest."""
    id: str = field(default_factory=lambda: f"quest-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    epic: str = ""  # Parent epic name
    assigned_to: str = ""
    status: QuestStatus = QuestStatus.PENDING
    tasks: list[Task] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    deadline: Optional[datetime] = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def add_task(self, task: Task) -> None:
        self.tasks.append(task)

    def get_progress(self) -> dict[str, Any]:
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in self.tasks if t.status == TaskStatus.FAILED)
        in_progress = sum(1 for t in self.tasks if t.status == TaskStatus.IN_PROGRESS)
        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "in_progress": in_progress,
            "percentage": (completed / total * 100) if total > 0 else 0,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "epic": self.epic,
            "assigned_to": self.assigned_to,
            "status": self.status.value,
            "tasks": [t.to_dict() for t in self.tasks],
            "progress": self.get_progress(),
            "created_at": self.created_at.isoformat(),
            "deadline": self.deadline.isoformat() if self.deadline else None,
        }


@dataclass
class Epic:
    """Top-level research goal containing multiple quests."""
    id: str = field(default_factory=lambda: f"epic-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    research_proposal: str = ""
    conference_target: str = ""
    quests: list[Quest] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: str = ""
    status: str = "active"
    metadata: dict[str, Any] = field(default_factory=dict)

    def add_quest(self, quest: Quest) -> None:
        self.quests.append(quest)

    def get_overall_progress(self) -> dict[str, Any]:
        all_tasks = [t for q in self.quests for t in q.tasks]
        total = len(all_tasks)
        completed = sum(1 for t in all_tasks if t.status == TaskStatus.COMPLETED)
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "percentage": (completed / total * 100) if total > 0 else 0,
            "quests": {q.id: q.get_progress() for q in self.quests},
        }

    def to_markdown_board(self) -> str:
        """Generate a Markdown task board for display in Feishu/Discord."""
        lines = [
            f"# 📋 {self.title}",
            f"**Conference**: {self.conference_target}",
            f"**Status**: {self.status}",
            "",
        ]

        progress = self.get_overall_progress()
        lines.append(f"**Overall Progress**: {progress['completed_tasks']}/{progress['total_tasks']} tasks ({progress['percentage']:.0f}%)")
        lines.append("")

        for quest in self.quests:
            qprog = quest.get_progress()
            status_icon = {"pending": "⏳", "active": "🔄", "completed": "✅", "failed": "❌"}.get(quest.status.value, "❓")
            lines.append(f"## {status_icon} {quest.title} → @{quest.assigned_to}")
            lines.append(f"_{quest.description}_")
            lines.append(f"Progress: {qprog['completed']}/{qprog['total']} ({qprog['percentage']:.0f}%)")
            lines.append("")

            for task in quest.tasks:
                task_icon = {
                    "pending": "⬜",
                    "in_progress": "🔵",
                    "completed": "✅",
                    "failed": "❌",
                    "blocked": "🚫",
                }.get(task.status.value, "❓")
                lines.append(f"- {task_icon} **{task.title}**")
                if task.result:
                    lines.append(f"  Result: {task.result}")
                if task.error:
                    lines.append(f"  Error: {task.error}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "research_proposal": self.research_proposal,
            "conference_target": self.conference_target,
            "quests": [q.to_dict() for q in self.quests],
            "progress": self.get_overall_progress(),
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by,
            "status": self.status,
        }


class QuestBoard:
    """
    Manages all epics and quests in a research session.
    Dr. Reed creates and manages the board.
    """

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.epics: dict[str, Epic] = {}
        self.created_at = datetime.now(timezone.utc)

    def create_epic(self, title: str, description: str, **kwargs: Any) -> Epic:
        """Create a new research epic."""
        epic = Epic(title=title, description=description, **kwargs)
        self.epics[epic.id] = epic
        return epic

    def get_epic(self, epic_id: str) -> Epic | None:
        return self.epics.get(epic_id)

    def update_task_status(self, task_id: str, status: TaskStatus, result: str = "", error: str = "") -> bool:
        """Update a task's status across all epics/quests."""
        for epic in self.epics.values():
            for quest in epic.quests:
                for task in quest.tasks:
                    if task.id == task_id:
                        task.status = status
                        if result:
                            task.result = result
                        if error:
                            task.error = error
                        if status == TaskStatus.IN_PROGRESS:
                            task.started_at = datetime.now(timezone.utc)
                        elif status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                            task.completed_at = datetime.now(timezone.utc)
                        return True
        return False

    def get_all_tasks_for_agent(self, agent_name: str) -> list[dict[str, Any]]:
        """Get all tasks assigned to a specific agent."""
        tasks = []
        for epic in self.epics.values():
            for quest in epic.quests:
                for task in quest.tasks:
                    if task.assigned_to == agent_name:
                        tasks.append({
                            "epic": epic.title,
                            "quest": quest.title,
                            **task.to_dict(),
                        })
        return tasks

    def get_board_summary(self) -> str:
        """Get a summary of the entire quest board."""
        if not self.epics:
            return "No active research epics."

        lines = ["# 📊 LabOS Quest Board Summary", ""]
        for epic in self.epics.values():
            progress = epic.get_overall_progress()
            lines.append(f"## {epic.title}")
            lines.append(f"Conference: {epic.conference_target} | Progress: {progress['completed_tasks']}/{progress['total_tasks']} ({progress['percentage']:.0f}%)")
            for quest in epic.quests:
                qprog = quest.get_progress()
                lines.append(f"  - {quest.title} (@{quest.assigned_to}): {qprog['completed']}/{qprog['total']}")
            lines.append("")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "epic_count": len(self.epics),
            "epics": [e.to_dict() for e in self.epics.values()],
            "created_at": self.created_at.isoformat(),
        }
