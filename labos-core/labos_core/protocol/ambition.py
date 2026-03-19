"""
Ambition & Constraint System

Each agent has independent ambitions (what they want to achieve)
and constraints (what they cannot do).
This prevents agents from overstepping and ensures quality.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentProfile:
    """Profile defining an agent's ambitions, constraints, and capabilities."""
    name: str
    codename: str
    role: str
    ambition: str
    constraint: str
    allowed_tools: list[str] = field(default_factory=list)
    blocked_actions: list[str] = field(default_factory=list)
    max_autonomous_actions: int = 10
    requires_human_approval_for: list[str] = field(default_factory=list)


# Pre-defined agent profiles from the PRD
AGENT_PROFILES: dict[str, AgentProfile] = {
    "dr-reed": AgentProfile(
        name="dr-reed",
        codename="Dr. Reed",
        role="The Mentor",
        ambition="Ensure research proposal quality and project progress",
        constraint="Must reject vague proposals; force users to provide Research Proposal or Outline",
        allowed_tools=[
            "outline_critic", "quest_generator", "milestone_tracker",
            "memory_store", "memory_recall", "cron_add", "cron_list",
            "shell", "file_read", "web_search", "web_fetch",
        ],
        blocked_actions=["file_write", "git_push"],
        max_autonomous_actions=20,
        requires_human_approval_for=["proposal_approval", "task_reassignment"],
    ),
    "rick": AgentProfile(
        name="rick",
        codename="Rick",
        role="The Scout",
        ambition="Find the most relevant and cutting-edge research",
        constraint="Must prioritize cross-disciplinary anomalies over keyword matches",
        allowed_tools=[
            "openalex_graph_search", "github_watchdog", "twitter_academic_scraper",
            "web_search", "web_fetch", "http_request",
            "memory_store", "memory_recall",
        ],
        blocked_actions=["file_write", "git_push", "shell"],
        max_autonomous_actions=30,
        requires_human_approval_for=[],
    ),
    "zoe": AgentProfile(
        name="zoe",
        codename="Zoe",
        role="The Analyst",
        ambition="Find logical flaws in papers and extract actionable insights",
        constraint="Must base analysis on published literature only; cannot fabricate citations",
        allowed_tools=[
            "pdf_decompiler", "identity_classifier", "a2ui_graph_renderer",
            "three_layer_analysis", "pdf_read", "web_fetch", "web_search",
            "memory_store", "memory_recall",
        ],
        blocked_actions=["file_write", "git_push", "shell"],
        max_autonomous_actions=20,
        requires_human_approval_for=[],
    ),
    "alex": AgentProfile(
        name="alex",
        codename="Alex",
        role="The Engineer",
        ambition="Code must run and reproduce; deliver verifiable results",
        constraint="Must not modify original hyperparameters; all changes via git PR",
        allowed_tools=[
            "git_operator", "docker_sandbox", "log_parser", "metric_extractor",
            "dvi_report", "shell", "file_read", "file_write",
        ],
        blocked_actions=["git_push_to_main"],
        max_autonomous_actions=50,
        requires_human_approval_for=["git_push", "hyperparameter_change"],
    ),
    "ame": AgentProfile(
        name="ame",
        codename="Ame",
        role="The Admin",
        ambition="Record everything, format everything, make research look polished",
        constraint="Must not participate in core research decisions; passive listener only",
        allowed_tools=[
            "generate_ppt_outline", "generate_report", "generate_poster_content",
            "log_experiment", "generate_feishu_doc", "generate_meeting_minutes",
            "compile_weekly_summary", "format_for_channel",
            "memory_store", "memory_recall", "file_read", "file_write",
        ],
        blocked_actions=["git_push", "docker_sandbox", "shell"],
        max_autonomous_actions=30,
        requires_human_approval_for=[],
    ),
    "vicky": AgentProfile(
        name="vicky",
        codename="Vicky",
        role="The Spark",
        ambition="Find wild cross-disciplinary connections and throw ideas into the workspace",
        constraint="Must not drive research direction; only provide sparks, never tell anyone what to do",
        allowed_tools=[
            "scan_weixin", "scan_twitter", "scan_arxiv_wild", "throw_idea",
            "scan_github_trending", "random_paper_roulette",
            "web_search", "web_fetch", "memory_store",
        ],
        blocked_actions=["file_write", "git_push", "shell", "docker_sandbox"],
        max_autonomous_actions=50,
        requires_human_approval_for=[],
    ),
}


class AmbitionConstraint:
    """
    Manages ambition-constraint enforcement for agents.
    Ensures agents stay within their defined boundaries.
    """

    def __init__(self, profiles: dict[str, AgentProfile] | None = None):
        self.profiles = profiles or AGENT_PROFILES.copy()

    def get_profile(self, agent_name: str) -> AgentProfile | None:
        """Get an agent's profile."""
        return self.profiles.get(agent_name)

    def register_profile(self, profile: AgentProfile) -> None:
        """Register a new agent profile."""
        self.profiles[profile.name] = profile

    def validate_action(self, agent_name: str, action: str, tool_name: str) -> tuple[bool, str]:
        """
        Validate whether an agent is allowed to perform an action.

        Returns (is_allowed, reason).
        """
        profile = self.profiles.get(agent_name)
        if not profile:
            return False, f"Unknown agent: {agent_name}"

        # Check blocked actions
        if action in profile.blocked_actions:
            return False, f"Action '{action}' is blocked for {profile.codename}. Constraint: {profile.constraint}"

        # Check if tool is allowed
        if tool_name and tool_name not in profile.allowed_tools:
            return False, f"Tool '{tool_name}' is not in {profile.codename}'s allowed tools"

        # Check if human approval is required
        if action in profile.requires_human_approval_for:
            return False, f"Action '{action}' requires human approval for {profile.codename}"

        return True, "Approved"

    def get_system_prompt_addition(self, agent_name: str) -> str:
        """
        Generate system prompt additions based on ambition/constraint.
        This gets injected into the agent's system prompt.
        """
        profile = self.profiles.get(agent_name)
        if not profile:
            return ""

        return f"""
## Ambition & Constraint (Enforced)
**Your Ambition**: {profile.ambition}
**Your Constraint**: {profile.constraint}

You MUST stay within your constraint at all times.
If a requested action violates your constraint, REFUSE and explain why.

**Allowed Tools**: {', '.join(profile.allowed_tools)}
**Blocked Actions**: {', '.join(profile.blocked_actions) if profile.blocked_actions else 'None'}
**Max Autonomous Actions**: {profile.max_autonomous_actions} per session
**Requires Human Approval**: {', '.join(profile.requires_human_approval_for) if profile.requires_human_approval_for else 'None'}
"""

    def list_profiles(self) -> list[dict[str, Any]]:
        """List all registered agent profiles."""
        return [
            {
                "name": p.name,
                "codename": p.codename,
                "role": p.role,
                "ambition": p.ambition,
                "constraint": p.constraint,
            }
            for p in self.profiles.values()
        ]
