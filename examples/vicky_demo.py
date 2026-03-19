"""
Example: Vicky throws cross-disciplinary grenades into the workspace.
"""

import asyncio
from labos_core.agents.vicky import Vicky, CROSS_CONNECTIONS
from labos_core.protocol.mii import SessionMessage, MessageType


async def main():
    print("⚡ Vicky — The Spark Demo")
    print("=" * 50)

    vicky = Vicky()

    # 1. Throw a random idea
    print("\n--- Vicky throws an idea ---")
    msg = SessionMessage(type=MessageType.QUERY, sender="user", content="anything interesting?")
    response = await vicky.throw_idea("", msg)
    print(response.content)

    # 2. Scan ArXiv for wild papers
    print("\n--- Vicky's ArXiv roulette ---")
    msg2 = SessionMessage(type=MessageType.TASK_ASSIGN, sender="user", content="find weird papers", metadata={"task_type": "arxiv_wild"})
    response2 = await vicky.scan_arxiv_wild("", msg2)
    print(response2.content[:500])

    # 3. Show all cross-disciplinary connections
    print("\n--- All of Vicky's connections ---")
    for conn in CROSS_CONNECTIONS:
        print(f"  {conn['from']} → {conn['to']}")
        print(f"    {conn['connection']}")
        print(f"    {conn['wild_take'][:80]}...")
        print()

    print(f"\n⚡ Vicky has {len(CROSS_CONNECTIONS)} cross-disciplinary connections ready to throw")


if __name__ == "__main__":
    asyncio.run(main())
