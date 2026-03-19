"""
Example: Complete LabOS research session
Demonstrates the full happy path from proposal to reproduction.
"""

import asyncio
from labos_core.protocol.mii import MiiProtocol, SessionMessage, MessageType
from labos_core.protocol.ambition import AmbitionConstraint
from labos_core.agents.dr_reed import DrReed
from labos_core.agents.rick import Rick
from labos_core.agents.zoe import Zoe
from labos_core.agents.alex import Alex


async def main():
    print("=" * 60)
    print("🔬 LabOS — Complete Research Session Demo")
    print("=" * 60)

    # 1. Initialize protocol and create session
    protocol = MiiProtocol()
    room = protocol.create_session("graph-mamba-kdd")
    print(f"\n✅ Session created: {room.session_id}")

    # 2. Initialize agents
    dr_reed = DrReed(session=room)
    rick = Rick()
    zoe = Zoe()
    alex = Alex()

    # Register agents
    for name, role in [("dr-reed", "Mentor"), ("rick", "Scout"), ("zoe", "Analyst"), ("alex", "Engineer")]:
        protocol.register_agent_global(name, {"role": role})
        protocol.assign_agent_to_session(room.session_id, name)
    print("✅ All agents registered")

    # 3. Show agent profiles (Ambition & Constraint)
    ac = AmbitionConstraint()
    print("\n📋 Agent Profiles:")
    for profile in ac.list_profiles():
        print(f"  {profile['codename']} ({profile['role']})")
        print(f"    Ambition: {profile['ambition'][:60]}...")
        print(f"    Constraint: {profile['constraint'][:60]}...")

    # 4. User submits a vague proposal (should be rejected)
    print("\n--- Step 1: Vague Proposal (should be rejected) ---")
    vague_msg = SessionMessage(
        type=MessageType.PROPOSAL,
        sender="user",
        content="帮我写篇关于 GNN 的论文",
    )
    response = await dr_reed.handle_message(vague_msg)
    if response:
        print(f"Dr. Reed: {response.content[:200]}...")

    # 5. User submits a proper proposal
    print("\n--- Step 2: Proper Proposal ---")
    proper_proposal = """
    Title: Mamba-Graph: Replacing Transformer with State Space Models for Graph Node Classification

    Research Question: Can Mamba's selective state space model effectively handle the unordered
    nature of graph data while maintaining linear complexity, compared to quadratic attention?

    Conference Target: KDD 2026

    Baseline Plan: Reproduce Graph Transformer on Cora, Citeseer, Pubmed datasets.
    Compare with GCN, GAT, GraphSAGE baselines.

    Methodology: We propose a graph serialization strategy that converts adjacency matrices
    into sequences that Mamba can process. We use a learnable node ordering based on
    personalized PageRank to handle the permutation invariance problem.

    Timeline: 3 months — Month 1: baseline reproduction, Month 2: method implementation,
    Month 3: experiments and paper writing.
    """
    proper_msg = SessionMessage(
        type=MessageType.PROPOSAL,
        sender="user",
        content=proper_proposal,
    )
    response = await dr_reed.handle_message(proper_msg)
    if response:
        print(f"Dr. Reed: {response.content[:300]}...")

    # 6. Approve proposal (simulating user addressing Socratic questions)
    print("\n--- Step 3: Approve Proposal ---")
    if proper_msg.id in dr_reed.proposals:
        approval = await dr_reed.approve_proposal(proper_msg.id, approved_by="user")
        print(f"Dr. Reed:\n{approval.content[:500]}...")

    # 7. Rick searches for related papers
    print("\n--- Step 4: Rick's Intelligence Gathering ---")
    rick_msg = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="dr-reed",
        recipients=["rick"],
        content="graph neural networks mamba state space models",
        metadata={"task_type": "literature_survey"},
    )
    response = await rick.openalex_graph_search("graph neural networks mamba", rick_msg)
    if response:
        print(f"Rick: {response.content[:300]}...")

    # 8. Zoe analyzes a paper
    print("\n--- Step 5: Zoe's Paper Analysis ---")
    zoe_msg = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="dr-reed",
        recipients=["zoe"],
        content="We propose a novel method combining Mamba with graph neural networks. We improve upon existing transformer-based approaches with slightly better accuracy + 0.5%. We assume Gaussian distribution of node features.",
        metadata={"task_type": "three_layer_analysis"},
    )
    response = await zoe.three_layer_analysis(zoe_msg.content, zoe_msg)
    if response:
        print(f"Zoe:\n{response.content[:400]}...")

    # 9. Alex's DVI report
    print("\n--- Step 6: Alex's Reproduction Status ---")
    print("Alex: Ready to clone and reproduce code.")
    print("  - Git Operator: Available")
    print("  - Docker Sandbox: Available (Docker detected)" if alex._check_docker() else "  - Docker Sandbox: Local fallback mode")
    print("  - Log Parser: Available")
    print("  - Metric Extractor: Available")

    # 10. Show quest board
    print("\n--- Step 7: Quest Board ---")
    if dr_reed.quest_board:
        print(dr_reed.quest_board.get_board_summary())

    print("\n" + "=" * 60)
    print("✅ LabOS Demo Complete")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
