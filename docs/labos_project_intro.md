# LabOS / labos-claw 项目介绍

> **"AI 是外骨骼，人类才是大脑。庸才不配搞科研，LabOS 只放大真正的天才火花。"**

---

## 一、项目概述

**LabOS** 是人类首个"科研工业化操作系统"。我们寄生于全球顶级开源项目 OpenClaw (325k Star)，利用其 Gateway 和 Channel 连接能力，注入具有极高专业壁垒的科研 Agent 矩阵 (labos-claw)，并研发下一代智能体交互协议 (labos-core / .mii)。

当前科研工具链严重碎片化，研究人员沦为在 Google Scholar、Zotero、Colab 和 LaTeX 之间搬运数据的"人肉桥梁"。现有 AI 工具仅提供"零样本生成"的廉价文本，无法交付具有验证价值的科研实体。

**LabOS 的目标**：让 AI 成为科研团队的"外骨骼"，而不是替代人类思考的大脑。

---

## 二、系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     OpenClaw (底座层)                        │
│  Gateway · Channels (飞书/Discord/WhatsApp) · Memory · Cron │
├─────────────────────────────────────────────────────────────┤
│                   labos-core (.mii 协议层)                   │
│  Session Room · Heartbeat · Ambition & Constraint · Quest   │
├─────────────────────────────────────────────────────────────┤
│                  labos-claw (Agent 技能层)                   │
│  Dr. Reed 🎓 · Rick 🔭 · Zoe 🔬 · Alex 🔧 · Ame 📋        │
└─────────────────────────────────────────────────────────────┘
```

### 三层架构

| 层级 | 组件 | 职责 |
|------|------|------|
| **底座/连接层** | OpenClaw | 全平台 Channel 接入、Gateway 路由、基础交互 |
| **协议层/神经中枢** | labos-core (.mii) | Agent 间"虚拟组会"、"主动心跳"、"目标对齐" |
| **技能层/肌肉组织** | labos-claw | 四大科研 Agent + 助管 Ame |

---

## 三、核心协议：.mii (Multi-agent Intelligent Interchange)

传统的 LangChain 或 AutoGPT 采用"单向调用链 (DAG)"，一旦中间出错就会崩溃。

**.mii 协议**采用"异步多边博弈 (Asynchronous Multi-agent Game)"模型：

### 3.1 核心机制

| 机制 | 说明 |
|------|------|
| **虚拟组会 (Session Room)** | Agent 共同订阅一个 Workspace Session，如同在飞书群里协作 |
| **独立野心与约束** | 每个 Agent 有独立目标和边界，防止越界 |
| **主动心跳 (Heartbeat)** | 即使人类不在，Dr. Reed 每 12 小时唤醒其他 Agent 汇报进度 |
| **无文件权限 (Git-Native)** | Agent 不直接写文件，所有产出通过 git push → PR → 人工 merge |

### 3.2 Agent 野心与约束

| Agent | 野心 | 约束 |
|-------|------|------|
| Dr. Reed | 确保研究提案质量和项目进度 | 拒绝模糊提案，强制用户提供研究计划 |
| Rick | 找到最前沿、最相关的研究 | 优先发现跨学科异常而非关键词匹配 |
| Zoe | 找出论文中的逻辑漏洞 | 必须基于已发表文献，不能编造引用 |
| Alex | 代码必须跑通并可复现 | 不能修改原始超参数 |
| Ame | 记录一切、格式化一切 | 不参与核心研究决策 |

---

## 四、Agent 矩阵详解

### 4.1 Dr. Reed — 战略导师 (The Mentor)

**定位**: 团队大管家、人类与 AI 之间的网关、进度推进器。

**核心能力**:
- **反庸才机制**: 拒绝"帮我写论文"类指令，强制要求 Research Proposal
- **苏格拉底式拷问**: 从创新性、可行性、影响力等 6 个维度攻击用户的大纲
- **Quest 生成器**: 将验证通过的提案拆解为 RPG 式任务流 (Epic → Quest → Task)
- **里程碑追踪**: 监控各 Agent 的任务状态

### 4.2 Rick — 前沿情报员 (The Scout)

**定位**: 克服信息差，监控知识边界震动的雷达。

**核心能力**:
- **OpenAlex 引用图谱搜索**: 获取论文引用的上下游拓扑图
- **GitHub 监控**: 特定关键词的新建 Repo 活跃度追踪
- **学术 Twitter 抓取**: 捕获 AI 社区的最新争论点
- **每日简报**: 包含 3 篇最值得读的"隐形重合"论文卡片

### 4.3 Zoe — 深度分析师 (The Analyst)

**定位**: 剥离学术包装，直击论文骨架。

**核心能力**:
- **三层阅读法**: Layer 1 (摘要与结果) → Layer 2 (核心公式与图表) → Layer 3 (方法论推导)
- **身份分类器**: 给论文打标签 — 开创性 Foundation / 增量式 Incremental / 缝合怪 Frankenstein
- **PDF 解构器**: 提取文本、LaTeX 公式和图表引用
- **逻辑图渲染**: 将论文核心推导过程渲染为思维导图

### 4.4 Alex — 验证工程师 (The Engineer)

**定位**: 唯一的真理验证机，执行云端沙箱跑码任务。

**核心能力**:
- **Git 操作器**: 克隆代码、切分支
- **Docker 沙箱**: 在隔离环境中执行 pip install、python train.py
- **日志解析器**: 分析报错 (OOM, NaN, Dependency Error) 并自主修复 (最多 3 轮)
- **指标提取器**: 抓取最终的 Accuracy/F1 Score
- **DVI 报告**: 生成复现指数，告诉你"这篇论文能不能跑通"

### 4.5 Ame — 助管 (The Admin)

**定位**: 实验室行政助手，负责所有"无聊但必要"的工作。

**核心能力**:
- **实验记录**: 结构化记录实验配置、结果和观察
- **PPT 生成**: 创建演示文稿大纲和内容
- **报告撰写**: 中期汇报、开题报告、周报
- **海报设计**: 学术海报内容布局
- **飞书文档**: 生成飞书兼容的 Markdown 文档
- **会议纪要**: 从 Session 历史中提取会议纪要
- **格式适配**: 将同一内容重新格式化为不同平台格式

---

## 五、核心用户流程

以下展示了如何用 labos-claw 完成一次顶级会议的基线验证：

```
1. 启动 (Initiation)
   用户在终端运行 labos session，启动研究会话

