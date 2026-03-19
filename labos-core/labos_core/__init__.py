"""
LabOS Core - .mii Protocol Layer
Multi-agent Intelligent Interchange for Research Orchestration.

Core Philosophy: "AI is exoskeleton, humans are the brain."
"""

__version__ = "1.0.0"
__author__ = "LabOS Team"

from labos_core.protocol.mii import MiiProtocol, SessionRoom
from labos_core.protocol.heartbeat import HeartbeatEngine
from labos_core.protocol.ambition import AmbitionConstraint

__all__ = [
    "MiiProtocol",
    "SessionRoom",
    "HeartbeatEngine",
    "AmbitionConstraint",
]
