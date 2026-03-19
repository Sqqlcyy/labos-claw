# LabOS / labos-claw v1.0

> "AI is exoskeleton, humans are the brain. Mediocrity doesn't deserve research. LabOS only amplifies true genius."

**LabOS** is the world's first "Research Industrial Operating System" — a multi-agent platform that parasitizes the OpenClaw (zeroclaw) runtime to deliver a complete research automation pipeline.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      OpenClaw (zeroclaw)                        │
│  Gateway · Channels · Memory · Cron · Tools · Security         │
├─────────────────────────────────────────────────────────────────┤
│                      labos-core (.mii Protocol)                 │
│  Session Room · Heartbeat · Ambition/Constraint · Quest Board  │
├─────────────────────────────────────────────────────────────────┤
│                      labos-claw (Agent Matrix)                  │
│  Dr. Reed 🎓 · Rick 🔭 · Zoe 🔬 · Alex 🔧                     │
└─────────────────────────────────────────────────────────────────┘
```

## Agents

| Agent | Codename | Role | Ambition | Constraint |
|-------|----------|------|----------|------------|
| Dr. Reed | The Mentor | Gatekeeper & Orchestrator | Ensure research quality | Reject vague proposals |
| Rick | The Scout | Frontier Intelligence | Find cutting-edge research | Prioritize anomalies over keywords |
| Zoe | The Analyst | Paper Deconstruction | Find logical flaws | Base on published literature only |
| Alex | The Engineer | Code Reproduction | Code must run | Never modify original hyperparameters |

## Quick Start

### Prerequisites
- Python 3.10+
- Docker (optional, for sandbox execution)
- OpenClaw/zeroclaw runtime

### Installation

```bash
# Clone the repository
git clone https://github.com/Sqqlcyy/labos-claw.git
cd labos-claw

# Install labos-core
cd labos-core
pip install -e .

# Initialize workspace
labos init
```

### Usage

```bash
# Start a research session
labos session --name "graph-mamba" --conference KDD

# Analyze a paper
labos analyze https://arxiv.org/abs/2401.xxxxx

# Reproduce a paper's code
labos reproduce https://github.com/user/repo

# Search for papers
labos search --query "graph neural networks mamba" --tool openalex

# Generate daily digest
labos digest

# Check system status
labos status

# View DVI scores
labos dvi

# Check your PoC score
labos poc
```

## .mii Protocol

The **Multi-agent Intelligent Interchange** protocol replaces traditional DAG-based agent chains with an "Asynchronous Multi-agent Game" model:

- **Session Room**: Agents share a virtual meeting room (like a Feishu group)
- **Independent Ambition & Constraint**: Each agent has goals and boundaries
- **Heartbeat**: Periodic progress monitoring even when humans are away
- **Git-Native**: All outputs go through git push → PR → human merge

## User Flow (Happy Path)

1. **Initiation**: User starts a LabOS session
2. **Proposal**: User submits research outline to Dr. Reed
3. **Gatekeeping**: Dr. Reed uses Socratic questioning to attack weak points
4. **Tasking**: Approved proposal → RPG-style task flow (Epic → Quest → Task)
5. **Scouting**: Rick finds related papers via OpenAlex + GitHub
6. **Deconstruction**: Zoe performs three-layer paper analysis
7. **Execution**: Alex reproduces code in Docker sandbox
8. **Delivery**: Real metrics + DVI report delivered to user

## Project Structure

```
labos-claw/
├── .zeroclaw/workspace/          # OpenClaw workspace integration
│   ├── config.toml               # Workspace configuration
│   └── skills/                   # Agent skill definitions
│       ├── dr-reed/              # Dr. Reed (The Mentor)
│       ├── rick/                 # Rick (The Scout)
│       ├── zoe/                  # Zoe (The Analyst)
│       └── alex/                 # Alex (The Engineer)
├── labos-core/                   # Python package
│   ├── pyproject.toml
│   └── labos_core/
│       ├── protocol/             # .mii protocol layer
│       │   ├── mii.py            # Session rooms & message passing
│       │   ├── heartbeat.py      # Progress monitoring engine
│       │   ├── ambition.py       # Agent ambition/constraint system
│       │   └── quest.py          # RPG-style task decomposition
│       ├── agents/               # Agent implementations
│       │   ├── dr_reed.py        # The Mentor
│       │   ├── rick.py           # The Scout
│       │   ├── zoe.py            # The Analyst
│       │   └── alex.py           # The Engineer
│       ├── tools/                # Shared tools
│       │   ├── openalex.py       # Academic paper search
│       │   ├── github.py         # GitHub repo monitoring
│       │   ├── pdf_analyzer.py   # PDF content extraction
│       │   └── docker_runner.py  # Docker sandbox execution
│       ├── sandbox/              # Docker configurations
│       ├── telemetry/            # Data collection
│       │   ├── dvi.py            # Document Verification Index
│       │   └── human_gas.py      # Human-Gas PoC scoring
│       └── cli/                  # Command-line interface
├── sandbox/                      # Docker sandbox images
│   ├── Dockerfile.cuda           # CUDA-enabled sandbox
│   └── Dockerfile.cpu            # CPU-only sandbox
├── tests/                        # Test suite
└── examples/                     # Usage examples
```

## Telemetry & Agora Vision

- **DVI (Document Verification Index)**: Tracks paper reproduction success globally
- **Human-Gas (PoC)**: Measures researcher capability through interaction patterns
- **RedTAO Database**: Global paper reproducibility knowledge base (future)

## Development Roadmap

- **P0 (Current)**: Core agent implementations, .mii protocol, workspace integration
- **P1 (Alpha)**: Virtual group meetings, task routing, Feishu/Discord integration
- **P2 (Beta)**: E2B cloud sandbox, Cockpit frontend, Pro subscription

## License

MIT

---

*"We are building the factory that builds the future."*