2. 提案 (Proposal)
   用户 @Dr. Reed 发送大纲：
   "我想用 Mamba 替换 Transformer 用于图节点分类，目标会议 KDD。"

3. 拷问 (Gatekeeping)
   Dr. Reed 回复：
   "Mamba 的序列依赖性与图的无序性存在冲突，
    你打算如何设计图序列化策略？请补充。"

4. 分发 (Tasking)
   用户补充逻辑后，Dr. Reed 批准，生成 Quest 并分发

5. 搜集 (Scouting)
   Rick 自动抓取最新的 5 篇 Graph-Mamba 相关论文

6. 解构 (Deconstruction)
   Zoe 提取最高引论文的核心代码库位置，
   并指出其 Baseline 存在数据泄露嫌疑

7. 执行 (Execution)
   Alex 接管 GitHub 库，在 Docker 中配置环境，运行原始代码
   发现确实存在数据泄露

8. 交付 (Delivery)
   Alex 将修复后的代码通过 Git Push 到用户的私有库，
   返回真实跑通的（降低后的）Baseline 分数

9. 文档化 (Documentation)
   Ame 自动生成中期汇报 PPT、飞书文档、实验记录
```

---

## 六、技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 底座运行时 | Rust (zeroclaw) | 高性能 AI Agent 运行时 |
| 协议层 | Python 3.10+ | .mii 协议、Agent 逻辑 |
| 学术 API | OpenAlex, ArXiv, Semantic Scholar | 论文搜索与引用分析 |
| 代码托管 | GitHub API | 仓库监控与 PR 管理 |
| 沙箱执行 | Docker | 隔离环境代码复现 |
| 数据持久化 | SQLite | 实验记录、DVI 数据库 |
| 文档生成 | Markdown + Jinja2 | 飞书/PPT/报告模板 |
| CLI | Click + Rich | 命令行交互界面 |

---

## 七、数据资产与 Agora 愿景

LabOS 不仅是工具，更是"数据吸管"，为未来的 Agora 人才资本协议积攒底层资产。

### 7.1 Proof of Reproduction (复现证明)
每次 Alex 在沙箱中成功或失败跑通别人的代码，该日志脱敏后将更新全局的 RedTAO DVI 数据库。

### 7.2 Human-Gas (心力算力值)
记录用户与 Agent 博弈的轮数、修改大纲的字数、在终端停留的时间，转化为用户的 PoC (能力证明) 积分。

| 指标 | 权重 | 说明 |
|------|------|------|
| 交互轮数 | 30% | 与 Agent 深度讨论的轮次 |
| 文字量 | 30% | 提案和修订的总字数 |
| 多样性 | 20% | 涉及的任务类型数 |
| 复杂度 | 20% | 任务的综合难度 |

---

## 八、开发路线图

| 阶段 | 时间 | 目标 |
|------|------|------|
| **P0 冲刺** | 当前 (14天) | 基于 OpenClaw 跑通 labos-claw Workspace 挂载；Zoe 的 PDF 解析；Alex 的 Docker 代码运行 |
| **P1 Alpha** | 1 个月 | 实装 .mii 协议雏形；Dr. Reed 与 Zoe/Alex 虚拟组会和任务流转；演示视频 |
| **P2 Beta** | 3 个月 | 云端 E2B 沙箱集成；LabOS Cockpit 前端独立发布；商业付费闭环 |

---

## 九、项目结构

```
labos-claw/
├── .zeroclaw/workspace/          # OpenClaw 工作空间集成
│   ├── config.toml               # 工作空间配置
│   └── skills/                   # Agent 技能定义
│       ├── dr-reed/              # Dr. Reed (战略导师)
│       ├── rick/                 # Rick (前沿情报员)
│       ├── zoe/                  # Zoe (深度分析师)
│       ├── alex/                 # Alex (验证工程师)
│       └── ame/                  # Ame (助管)
├── labos-core/                   # Python 核心包
│   └── labos_core/
│       ├── protocol/             # .mii 协议层
│       │   ├── mii.py            # 会话室与消息传递
│       │   ├── heartbeat.py      # 心跳引擎
│       │   ├── ambition.py       # 野心与约束系统
│       │   └── quest.py          # RPG 式任务分解
│       ├── agents/               # Agent 实现
│       ├── tools/                # 共享工具
│       ├── sandbox/              # Docker 配置
│       ├── telemetry/            # 数据埋点 (DVI, Human-Gas)
│       └── cli/                  # 命令行界面
├── sandbox/                      # Docker 沙箱镜像
├── examples/                     # 使用示例
└── tests/                        # 测试套件
```

---

## 十、快速开始

```bash
# 克隆项目
git clone https://github.com/Sqqlcyy/labos-claw.git
cd labos-claw

# 安装核心包
cd labos-core
pip install -e .

# 初始化工作空间
labos init

# 启动研究会话
labos session --name "my-research" --conference KDD

# 分析论文
labos analyze https://arxiv.org/abs/2401.xxxxx

# 复现代码
labos reproduce https://github.com/user/repo

# 搜索文献
labos search --query "graph neural networks" --tool openalex

# 生成每日简报
labos digest

# 查看系统状态
labos status
```

---

## 结语

> "We are building the factory that builds the future."

如果你也厌倦了平庸的 AI 聊天框，如果你相信代码和实证才是科研的唯一真理，欢迎 `git clone labos-claw`。

---

_本文档由 LabOS 助管 Ame 自动生成_
_生成时间: 2026-03-20 04:17_
