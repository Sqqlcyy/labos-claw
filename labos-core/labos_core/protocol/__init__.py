"""
.mii Protocol — Multi-agent Intelligent Interchange

Traditional LangChain/AutoGPT use "single-direction call chains (DAG)" that crash on errors.
.mii uses "Asynchronous Multi-agent Game" model:
- Agents are NOT caller/callee — they are participants in a shared session
- Each agent has independent ambitions and constraints
- Heartbeat mechanism keeps agents synchronized even when humans are away
- Git-native: all outputs through git push, no direct file writes
"""

from labos_core.protocol.mii import MiiProtocol, SessionRoom, SessionMessage, MessageType
from labos_core.protocol.heartbeat import HeartbeatEngine, HeartbeatConfig
from labos_core.protocol.ambition import AmbitionConstraint, AgentProfile
from labos_core.protocol.quest import Quest, QuestStatus, Task, TaskStatus, QuestBoard

__all__ = [
    "MiiProtocol",
    "SessionRoom",
    "SessionMessage",
    "MessageType",
    "HeartbeatEngine",
    "HeartbeatConfig",
    "AmbitionConstraint",
    "AgentProfile",
    "Quest",
    "QuestStatus",
    "Task",
    "TaskStatus",
    "QuestBoard",
]
