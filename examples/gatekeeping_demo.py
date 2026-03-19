"""
Example: Dr. Reed's Socratic gatekeeping in action.
"""

import asyncio
from labos_core.protocol.mii import SessionMessage, MessageType
from labos_core.agents.dr_reed import DrReed


async def main():
    print("🎓 Dr. Reed — Anti-Mediocrity Gate Demo")
    print("=" * 50)

    reed = DrReed()

    # Test cases: various proposals
    test_cases = [
        ("Vague Chinese", "帮我写篇关于 GNN 的论文"),
        ("Vague English", "Write me a paper about transformers"),
        ("Too Short", "I want to use Mamba for graphs. Target: KDD."),
        ("Proper", """
Title: Mamba-Graph: SSM-based Graph Learning

Research Question: Can Mamba's linear complexity SSM replace quadratic attention for graph tasks?

Conference: KDD 2026

Baseline Plan: Reproduce Graph Transformer on Cora/Citeseer/Pubmed. Compare GCN, GAT, GraphSAGE.

Methodology: Graph serialization via personalized PageRank ordering. Linear complexity O(n) vs O(n^2) attention.

Timeline: 3 months for baseline, implementation, and paper writing.

Expected contributions: (1) Novel graph-SSM architecture, (2) Linear complexity graph learning, (3) Extensive benchmarks on 5 datasets.
"""),
    ]

    for name, proposal in test_cases:
        print(f"\n--- Test: {name} ---")
        print(f"Input: {proposal[:80]}...")
        msg = SessionMessage(type=MessageType.PROPOSAL, sender="user", content=proposal)
        response = await reed.handle_message(msg)
        if response:
            print(f"Response type: {response.type.value}")
            print(f"Preview: {response.content[:150]}...")
        print()


if __name__ == "__main__":
    asyncio.run(main())
