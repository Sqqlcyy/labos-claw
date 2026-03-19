"""
Example: Ame generates the LabOS Feishu document as a practical test.
"""

import asyncio
from pathlib import Path
from labos_core.agents.ame import Ame, generate_labos_feishu_doc
from labos_core.protocol.mii import SessionMessage, MessageType


async def main():
    print("📋 Ame — Feishu Document Generation (Practical Test)")
    print("=" * 60)

    ame = Ame()

    # 1. Generate the Feishu document
    print("\n--- Generating Feishu Document ---")
    msg = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content="生成 LabOS 项目介绍飞书文档",
        metadata={"task_type": "feishu_doc"},
    )
    response = await ame.generate_feishu_doc("LabOS 项目介绍", msg)
    print(response.content[:500] + "...")

    # 2. Generate a PPT outline
    print("\n--- Generating PPT Outline ---")
    msg2 = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content="LabOS: Research Industrial Operating System",
        metadata={"task_type": "ppt"},
    )
    response2 = await ame.generate_ppt_outline(
        "LabOS: Research Industrial Operating System", msg2,
    )
    print(response2.content[:400] + "...")

    # 3. Generate a poster layout
    print("\n--- Generating Poster Content ---")
    msg3 = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content="LabOS: Multi-Agent Research Automation",
        metadata={"task_type": "poster"},
    )
    response3 = await ame.generate_poster_content(
        "LabOS: Multi-Agent Research Automation", msg3,
    )
    print(response3.content[:400] + "...")

    # 4. Log an experiment
    print("\n--- Logging Experiment ---")
    msg4 = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="alex",
        content="Graph-Mamba baseline on Cora: Accuracy=0.8732, F1=0.8541",
        metadata={
            "task_type": "experiment",
            "metrics": {"accuracy": 0.8732, "f1": 0.8541},
        },
    )
    response4 = await ame.log_experiment(msg4.content, msg4)
    print(response4.content)

    # 5. Generate weekly summary
    print("\n--- Generating Weekly Summary ---")
    msg5 = SessionMessage(
        type=MessageType.HEARTBEAT,
        sender="dr-reed",
        content="Weekly summary",
    )
    response5 = await ame.compile_weekly_summary(msg5)
    print(response5.content[:300] + "...")

    print("\n" + "=" * 60)
    print("✅ All Ame demonstrations complete!")
    print(f"Generated docs: {len(ame.generated_docs)}")
    print(f"Recorded experiments: {len(ame.experiments)}")


if __name__ == "__main__":
    asyncio.run(main())
