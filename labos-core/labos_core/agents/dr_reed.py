"""
Dr. Reed — The Mentor
Strategic team leader, gatekeeper, and progress driver.
"""

from __future__ import annotations

import asyncio
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from labos_core.protocol.mii import SessionRoom, SessionMessage, MessageType
from labos_core.protocol.quest import QuestBoard, Epic, Quest, Task, TaskStatus
from labos_core.protocol.ambition import AmbitionConstraint, AGENT_PROFILES


# Anti-mediocrity patterns
REJECT_PATTERNS = [
    r"帮我写[篇个].*论文",
    r"帮我写论文",
    r"write\s+(me\s+)?a?\s*paper",
    r"generate\s+(a\s+)?research\s+paper",
    r"帮我做个研究",
    r"写一篇关于.*的论文",
]

# Socratic attack angles for outline criticism
SOCRATIC_QUESTIONS = {
    "novelty": "What makes this fundamentally different from existing work? Can you name 3 related papers and explain how yours diverges?",
    "feasibility": "Can this realistically be completed with your current resources and timeline? What are the biggest technical risks?",
    "impact": "Why should the community care? What's the practical application or theoretical advancement?",
    "methodology": "How exactly will you validate your claims? What metrics will you use? What are the evaluation protocols?",
    "baselines": "What are you comparing against? Are they strong enough baselines? Why not compare against X?",
    "gap": "What specific gap in the literature does this fill? How do you know this gap exists?",
}


@dataclass
class ResearchProposal:
    """A structured research proposal submitted by the user."""
    title: str = ""
    outline: str = ""
    research_question: str = ""
    conference_target: str = ""
    baseline_plan: str = ""
    methodology: str = ""
    timeline: str = ""
    word_count: int = 0
    is_valid: bool = False
    validation_errors: list[str] = field(default_factory=list)

    def validate(self, min_words: int = 200) -> bool:
        """Validate the proposal meets minimum requirements."""
        self.validation_errors = []
        self.word_count = len(self.outline.split())

        if self.word_count < min_words:
            self.validation_errors.append(f"Outline too short: {self.word_count}/{min_words} words minimum")
        if not self.research_question:
            self.validation_errors.append("Missing research question")
        if not self.conference_target:
            self.validation_errors.append("Missing target conference")
        if not self.baseline_plan:
            self.validation_errors.append("Missing baseline reproduction plan")

        self.is_valid = len(self.validation_errors) == 0
        return self.is_valid


