"""
.mii Protocol Core — Session Room & Message Passing

Agents subscribe to a Session Room (like a Feishu group).
They communicate through structured messages, not function calls.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Awaitable, Optional


class MessageType(str, Enum):
    """Types of messages in the .mii protocol."""
    TASK_ASSIGN = "task_assign"
    TASK_UPDATE = "task_update"
    TASK_COMPLETE = "task_complete"
    TASK_FAILED = "task_failed"
    QUERY = "query"
    RESPONSE = "response"
    HEARTBEAT = "heartbeat"
    PROGRESS_REPORT = "progress_report"
    ALERT = "alert"
    HUMAN_INPUT_REQUIRED = "human_input_required"
    SESSION_START = "session_start"
    SESSION_END = "session_end"
    PROPOSAL = "proposal"
    CRITIQUE = "critique"
    APPROVAL = "approval"
    REJECTION = "rejection"
    CODE_EXECUTION = "code_execution"
    ANALYSIS_RESULT = "analysis_result"
    INTELLIGENCE_BRIEFING = "intelligence_briefing"


@dataclass
class SessionMessage:
    """A structured message in the .mii protocol."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.QUERY
    sender: str = ""
    recipients: list[str] = field(default_factory=list)
    content: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    requires_response: bool = False
    parent_id: Optional[str] = None
    priority: int = 0  # 0=normal, 1=high, 2=urgent

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "sender": self.sender,
            "recipients": self.recipients,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "requires_response": self.requires_response,
            "parent_id": self.parent_id,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SessionMessage:
        data["type"] = MessageType(data["type"])
        if isinstance(data.get("timestamp"), str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)


@dataclass
class AgentEndpoint:
    """An agent subscribed to a session room."""
    name: str
    role: str
    handler: Optional[Callable[[SessionMessage], Awaitable[Optional[SessionMessage]]]] = None
    is_active: bool = True
    last_heartbeat: Optional[datetime] = None


class SessionRoom:
    """
    Virtual group meeting room for .mii protocol.
    Agents subscribe here and exchange structured messages.
    """

    def __init__(self, session_id: str, name: str, config: dict[str, Any] | None = None):
        self.session_id = session_id
        self.name = name
        self.config = config or {}
        self.agents: dict[str, AgentEndpoint] = {}
        self.message_history: list[SessionMessage] = []
        self._message_queue: asyncio.Queue[SessionMessage] = asyncio.Queue()
        self._subscribers: dict[str, list[Callable[[SessionMessage], Awaitable[None]]]] = {}
        self.created_at = datetime.now(timezone.utc)
        self.is_active = True

    def register_agent(self, agent: AgentEndpoint) -> None:
        """Register an agent to this session room."""
        self.agents[agent.name] = agent
        self._subscribers[agent.name] = []

    def subscribe(self, agent_name: str, callback: Callable[[SessionMessage], Awaitable[None]]) -> None:
        """Subscribe to messages for a specific agent."""
        if agent_name not in self._subscribers:
            self._subscribers[agent_name] = []
        self._subscribers[agent_name].append(callback)

    async def publish(self, message: SessionMessage) -> None:
        """Publish a message to the session room."""
        message.timestamp = datetime.now(timezone.utc)
        self.message_history.append(message)
        await self._message_queue.put(message)

        # Notify subscribers
        targets = message.recipients if message.recipients else list(self.agents.keys())
        for target in targets:
            if target in self._subscribers:
                for callback in self._subscribers[target]:
                    try:
                        await callback(message)
                    except Exception as e:
                        print(f"[mii] Error notifying {target}: {e}")

            # Also invoke agent handler if registered
            if target in self.agents and self.agents[target].handler:
                agent = self.agents[target]
                try:
                    response = await agent.handler(message)
                    if response:
                        response.sender = target
                        response.parent_id = message.id
                        await self.publish(response)
                except Exception as e:
                    print(f"[mii] Agent {target} handler error: {e}")

    async def broadcast(self, message: SessionMessage) -> None:
        """Broadcast a message to ALL agents in the session."""
        message.recipients = list(self.agents.keys())
        await self.publish(message)

    def get_history(
        self,
        agent_name: str | None = None,
        message_type: MessageType | None = None,
        limit: int = 50,
    ) -> list[SessionMessage]:
        """Get message history with optional filters."""
        messages = self.message_history
        if agent_name:
            messages = [
                m for m in messages
                if m.sender == agent_name or agent_name in m.recipients
            ]
        if message_type:
            messages = [m for m in messages if m.type == message_type]
        return messages[-limit:]

    def get_task_status(self) -> dict[str, Any]:
        """Get current task status summary."""
        tasks = {}
        for msg in self.message_history:
            if msg.type == MessageType.TASK_ASSIGN:
                task_id = msg.metadata.get("task_id", msg.id)
                tasks[task_id] = {
                    "assigned_to": msg.recipients,
                    "assigned_by": msg.sender,
                    "content": msg.content,
                    "status": "assigned",
                    "timestamp": msg.timestamp.isoformat(),
                }
            elif msg.type == MessageType.TASK_COMPLETE:
                task_id = msg.metadata.get("task_id")
                if task_id in tasks:
                    tasks[task_id]["status"] = "completed"
            elif msg.type == MessageType.TASK_FAILED:
                task_id = msg.metadata.get("task_id")
                if task_id in tasks:
                    tasks[task_id]["status"] = "failed"
        return tasks

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "name": self.name,
            "agents": list(self.agents.keys()),
            "message_count": len(self.message_history),
            "created_at": self.created_at.isoformat(),
            "is_active": self.is_active,
        }


class MiiProtocol:
    """
    The .mii (Multi-agent Intelligent Interchange) protocol manager.

    Manages session rooms, message routing, and agent coordination.
    Implements the "Asynchronous Multi-agent Game" model.
    """

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.sessions: dict[str, SessionRoom] = {}
        self._agent_registry: dict[str, dict[str, Any]] = {}

    def create_session(self, name: str, config: dict[str, Any] | None = None) -> SessionRoom:
        """Create a new session room."""
        session_id = f"session-{uuid.uuid4().hex[:12]}"
        room = SessionRoom(session_id, name, config or self.config.get("session", {}))
        self.sessions[session_id] = room
        return room

    def get_session(self, session_id: str) -> SessionRoom | None:
        """Get an existing session room."""
        return self.sessions.get(session_id)

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all active sessions."""
        return [s.to_dict() for s in self.sessions.values() if s.is_active]

    def register_agent_global(self, name: str, profile: dict[str, Any]) -> None:
        """Register an agent globally for session assignment."""
        self._agent_registry[name] = profile

    def assign_agent_to_session(self, session_id: str, agent_name: str) -> bool:
        """Assign a registered agent to a session."""
        if session_id not in self.sessions:
            return False
        if agent_name not in self._agent_registry:
            return False

        profile = self._agent_registry[agent_name]
        endpoint = AgentEndpoint(
            name=agent_name,
            role=profile.get("role", "unknown"),
        )
        self.sessions[session_id].register_agent(endpoint)
        return True

    def get_protocol_status(self) -> dict[str, Any]:
        """Get overall protocol status."""
        return {
            "active_sessions": len([s for s in self.sessions.values() if s.is_active]),
            "total_sessions": len(self.sessions),
            "registered_agents": len(self._agent_registry),
            "sessions": self.list_sessions(),
        }
