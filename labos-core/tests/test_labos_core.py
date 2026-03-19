"""
Tests for LabOS Core
"""

import pytest
import asyncio
from labos_core.protocol.mii import MiiProtocol, SessionRoom, SessionMessage, MessageType
from labos_core.protocol.ambition import AmbitionConstraint, AGENT_PROFILES
from labos_core.protocol.quest import Quest, Task, TaskStatus, QuestBoard, Epic


class TestMiiProtocol:
    """Tests for the .mii protocol."""

    def test_create_session(self):
        protocol = MiiProtocol()
        room = protocol.create_session("test-session")
        assert room.name == "test-session"
        assert room.is_active
        assert room.session_id.startswith("session-")

    def test_list_sessions(self):
        protocol = MiiProtocol()
        protocol.create_session("s1")
        protocol.create_session("s2")
        sessions = protocol.list_sessions()
        assert len(sessions) == 2

    def test_register_agent(self):
        protocol = MiiProtocol()
        room = protocol.create_session("test")
        protocol.register_agent_global("dr-reed", {"role": "Mentor"})
        result = protocol.assign_agent_to_session(room.session_id, "dr-reed")
        assert result is True
        assert "dr-reed" in room.agents


class TestSessionRoom:
    """Tests for Session Rooms."""

    def test_register_agent_endpoint(self):
        from labos_core.protocol.mii import AgentEndpoint
        room = SessionRoom("test-1", "Test Room")
        agent = AgentEndpoint(name="zoe", role="Analyst")
        room.register_agent(agent)
        assert "zoe" in room.agents

    def test_message_history(self):
        room = SessionRoom("test-2", "Test Room")
        msg = SessionMessage(
            type=MessageType.QUERY,
            sender="user",
            content="Hello",
        )
        asyncio.run(room.publish(msg))
        history = room.get_history()
        assert len(history) == 1
        assert history[0].content == "Hello"

    def test_task_status(self):
        room = SessionRoom("test-3", "Test Room")
        msg = SessionMessage(
            type=MessageType.TASK_ASSIGN,
            sender="dr-reed",
            recipients=["alex"],
            content="Run baseline",
            metadata={"task_id": "task-001"},
        )
        asyncio.run(room.publish(msg))
        status = room.get_task_status()
        assert "task-001" in status


class TestAmbitionConstraint:
    """Tests for the Ambition & Constraint system."""

    def test_get_profile(self):
        ac = AmbitionConstraint()
        profile = ac.get_profile("dr-reed")
        assert profile is not None
        assert profile.codename == "Dr. Reed"

    def test_validate_allowed_action(self):
        ac = AmbitionConstraint()
        allowed, reason = ac.validate_action("alex", "run_code", "shell")
        assert allowed is True

    def test_validate_blocked_action(self):
        ac = AmbitionConstraint()
        allowed, reason = ac.validate_action("alex", "git_push_to_main", "shell")
        assert allowed is False
        assert "blocked" in reason.lower()

    def test_validate_unknown_agent(self):
        ac = AmbitionConstraint()
        allowed, reason = ac.validate_action("unknown", "anything", "tool")
        assert allowed is False

    def test_system_prompt_addition(self):
        ac = AmbitionConstraint()
        prompt = ac.get_system_prompt_addition("zoe")
        assert "Ambition" in prompt
        assert "Constraint" in prompt
        assert "Zoe" in prompt

    def test_list_profiles(self):
        ac = AmbitionConstraint()
        profiles = ac.list_profiles()
        assert len(profiles) == 4
        names = [p["name"] for p in profiles]
        assert "dr-reed" in names
        assert "rick" in names
        assert "zoe" in names
        assert "alex" in names


class TestQuestBoard:
    """Tests for the Quest/Task system."""

    def test_create_epic(self):
        board = QuestBoard("session-1")
        epic = board.create_epic("Test Epic", "A test research goal")
        assert epic.title == "Test Epic"
        assert epic.id in board.epics

    def test_add_quest_to_epic(self):
        epic = Epic(title="Research", description="Test")
        quest = Quest(title="Survey", description="Literature review", assigned_to="rick")
        epic.add_quest(quest)
        assert len(epic.quests) == 1

    def test_add_task_to_quest(self):
        quest = Quest(title="Survey", description="Lit review")
        task = Task(title="Find papers", assigned_to="rick")
        quest.add_task(task)
        assert len(quest.tasks) == 1

    def test_update_task_status(self):
        board = QuestBoard("session-1")
        epic = board.create_epic("Test", "Desc")
        quest = Quest(title="Q1", description="D", assigned_to="alex")
        task = Task(title="T1", assigned_to="alex")
        quest.add_task(task)
        epic.add_quest(quest)

        board.update_task_status(task.id, TaskStatus.COMPLETED, result="Done")
        assert task.status == TaskStatus.COMPLETED
        assert task.result == "Done"

    def test_progress_tracking(self):
        quest = Quest(title="Q", description="D")
        quest.add_task(Task(title="T1", status=TaskStatus.COMPLETED))
        quest.add_task(Task(title="T2", status=TaskStatus.IN_PROGRESS))
        quest.add_task(Task(title="T3", status=TaskStatus.PENDING))
        progress = quest.get_progress()
        assert progress["total"] == 3
        assert progress["completed"] == 1
        assert progress["percentage"] == pytest.approx(33.33, rel=0.1)

    def test_markdown_board(self):
        epic = Epic(title="Graph-Mamba", description="Test", conference_target="KDD")
        quest = Quest(title="Survey", description="Lit review", assigned_to="rick")
        quest.add_task(Task(title="Find papers", assigned_to="rick", status=TaskStatus.COMPLETED))
        epic.add_quest(quest)
        board = epic.to_markdown_board()
        assert "Graph-Mamba" in board
        assert "KDD" in board
        assert "@rick" in board
        assert "✅" in board