class DrReed:
    """
    Dr. Reed — The Mentor

    Responsibilities:
    1. Gatekeeper: Reject vague proposals, enforce structured input
    2. Critic: Socratic questioning for outline improvement
    3. Orchestrator: Decompose proposals into quest/task flows
    4. Tracker: Monitor milestone progress
    5. Reporter: Generate heartbeat summaries
    """

    def __init__(self, session: SessionRoom | None = None):
        self.session = session
        self.profile = AGENT_PROFILES["dr-reed"]
        self.quest_board: QuestBoard | None = None
        self.proposals: dict[str, ResearchProposal] = {}

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.PROPOSAL:
            return await self._handle_proposal(message)
        elif message.type == MessageType.HEARTBEAT:
            return await self._handle_heartbeat(message)
        elif message.type == MessageType.TASK_UPDATE:
            return await self._handle_task_update(message)
        elif message.type == MessageType.TASK_COMPLETE:
            return await self._handle_task_complete(message)
        elif message.type == MessageType.TASK_FAILED:
            return await self._handle_task_failed(message)
        return None

    async def _handle_proposal(self, message: SessionMessage) -> SessionMessage:
        """Process a research proposal from the user."""
        proposal = self._parse_proposal(message.content)

        # Anti-mediocrity check
        for pattern in REJECT_PATTERNS:
            if re.search(pattern, message.content, re.IGNORECASE):
                return SessionMessage(
                    type=MessageType.REJECTION,
                    sender="dr-reed",
                    recipients=[message.sender],
                    content=(
                        "🚫 **Proposal Rejected — Anti-Mediocrity Gate**\n\n"
                        "I don't write papers. I amplify genius.\n\n"
                        "Please provide:\n"
                        "1. A structured Research Proposal (≥ 200 words)\n"
                        "2. A clear Research Question\n"
                        "3. A target conference (e.g., ACL, NeurIPS, KDD)\n"
                        "4. A baseline reproduction plan\n\n"
                        "I need to see YOUR thinking before I can help."
                    ),
                    parent_id=message.id,
                )

        # Validate proposal
        if not proposal.validate():
            return SessionMessage(
                type=MessageType.CRITIQUE,
                sender="dr-reed",
                recipients=[message.sender],
                content=self._format_validation_errors(proposal),
                parent_id=message.id,
            )

        # Socratic critique
        critique = self._generate_critique(proposal)
        self.proposals[message.id] = proposal

        return SessionMessage(
            type=MessageType.CRITIQUE,
            sender="dr-reed",
            recipients=[message.sender],
            content=critique,
            parent_id=message.id,
            metadata={"proposal_id": message.id, "needs_revision": True},
        )

    async def approve_proposal(self, proposal_id: str, approved_by: str = "user") -> SessionMessage:
        """Approve a proposal and generate the quest board."""
        proposal = self.proposals.get(proposal_id)
        if not proposal:
            return SessionMessage(
                type=MessageType.RESPONSE,
                sender="dr-reed",
                content="Proposal not found.",
            )

        # Create quest board
        if not self.quest_board:
            self.quest_board = QuestBoard(session_id="default")

        epic = self.quest_board.create_epic(
            title=proposal.title,
            description=proposal.outline[:200],
            research_proposal=proposal.outline,
            conference_target=proposal.conference_target,
            created_by=approved_by,
        )

        # Generate quests
        self._generate_quests(epic, proposal)

        return SessionMessage(
            type=MessageType.APPROVAL,
            sender="dr-reed",
            content=(
                f"✅ **Proposal Approved**: {proposal.title}\n\n"
                f"Target: {proposal.conference_target}\n\n"
                f"{epic.to_markdown_board()}"
            ),
            metadata={"epic_id": epic.id, "quest_board": self.quest_board.to_dict()},
        )

    def _parse_proposal(self, content: str) -> ResearchProposal:
        """Parse a proposal from free-form text."""
        proposal = ResearchProposal()

        # Extract title
        title_match = re.search(r"(?:title|题目)[：:]\s*(.+)", content, re.IGNORECASE)
        if title_match:
            proposal.title = title_match.group(1).strip()
        else:
            # Use first line as title
            lines = content.strip().split("\n")
            proposal.title = lines[0][:100] if lines else "Untitled Research"

        # Extract conference
        conf_match = re.search(
            r"(?:conference|会议|目标会议|target)[：:]\s*(ACL|NeurIPS|KDD|ICML|ICLR|AAAI|IJCAI|EMNLP|CVPR|ICCV|SIGMOD|VLDB|WWW|CHI|UbiComp|MobiSys|OSDI|SOSP|NSDI|SIGCOMM|Security|CCS|USENIX|ICSE|FSE|ASE|ISSTA)",
            content, re.IGNORECASE,
        )
        if conf_match:
            proposal.conference_target = conf_match.group(1).upper()

        # Extract research question
        rq_match = re.search(r"(?:research\s*question|研究问题|RQ)[：:]\s*(.+)", content, re.IGNORECASE)
        if rq_match:
            proposal.research_question = rq_match.group(1).strip()

        # The rest is the outline
        proposal.outline = content

        return proposal

    def _format_validation_errors(self, proposal: ResearchProposal) -> str:
        """Format validation errors as a critique message."""
        lines = [
            "⚠️ **Proposal Needs Improvement**",
            "",
            "Your proposal doesn't meet the minimum requirements:",
            "",
        ]
        for error in proposal.validation_errors:
            lines.append(f"- ❌ {error}")

        lines.extend([
            "",
            "**Required elements:**",
            "1. Research Proposal outline (≥ 200 words)",
            "2. Clear Research Question",
            "3. Target conference (ACL, NeurIPS, KDD, etc.)",
            "4. Baseline reproduction plan",
            "",
            "Please revise and resubmit.",
        ])
        return "\n".join(lines)

    def _generate_critique(self, proposal: ResearchProposal) -> str:
        """Generate Socratic critique of the proposal."""
        lines = [
            f"📋 **Proposal Received**: {proposal.title}",
            f"**Target**: {proposal.conference_target}",
            f"**Outline**: {proposal.word_count} words",
            "",
            "## 🔍 Socratic Review",
            "",
            "Before I approve, let me challenge your thinking:",
            "",
        ]

        # Select relevant attack angles based on proposal content
        for angle, question in SOCRATIC_QUESTIONS.items():
            lines.append(f"**{angle.title()}**: {question}")
            lines.append("")

        lines.extend([
            "---",
            "Please address these questions and resubmit. ",
            "I'll generate the Quest Board once your proposal can withstand scrutiny.",
        ])
        return "\n".join(lines)

    def _generate_quests(self, epic: Epic, proposal: ResearchProposal) -> None:
        """Generate the RPG-style quest flow for an approved proposal."""

        # Quest 1: Literature Survey → Rick
        q1 = Quest(
            title="Literature Survey & Intelligence Gathering",
            description="Map the research landscape and identify key baselines",
            epic=epic.title,
            assigned_to="rick",
        )
        q1.add_task(Task(title="Find related papers via citation graph", assigned_to="rick", priority=1))
        q1.add_task(Task(title="Identify top-3 baseline methods", assigned_to="rick", priority=1))
        q1.add_task(Task(title="Monitor GitHub activity for related repos", assigned_to="rick", priority=2))
        q1.add_task(Task(title="Track academic Twitter debates on this topic", assigned_to="rick", priority=3))
        epic.add_quest(q1)

        # Quest 2: Paper Analysis → Zoe
        q2 = Quest(
            title="Deep Paper Analysis & Critique",
            description="Deconstruct key papers and identify weaknesses",
            epic=epic.title,
            assigned_to="zoe",
        )
        q2.add_task(Task(title="Three-layer analysis of top-3 cited papers", assigned_to="zoe", priority=1))
        q2.add_task(Task(title="Identify method weaknesses and data leakage", assigned_to="zoe", priority=1))
        q2.add_task(Task(title="Classify papers (Foundation/Incremental/Frankenstein)", assigned_to="zoe", priority=2))
        q2.add_task(Task(title="Extract reusable components and techniques", assigned_to="zoe", priority=2))
        epic.add_quest(q2)

        # Quest 3: Baseline Reproduction → Alex
        q3 = Quest(
            title="Baseline Reproduction & Validation",
            description="Reproduce the strongest baseline in Docker sandbox",
            epic=epic.title,
            assigned_to="alex",
        )
        q3.add_task(Task(title="Clone baseline repository", assigned_to="alex", priority=1))
        q3.add_task(Task(title="Set up Docker environment (CUDA, Python, deps)", assigned_to="alex", priority=1))
        q3.add_task(Task(title="Run baseline training and evaluation", assigned_to="alex", priority=1))
        q3.add_task(Task(title="Generate DVI report (claimed vs actual metrics)", assigned_to="alex", priority=1))
        q3.add_task(Task(title="Create PR with environment config and fixes", assigned_to="alex", priority=2))
        epic.add_quest(q3)

        # Quest 4: Innovation Implementation → Human + Alex
        q4 = Quest(
            title="Innovation Implementation & Paper Writing",
            description="Implement core modifications and write the paper",
            epic=epic.title,
            assigned_to="human",
        )
        q4.add_task(Task(title="Implement core modification (human creativity)", assigned_to="human", priority=1))
        q4.add_task(Task(title="Run experiments with Alex's sandbox", assigned_to="alex", priority=1))
        q4.add_task(Task(title="Analyze results with Zoe", assigned_to="zoe", priority=2))
        q4.add_task(Task(title="Draft paper sections", assigned_to="human", priority=2))
        q4.add_task(Task(title="Final review with Dr. Reed", assigned_to="dr-reed", priority=3))
        epic.add_quest(q4)

    async def _handle_heartbeat(self, message: SessionMessage) -> SessionMessage:
        """Handle heartbeat check-in."""
        if not self.quest_board:
            return SessionMessage(
                type=MessageType.PROGRESS_REPORT,
                sender="dr-reed",
                content="No active research projects. Awaiting new proposals.",
                parent_id=message.id,
            )

        summary = self.quest_board.get_board_summary()
        return SessionMessage(
            type=MessageType.PROGRESS_REPORT,
            sender="dr-reed",
            content=summary,
            parent_id=message.id,
        )

    async def _handle_task_update(self, message: SessionMessage) -> SessionMessage | None:
        """Handle task status updates from other agents."""
        task_id = message.metadata.get("task_id")
        if task_id and self.quest_board:
            self.quest_board.update_task_status(task_id, TaskStatus.IN_PROGRESS)
        return None

    async def _handle_task_complete(self, message: SessionMessage) -> SessionMessage | None:
        """Handle task completion notifications."""
        task_id = message.metadata.get("task_id")
        if task_id and self.quest_board:
            self.quest_board.update_task_status(
                task_id, TaskStatus.COMPLETED,
                result=message.content,
            )
        return None

    async def _handle_task_failed(self, message: SessionMessage) -> SessionMessage | None:
        """Handle task failure notifications."""
        task_id = message.metadata.get("task_id")
        if task_id and self.quest_board:
            self.quest_board.update_task_status(
                task_id, TaskStatus.FAILED,
                error=message.content,
            )
        return None

    def generate_progress_report(self) -> str:
        """Generate a progress report for the current session."""
        if not self.quest_board:
            return "No active research projects."
        return self.quest_board.get_board_summary()
