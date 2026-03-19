"""
Example: Zoe's three-layer paper analysis.
"""

import asyncio
from labos_core.protocol.mii import SessionMessage, MessageType
from labos_core.agents.zoe import Zoe


async def main():
    print("🔬 Zoe — Three-Layer Analysis Demo")
    print("=" * 50)

    zoe = Zoe()

    # Simulated paper content
    paper_content = """
    Title: GraphMamba: Efficient Graph Learning with State Space Models

    Abstract: We propose GraphMamba, a novel architecture that replaces the quadratic
    self-attention mechanism in Graph Transformers with linear-complexity State Space Models.
    Our approach achieves SOTA on all benchmarks while reducing computational cost by 10x.

    Method: We introduce a learnable graph serialization strategy based on personalized
    PageRank. The serialized node sequence is processed by the Mamba selective SSM block.
    We assume Gaussian distribution of node features for the initial projection.

    Results: On Cora dataset, we achieve 95.3% accuracy (+2.1% over Graph Transformer),
    on Citeseer 87.2% (+1.8%), and on Pubmed 89.1% (+0.7%). We slightly improve upon
    existing methods by combining Mamba with graph attention.

    Limitations: For simplicity, we omit the analysis of computational complexity on
    large-scale graphs. We assume stationarity of the graph structure during training.
    """

    # Run three-layer analysis
    msg = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content=paper_content,
        metadata={"task_type": "three_layer_analysis"},
    )
    response = await zoe.three_layer_analysis(paper_content, msg)
    print(response.content)

    print("\n" + "=" * 50)

    # Run identity classifier
    print("\n--- Identity Classification ---")
    msg2 = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content=paper_content,
        metadata={"task_type": "identity_classifier"},
    )
    response2 = await zoe.identity_classifier(paper_content, msg2)
    print(response2.content)

    print("\n" + "=" * 50)

    # Run A2UI graph renderer
    print("\n--- Logic Graph ---")
    msg3 = SessionMessage(
        type=MessageType.TASK_ASSIGN,
        sender="user",
        content=paper_content,
        metadata={"task_type": "a2ui_graph_renderer"},
    )
    response3 = await zoe.a2ui_graph_renderer(paper_content, msg3)
    print(response3.content)


if __name__ == "__main__":
    asyncio.run(main())
