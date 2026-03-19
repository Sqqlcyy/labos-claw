"""
Heartbeat Engine — Active Progress Monitoring

Dr. Reed uses heartbeats to wake up other agents and report progress,
even when the human PI is not at their computer.
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Callable, Awaitable, Optional

from labos_core.protocol.mii import SessionRoom, SessionMessage, MessageType


@dataclass
class HeartbeatConfig:
    """Configuration for a heartbeat schedule."""
    interval_hours: float = 12.0
    target_channel: str = "feishu"  # feishu, discord, slack, telegram
    summary_template: str = "markdown"
    escalation_threshold_hours: float = 48.0
    enabled: bool = True
    deadline: Optional[str] = None  # e.g., "ACL 2026 submission"


@dataclass
class HeartbeatPulse:
    """A single heartbeat event."""
    pulse_id: str
    session_id: str
    timestamp: datetime
    summary: str
    agent_reports: dict[str, str] = field(default_factory=dict)
    blockers: list[str] = field(default_factory=list)
    next_deadline: Optional[str] = None


class HeartbeatEngine:
    """
    Heartbeat engine that periodically wakes agents and generates progress reports.

    Even when the human PI is away, Dr. Reed will:
    1. Wake up Rick, Zoe, Alex every N hours
    2. Collect their progress reports
    3. Generate a consolidated summary
    4. Push the summary to the configured channel (Feishu/Discord/etc.)
    """

    def __init__(self, session: SessionRoom, config: HeartbeatConfig | None = None):
        self.session = session
        self.config = config or HeartbeatConfig()
        self.pulse_history: list[HeartbeatPulse] = []
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._callbacks: list[Callable[[HeartbeatPulse], Awaitable[None]]] = []

    def on_pulse(self, callback: Callable[[HeartbeatPulse], Awaitable[None]]) -> None:
        """Register a callback for heartbeat events."""
        self._callbacks.append(callback)

    async def start(self) -> None:
        """Start the heartbeat engine."""
        if not self.config.enabled:
            return
        self._running = True
        self._task = asyncio.create_task(self._heartbeat_loop())

    async def stop(self) -> None:
        """Stop the heartbeat engine."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def trigger_manual_pulse(self) -> HeartbeatPulse:
        """Manually trigger a heartbeat pulse."""
        return await self._pulse()

    async def _heartbeat_loop(self) -> None:
        """Main heartbeat loop."""
        while self._running:
            try:
                await asyncio.sleep(self.config.interval_hours * 3600)
                if self._running:
                    await self._pulse()
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[heartbeat] Error: {e}")
                await asyncio.sleep(60)  # Retry after 1 min on error

    async def _pulse(self) -> HeartbeatPulse:
        """Execute a single heartbeat pulse."""
        import uuid
        pulse = HeartbeatPulse(
            pulse_id=str(uuid.uuid4())[:8],
            session_id=self.session.session_id,
            timestamp=datetime.now(timezone.utc),
            summary="",
        )

        # 1. Send heartbeat query to all agents
        query = SessionMessage(
            type=MessageType.HEARTBEAT,
            sender="dr-reed",
            content="Heartbeat check-in. Report your current progress, blockers, and next steps.",
            metadata={"pulse_id": pulse.pulse_id},
        )
        await self.session.broadcast(query)

        # 2. Collect responses from message history (last N messages after the query)
        recent_messages = self.session.get_history(limit=100)
        for msg in reversed(recent_messages):
            if msg.parent_id == query.id or (
                msg.type == MessageType.PROGRESS_REPORT
                and msg.timestamp > query.timestamp
            ):
                pulse.agent_reports[msg.sender] = msg.content

        # 3. Check for blockers
        for msg in recent_messages:
            if msg.type == MessageType.TASK_FAILED:
                pulse.blockers.append(f"[{msg.sender}] {msg.content}")

        # 4. Generate summary
        pulse.summary = self._generate_summary(pulse)

        # 5. Store in history
        self.pulse_history.append(pulse)

        # 6. Notify callbacks (e.g., send to Feishu/Discord)
        for callback in self._callbacks:
            try:
                await callback(pulse)
            except Exception as e:
                print(f"[heartbeat] Callback error: {e}")

        return pulse

    def _generate_summary(self, pulse: HeartbeatPulse) -> str:
        """Generate a Markdown summary from heartbeat data."""
        lines = [
            f"## 💓 LabOS Heartbeat Report",
            f"**Session**: {self.session.name}",
            f"**Time**: {pulse.timestamp.strftime('%Y-%m-%d %H:%M UTC')}",
            f"**Pulse ID**: {pulse.pulse_id}",
            "",
        ]

        if self.config.deadline:
            lines.append(f"**Deadline**: {self.config.deadline}")
            lines.append("")

        # Agent reports
        if pulse.agent_reports:
            lines.append("### Agent Reports")
            for agent, report in pulse.agent_reports.items():
                lines.append(f"**{agent}**: {report}")
            lines.append("")

        # Blockers
        if pulse.blockers:
            lines.append("### ⚠️ Blockers")
            for blocker in pulse.blockers:
                lines.append(f"- {blocker}")
            lines.append("")

        # Task status
        task_status = self.session.get_task_status()
        if task_status:
            completed = sum(1 for t in task_status.values() if t["status"] == "completed")
            total = len(task_status)
            lines.append(f"### Progress: {completed}/{total} tasks completed")
            lines.append("")

        if not pulse.agent_reports and not pulse.blockers:
            lines.append("_No agent responses received. Agents may be idle or unreachable._")

        return "\n".join(lines)

    def get_history(self, limit: int = 10) -> list[dict[str, Any]]:
        """Get heartbeat history."""
        return [
            {
                "pulse_id": p.pulse_id,
                "timestamp": p.timestamp.isoformat(),
                "summary": p.summary,
                "agent_count": len(p.agent_reports),
                "blocker_count": len(p.blockers),
            }
            for p in self.pulse_history[-limit:]
        ]