class TestDrReed:
    """Tests for Dr. Reed agent."""

    @pytest.mark.asyncio
    async def test_reject_vague_proposal(self):
        from labos_core.agents.dr_reed import DrReed
        from labos_core.protocol.mii import SessionRoom

        room = SessionRoom("test", "Test")
        reed = DrReed(session=room)

        msg = SessionMessage(
            type=MessageType.PROPOSAL,
            sender="user",
            content="帮我写篇关于 GNN 的论文",
        )
        response = await reed.handle_message(msg)
        assert response is not None
        assert response.type == MessageType.REJECTION
        assert "Anti-Mediocrity" in response.content

    @pytest.mark.asyncio
    async def test_validate_proposal_too_short(self):
        from labos_core.agents.dr_reed import DrReed, ResearchProposal

        reed = DrReed()
        proposal = ResearchProposal(outline="Short outline", research_question="Q?", conference_target="ACL")
        assert proposal.validate() is False
        assert any("short" in e.lower() for e in proposal.validation_errors)

    @pytest.mark.asyncio
    async def test_approve_valid_proposal(self):
        from labos_core.agents.dr_reed import DrReed, ResearchProposal

        reed = DrReed()
        long_outline = " ".join(["word"] * 250)
        proposal = ResearchProposal(
            title="Graph-Mamba",
            outline=long_outline,
            research_question="Can Mamba replace Transformer for graph classification?",
            conference_target="KDD",
            baseline_plan="Reproduce Graph Transformer baseline on Cora/Citeseer",
        )
        assert proposal.validate() is True


class TestAlex:
    """Tests for Alex agent."""

    def test_metric_extraction(self):
        from labos_core.agents.alex import Alex

        alex = Alex()
        output = "Epoch 100: Accuracy: 0.9532, F1 Score: 0.9341, Loss: 0.0234"
        metrics = alex._extract_metrics(output)
        assert "accuracy" in metrics
        assert metrics["accuracy"] == pytest.approx(0.9532, rel=0.01)
        assert "f1_score" in metrics

    def test_error_parsing(self):
        from labos_core.agents.alex import Alex

        alex = Alex()
        log = "RuntimeError: CUDA out of memory. Tried to allocate 2.00 GiB"
        issues = alex._parse_errors(log)
        assert any(i.type == "oom" for i in issues)

    def test_dependency_error_parsing(self):
        from labos_core.agents.alex import Alex

        alex = Alex()
        log = "ModuleNotFoundError: No module named 'transformers'"
        issues = alex._parse_errors(log)
        assert any(i.type == "import_error" for i in issues)


class TestZoe:
    """Tests for Zoe agent."""

    def test_paper_classification(self):
        from labos_core.agents.zoe import Zoe, PaperClassification

        zoe = Zoe()

        # Incremental pattern
        content = "We improve upon the existing method by slightly better accuracy + 0.5%"
        report = asyncio.run(zoe.three_layer_analysis(content))
        assert report is not None


class TestDVITracker:
    """Tests for DVI tracking."""

    def test_record_entry(self):
        from labos_core.telemetry.dvi import DVITracker, DVIEntry

        tracker = DVITracker(storage_path="./test_data/dvi")
        entry = DVIEntry(
            paper_id="arxiv:2401.00001",
            repo_url="https://github.com/test/repo",
            status="SUCCESS",
            dvi_score=0.95,
        )
        tracker.record(entry)
        stats = tracker.get_global_stats()
        assert stats["total_entries"] >= 1


class TestHumanGasTracker:
    """Tests for Human-Gas tracking."""

    def test_poc_score(self):
        from labos_core.telemetry.human_gas import HumanGasTracker

        tracker = HumanGasTracker(storage_path="./test_data/human_gas")
        tracker.record_proposal_submit("user1", "session1", 300)
        tracker.record_critique_response("user1", "session1", 1, 150)

        result = tracker.get_poc_score("user1")
        assert result["poc_score"] > 0
        assert "breakdown" in result
