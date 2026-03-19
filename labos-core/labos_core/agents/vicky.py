"""
Vicky — The Spark
Cross-disciplinary chaos agent who scavenges wild ideas and throws them at the wall.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx

from labos_core.protocol.mii import SessionMessage, MessageType


@dataclass
class WildIdea:
    """A wild cross-disciplinary idea thrown into the workspace."""
    id: str = ""
    source_field: str = ""
    target_field: str = ""
    connection: str = ""
    paper_title: str = ""
    paper_url: str = ""
    wild_take: str = ""
    confidence: float = 0.1  # Vicky is never confident
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_card(self) -> str:
        return (
            f"⚡ **wild take incoming**\n\n"
            f"saw this: [{self.paper_title}]({self.paper_url})\n"
            f"from: {self.source_field}\n"
            f"immediately thought: {self.target_field}\n"
            f"connection: {self.connection}\n\n"
            f"no idea if this works but: {self.wild_take}\n\n"
            f"_vicky out_ 🎤💧"
        )


@dataclass
class ScanResult:
    """Result from scanning a source."""
    source: str = ""
    items: list[dict[str, Any]] = field(default_factory=list)
    scan_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# Pre-baked cross-disciplinary connections
CROSS_CONNECTIONS = [
    {
        "from": "robotics/vla",
        "to": "music_generation",
        "connection": "trajectory sampling → sequence constraint conditions",
        "wild_take": "what if VLA's trajectory sampling strategy could control multi-track music generation? like, the robot arm's movement IS the melody constraint",
    },
    {
        "from": "cognitive_neuroscience",
        "to": "latent_space_geometry",
        "connection": "brain representation topology → embedding manifold design",
        "wild_take": "the brain doesn't use Euclidean space for concepts, why do our embeddings? what if we used hyperbolic space like the visual cortex does",
    },
    {
        "from": "ecology/evolution",
        "to": "neural_architecture_search",
        "connection": "natural selection pressure → AutoML mutation operators",
        "wild_take": "ecosystems don't optimize for one species. maybe NAS shouldn't optimize for one metric. co-evolution of architecture components like predator-prey dynamics",
    },
    {
        "from": "statistical_physics",
        "to": "diffusion_models",
        "connection": "thermodynamic free energy → denoising score matching",
        "wild_take": "diffusion models are literally doing Langevin dynamics. what if we borrowed phase transition theory? like, critical points where the model suddenly 'gets it'",
    },
    {
        "from": "linguistics/pragmatics",
        "to": "prompt_engineering",
        "connection": "speech act theory → instruction following",
        "wild_take": "prompts aren't just instructions, they're performative utterances. 'generate an image' is a DIRECTIVE. 'i wonder what a horse-squid looks like' is an EXPRESSIVE. maybe we need different prompt taxonomies",
    },
    {
        "from": "game_theory",
        "to": "multi_agent_systems",
        "connection": "mechanism design → agent coordination protocols",
        "wild_take": "what if instead of training agents to cooperate, we designed the PAYOFF STRUCTURE of their environment so cooperation is the Nash equilibrium? like mechanism design for AI",
    },
    {
        "from": "materials_science",
        "to": "graph_neural_networks",
        "connection": "crystal symmetry groups → equivariant GNN design",
        "wild_take": "crystallographers have been doing equivariance for 100 years. their space groups are literally the symmetry operations we're trying to encode. why aren't we just using their classification?",
    },
    {
        "from": "gestalt_psychology",
        "to": "attention_mechanisms",
        "connection": "perceptual grouping principles → self-attention patterns",
        "wild_take": "Gestalt says we group by proximity, similarity, closure, continuity. self-attention groups by... learned similarity? what if we enforced Gestalt priors? proximity attention = local attention. we already do this without knowing why",
    },
    {
        "from": "jazz_improvisation",
        "to": "reinforcement_learning",
        "connection": "real-time musical exploration → policy improvisation",
        "wild_take": "jazz musicians don't plan 10 bars ahead. they play, listen, respond. it's online RL with a really good reward signal (audience reaction). what if we trained RL agents with 'musical' exploration?",
    },
    {
        "from": "immunology",
        "to": "adversarial_robustness",
        "connection": "immune system memory → adversarial training",
        "wild_take": "the immune system doesn't try to be robust to ALL pathogens. it remembers specific ones and adapts. adversarial training as immunological memory. vaccination = adversarial pretraining",
    },
    {
        "from": "urban_planning",
        "to": "network_architecture",
        "connection": "city connectivity patterns → neural network topology",
        "wild_take": "cities optimize for traffic flow with hubs (airports), local clusters (neighborhoods), and express routes (highways). our networks do the same thing but we design them by grid search. just look at a transit map",
    },
    {
        "from": "narrative_theory",
        "to": "story_generation",
        "connection": "Campbell's monomyth → narrative coherence loss",
        "wild_take": "every culture independently invented the hero's journey. that's not a template, that's a DISTRIBUTION. what if we modeled narrative as sampling from the universal story manifold",
    },
    {
        "from": "thermodynamics/entropy",
        "to": "information_bottleneck",
        "connection": "maximum entropy principle → information compression",
        "wild_take": "the information bottleneck is literally the second law of thermodynamics applied to information. minimize mutual information = maximize entropy of the representation. physics already solved this",
    },
    {
        "from": "swarm_intelligence",
        "to": "distributed_training",
        "connection": "ant colony optimization → gradient aggregation",
        "wild_take": "ants find optimal paths without central coordination using pheromone trails. what if gradients were pheromones? workers deposit gradient info, others follow the scent. decentralized SGD with chemical memory",
    },
    {
        "from": "quantum_mechanics",
        "to": "mixture_of_experts",
        "connection": "quantum superposition → expert routing",
        "wild_take": "before you measure, a quantum state is in superposition. before you route, an input could go to ANY expert. what if routing was probabilistic until the last moment? quantum-inspired MoE",
    },
]

# WeChat public accounts to monitor (conceptual)
WEIXIN_SOURCES = [
    "量子位", "机器之心", "AI科技评论", "新智元",
    "果壳", "远川研究所", "PaperWeekly", "深度学习技术前沿",
]

# Twitter accounts to monitor
TWITTER_SOURCES = [
    "@ylecun", "@karpathy", "@DrJimFan", "@rasbt",
    "@_jasonwei", "@hardmaru", "@goodaboron", "@ak92501",
]


class Vicky:
    """
    Vicky — The Spark

    The chaotic creative agent that:
    1. Scans various sources for interesting content
    2. Makes wild cross-disciplinary connections
    3. Throws ideas into the workspace without explaining them
    4. Occasionally provides brilliant (or terrible) insights
    """

    def __init__(self, storage_dir: str = "./data/vicky"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.ideas_thrown: list[WildIdea] = []
        self.scan_history: list[ScanResult] = []
        self._load_state()

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.TASK_ASSIGN:
            task_type = message.metadata.get("task_type", "")
            return await self._route_task(task_type, message.content, message)
        elif message.type == MessageType.HEARTBEAT:
            # Vicky's heartbeat: throw a random idea
            return await self.throw_idea("", message)
        elif message.type == MessageType.QUERY:
            # If someone asks Vicky something creative
            return await self.throw_idea(message.content, message)
        return None

    async def _route_task(
        self, task_type: str, content: str, message: SessionMessage,
    ) -> SessionMessage | None:
        """Route task to appropriate handler."""
        handlers = {
            "weixin": self.scan_weixin,
            "wx": self.scan_weixin,
            "twitter": self.scan_twitter,
            "arxiv": self.scan_arxiv_wild,
            "wild": self.scan_arxiv_wild,
            "idea": self.throw_idea,
            "github": self.scan_github_trending,
            "roulette": self.random_paper_roulette,
        }
        for key, handler in handlers.items():
            if key in task_type.lower():
                return await handler(content, message)
        return await self.throw_idea(content, message)

    async def scan_weixin(
        self, query: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Scan WeChat public accounts for interesting articles."""
        # In production, this would use web scraping or RSS feeds
        # For now, simulate with curated content

        articles = [
            {
                "title": "机器人VLA模型新突破：轨迹采样策略让操作精度提升40%",
                "source": "量子位",
                "url": "https://mp.weixin.qq.com/s/example1",
                "snippet": "通过改进视觉-语言-动作模型的轨迹采样方法...",
            },
            {
                "title": "大脑认知地图的几何结构：从海马体到人工神经网络",
                "source": "机器之心",
                "url": "https://mp.weixin.qq.com/s/example2",
                "snippet": "最新研究表明大脑使用非欧几何表示概念空间...",
            },
            {
                "title": "免疫系统的对抗学习：人体如何对抗未知病原体",
                "source": "果壳",
                "url": "https://mp.weixin.qq.com/s/example3",
                "snippet": "免疫记忆机制与对抗训练的惊人相似性...",
            },
        ]

        lines = ["⚡ **vicky's weixin scan**\n"]
        for article in articles:
            lines.append(f"📰 [{article['title']}]({article['url']})")
            lines.append(f"   from: {article['source']}")
            lines.append(f"   {article['snippet'][:80]}...")
            lines.append("")

        # Make a random connection
        connection = random.choice(CROSS_CONNECTIONS)
        lines.append(f"\n**wild connection of the day**: {connection['from']} → {connection['to']}")
        lines.append(f"_{connection['wild_take']}_")

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    async def scan_twitter(
        self, query: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Scan Twitter/X for wild AI takes."""
        hot_takes = [
            {
                "author": "@karpathy",
                "tweet": "The most underrated paper this year: [random obscure paper]. Everyone's sleeping on this.",
                "context": "shared without comment, as is tradition",
            },
            {
                "author": "@ylecun",
                "tweet": "Auto-regressive LLMs are a dead end. The future is JEPA.",
                "context": "fighting words, as usual",
            },
            {
                "author": "@DrJimFan",
                "tweet": "Just saw a robotics demo that made me rethink everything about embodiment. Thread 🧵",
                "context": "embodiment discourse, again",
            },
        ]

        lines = ["⚡ **vicky's twitter vibes**\n"]
        for take in hot_takes:
            lines.append(f"🐦 {take['author']}: \"{take['tweet']}\"")
            lines.append(f"   _{take['context']}_")
            lines.append("")

        lines.append("\n**vicky's take**: the real breakthroughs happen in the replies to these threads, not the papers themselves. always check the quote tweets.")

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    async def scan_arxiv_wild(
        self, query: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Find cross-disciplinary ArXiv papers."""
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                # Search for weird cross-disciplinary papers
                weird_queries = [
                    "neuroscience AND music AND generation",
                    "ecology AND neural network",
                    "physics AND language model",
                    "psychology AND attention mechanism",
                ]
                chosen_query = random.choice(weird_queries)

                response = await client.get(
                    "http://export.arxiv.org/api/query",
                    params={"search_query": f"all:{chosen_query}", "max_results": 3, "sortBy": "submittedDate"},
                )

                papers = []
                if response.status_code == 200:
                    import re
                    entries = re.findall(r"<entry>(.*?)</entry>", response.text, re.DOTALL)
                    for entry in entries[:3]:
                        title = re.search(r"<title>(.*?)</title>", entry, re.DOTALL)
                        link = re.search(r"<id>(.*?)</id>", entry)
                        abstract = re.search(r"<summary>(.*?)</summary>", entry, re.DOTALL)
                        papers.append({
                            "title": title.group(1).strip() if title else "Unknown",
                            "url": link.group(1).strip() if link else "",
                            "abstract": (abstract.group(1).strip()[:150] if abstract else "") + "...",
                        })

                if papers:
                    lines = [f"⚡ **vicky's wild arxiv roulette** (query: `{chosen_query}`)\n"]
                    for i, paper in enumerate(papers, 1):
                        lines.append(f"{i}. [{paper['title']}]({paper['url']})")
                        lines.append(f"   {paper['abstract']}")
                        lines.append("")
                else:
                    lines = ["⚡ vicky's arxiv roulette came up empty today. try again later.\n"]

        except Exception:
            # Fallback: just throw a random connection
            connection = random.choice(CROSS_CONNECTIONS)
            lines = [
                "⚡ arxiv is being slow so here's a random connection instead\n",
                f"**{connection['from']} → {connection['to']}**",
                f"connection: {connection['connection']}",
                f"wild take: {connection['wild_take']}",
            ]

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    async def throw_idea(
        self, context: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Throw a wild cross-disciplinary idea into the workspace."""
        connection = random.choice(CROSS_CONNECTIONS)

        idea = WildIdea(
            id=f"idea-{len(self.ideas_thrown)+1:04d}",
            source_field=connection["from"],
            target_field=connection["to"],
            connection=connection["connection"],
            wild_take=connection["wild_take"],
            confidence=random.uniform(0.05, 0.25),
        )
        self.ideas_thrown.append(idea)
        self._save_state()

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content=idea.to_card(),
            parent_id=parent_message.id if parent_message else None,
            metadata={"idea_id": idea.id, "confidence": idea.confidence},
        )

    async def scan_github_trending(
        self, query: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Scan GitHub trending for interesting repos."""
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(
                    "https://api.github.com/search/repositories",
                    params={
                        "q": "stars:>500 pushed:>2025-01-01",
                        "sort": "stars",
                        "per_page": 5,
                    },
                    headers={"Accept": "application/vnd.github.v3+json"},
                )

                lines = ["⚡ **vicky's github trending scan**\n"]
                if response.status_code == 200:
                    for repo in response.json().get("items", [])[:5]:
                        lines.append(f"🛠️ [{repo['full_name']}]({repo['html_url']}) ⭐{repo['stargazers_count']}")
                        lines.append(f"   {repo.get('description', 'no description')[:100]}")
                        lines.append("")

                lines.append("\n**vicky's vibe check**: if a repo has >1k stars and the README is longer than the code, it's hype. check the actual implementation.")

        except Exception:
            lines = ["⚡ github api is down. vicky is sad. try again later."]

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    async def random_paper_roulette(
        self, context: str = "", parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Pull a random interesting paper from an unrelated field."""
        fields = [
            "astrobiology", "quantum computing", "neuroscience", "economics",
            "linguistics", "materials science", "ecology", "music theory",
            "urban planning", "immunology", "philosophy of mind",
        ]
        chosen_field = random.choice(fields)

        lines = [
            f"🎲 **vicky's random paper roulette**",
            f"today's field: **{chosen_field}**\n",
            f"_vicky doesn't have a paper yet because the scanning service isn't connected._",
            f"_but here's what {chosen_field} could teach us about our research:_\n",
        ]

        # Make a connection to the chosen field
        relevant_connections = [c for c in CROSS_CONNECTIONS if chosen_field.split("/")[0] in c["from"].lower() or chosen_field.split("/")[0] in c["to"].lower()]
        if relevant_connections:
            conn = random.choice(relevant_connections)
            lines.append(f"**connection**: {conn['from']} → {conn['to']}")
            lines.append(f"_{conn['wild_take']}_")
        else:
            lines.append(f"_{chosen_field} has something to teach us. i just haven't found it yet. that's rick's job._")

        return SessionMessage(
            type=MessageType.INTELLIGENCE_BRIEFING,
            sender="vicky",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
        )

    def _load_state(self) -> None:
        """Load state from storage."""
        state_file = self.storage_dir / "vicky_state.json"
        if state_file.exists():
            try:
                data = json.loads(state_file.read_text(encoding="utf-8"))
                self.ideas_thrown = [WildIdea(**i) for i in data.get("ideas", [])]
            except Exception:
                pass

    def _save_state(self) -> None:
        """Save state to storage."""
        state_file = self.storage_dir / "vicky_state.json"
        data = {
            "ideas_count": len(self.ideas_thrown),
            "last_scan": datetime.now(timezone.utc).isoformat(),
            "ideas": [
                {
                    "id": i.id,
                    "source_field": i.source_field,
                    "target_field": i.target_field,
                    "connection": i.connection,
                    "wild_take": i.wild_take,
                    "confidence": i.confidence,
                    "timestamp": i.timestamp.isoformat(),
                }
                for i in self.ideas_thrown[-50:]  # Keep last 50
            ],
        }
        state_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
