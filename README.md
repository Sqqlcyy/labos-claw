# LabOS / labos-claw

> **"AI 是外骨骼，人类才是大脑。"** — 人类首个科研工业化操作系统。

## 这是什么

LabOS 寄生于 OpenClaw（325k Star），注入 6 个专业化科研 Agent，用 .mii 协议让它们像真实团队一样协作——而不是像 LangChain 那样串行调用。

**核心哲学**：AI 不替你思考，AI 放大你的思考。

## 六大 Agent

| Agent | Codename | 做什么 | 不做什么 |
|-------|----------|--------|----------|
| Dr. Reed 🎓 | 战略导师 | 苏格拉底式拷问你的大纲，拆解任务 | 帮你写论文 |
| Rick 🔭 | 前沿情报员 | 跨学科引用异常检测，GitHub 监控 | 关键词匹配 |
| Zoe 🔬 | 深度分析师 | 三层阅读法拆论文，找 Frankenstein | 编造引用 |
| Alex 🔧 | 验证工程师 | Docker 沙箱跑代码，DVI 复现指数 | 改超参数 |
| Ame 📋 | 助管 | PPT/报告/飞书文档/实验记录 | 参与研究决策 |
| Vicky ⚡ | 火花 | 微信公众号+Twitter 扫描，跨学科疯狂连接 | 告诉你有什么用 |

## .mii 协议

```
传统 DAG:    A → B → C （断了就崩）
.mii 协议:   A ⟷ B ⟷ C （共享会话室，独立运作）
```

- **虚拟组会**：所有 Agent 订阅同一个 Session Room
- **野心与约束**：每个 Agent 有明确目标和不可逾越的边界
- **主动心跳**：Dr. Reed 每 12 小时唤醒团队汇报进度
- **Git-Native**：Agent 不直接写文件，所有产出走 PR

## 快速开始

```bash
git clone https://github.com/Sqqlcyy/labos-claw.git
cd labos-claw/labos-core
pip install -e .
labos init
labos session --name "my-research" --conference KDD
```

## 用户流程

```
你提交大纲 → Dr. Reed 拷问你 → 你修改 → 通过
  → Rick 找论文 → Zoe 拆论文 → Alex 跑代码
  → Ame 写报告 → Vicky 扔了个 idea 进来不知道有没有用
  → 你基于真实基线开始写自己的方法
```

## 项目结构

```
labos-claw/
├── .zeroclaw/workspace/skills/   # 6 个 Agent 的技能定义
├── labos-core/                   # Python 核心包
│   ├── protocol/                 # .mii 协议
│   ├── agents/                   # Agent 实现
│   ├── tools/                    # OpenAlex, GitHub, PDF, Docker
│   ├── telemetry/                # DVI, Human-Gas PoC
│   └── cli/                      # 命令行
├── sandbox/                      # Docker 沙箱
├── examples/                     # 演示脚本
└── docs/                         # 文档
```

## 技术栈

Rust (OpenClaw 底座) · Python 3.10+ (协议层) · Docker (沙箱) · OpenAlex/GitHub API · SQLite · Click/Rich CLI

## 数据资产

- **DVI 数据库**：全球论文可复现性追踪
- **Human-Gas PoC**：你的科研能力证明积分
- **RedTAO**：为 Agora 人才资本协议积攒底层资产

---

*"We are building the factory that builds the future."*

GitHub: https://github.com/Sqqlcyy/labos-claw
