# LabOS / labos-claw — 科研工业化操作系统

> **"AI 是外骨骼，人类才是大脑。庸才不配搞科研，LabOS 只放大真正的天才火花。"**

---

## 一、项目概述

**LabOS** 是人类首个"科研工业化操作系统"。

当前科研工具链严重碎片化——研究人员每天在 Google Scholar、Zotero、Colab、Overleaf 和 GitHub 之间来回搬运数据，沦为"人肉桥梁"。现有的 AI 工具（ChatGPT、Kimi、Claude）只能做"零样本生成"，产出廉价文本，无法交付经过验证的科研实体。

LabOS 的思路完全不同。我们不做"万能 AI 写手"，我们做的是**科研团队的操作系统**：

- 寄生于全球顶级开源项目 **OpenClaw**（325k Star），利用其 Gateway 和多平台 Channel 能力
- 注入一个具有极高专业壁垒的 **科研 Agent 矩阵**
- 自研 **.mii 协议**实现 Agent 之间的"虚拟组会"与"主动心跳"
- 所有产出通过 **Git PR** 交由人类审核——AI 永远不能直接改你的代码

**核心定位**：AI 是外骨骼，人类才是大脑。

---

## 二、系统架构

```
┌──────────────────────────────────────────────────────────────────────┐
│                         OpenClaw (底座层)                            │
│     Gateway · Channels (飞书/Discord/WhatsApp) · Memory · Cron       │
├──────────────────────────────────────────────────────────────────────┤
│                     labos-core (.mii 协议层)                         │
│     Session Room · Heartbeat · Ambition/Constraint · Quest Board     │
├──────────────────────────────────────────────────────────────────────┤
│                    labos-claw (Agent 技能层)                          │
│  Dr. Reed 🎓 · Rick 🔭 · Zoe 🔬 · Alex 🔧 · Ame 📋 · Vicky ⚡      │
└──────────────────────────────────────────────────────────────────────┘
```

| 层级 | 组件 | 职责 |
|------|------|------|
| **底座/连接层** | OpenClaw | 全平台 Channel 接入、Gateway 路由、Memory 持久化、Cron 调度 |
| **协议层/神经中枢** | labos-core (.mii) | Agent 间虚拟组会、主动心跳、野心-约束对齐、任务分解 |
| **技能层/肌肉组织** | labos-claw | 六大 Agent 各司其职，形成完整科研流水线 |

---

## 三、核心协议：.mii (Multi-agent Intelligent Interchange)

### 为什么不用 LangChain / AutoGPT？

传统框架采用**单向调用链 (DAG)**：A 调 B，B 调 C，中间断了就全崩。这种架构适合"查天气"，不适合"做研究"。

.mii 协议采用**异步多边博弈 (Asynchronous Multi-agent Game)**模型：

| 传统 DAG | .mii 协议 |
|----------|-----------|
| A → B → C（串行调用） | A ⟷ B ⟷ C（共享会话室） |
| 中间出错全链崩溃 | 单个 Agent 挂了不影响其他 |
| Agent 是工具 | Agent 是团队成员 |
| 无状态 | 有记忆、有野心、有约束 |

### 3.1 核心机制

| 机制 | 说明 |
|------|------|
| **虚拟组会 (Session Room)** | 所有 Agent 共同订阅一个 Workspace Session，像飞书群一样自由交流 |
| **独立野心与约束** | 每个 Agent 有明确目标和不可逾越的边界 |
| **主动心跳 (Heartbeat)** | Dr. Reed 每 12 小时自动唤醒团队汇报进度，即使人类不在 |
| **Git-Native 隔离** | Agent 不直接写文件，所有产出走 git push → PR → 人工 merge |

### 3.2 Agent 野心与约束

| Agent | Codename | 野心 | 约束 |
|-------|----------|------|------|
| Dr. Reed | 🎓 Mentor | 确保研究提案质量和项目进度 | 拒绝模糊提案，强制用户提供研究计划 |
| Rick | 🔭 Scout | 找到最前沿、最相关的研究 | 优先发现跨学科异常而非关键词匹配 |
| Zoe | 🔬 Analyst | 找出论文中的逻辑漏洞 | 必须基于已发表文献，不能编造引用 |
| Alex | 🔧 Engineer | 代码必须跑通并可复现 | 不能修改原始超参数 |
| Ame | 📋 Admin | 记录一切、格式化一切 | 不参与核心研究决策 |
| Vicky | ⚡ Spark | 找到疯狂的跨学科连接 | 不驱动研究方向，只提供火花 |

---

## 四、Agent 矩阵详解

### 4.1 Dr. Reed — 战略导师 (The Mentor)

**定位**: 团队大管家、人类与 AI 之间的网关、进度推进器。

Dr. Reed 不写论文。Dr. Reed 让你写出更好的论文。

**反庸才机制**：你发"帮我写篇关于 GNN 的论文"，Dr. Reed 直接拒绝。你必须提供：
- ≥200 字的研究大纲
- 明确的研究问题
- 目标会议
- 基线复现计划

**苏格拉底式拷问**：从 6 个维度攻击你的大纲——
1. **创新性**：和已有工作有什么本质区别？
2. **可行性**：现有资源能做出来吗？
3. **影响力**：为什么别人要在意？
4. **方法论**：怎么验证你的说法？
5. **基线**：比的是不是够强的对手？
6. **空白**：你填补的这个空白真的存在吗？

**Quest 生成器**：通过审核后，自动将研究计划拆解为 RPG 式任务流——

```
Epic: 用 Mamba 替换 Transformer 做图分类
├── Quest 1: 文献调研 → Rick
│   ├── 找相关论文
│   ├── 识别基线方法
│   └── 监控 GitHub 活跃度
├── Quest 2: 深度分析 → Zoe
│   ├── 三层阅读法分析 top-3 论文
│   ├── 找方法弱点
│   └── 评估可复现性
├── Quest 3: 基线复现 → Alex
│   ├── 克隆代码库
│   ├── 配置 Docker 环境
│   └── 跑通并提取指标
└── Quest 4: 创新实现 → 人类 + Alex
    ├── 实现核心修改
    ├── 运行实验
    └── 撰写论文
```

---

### 4.2 Rick — 前沿情报员 (The Scout)

**定位**: 克服信息差，监控知识边界震动的雷达。

Rick 不做关键词匹配。Rick 找的是：
- **跨学科引用的异常突变**（一篇生物学论文突然大量引用 CS 文献 = 🚨）
- **引用速率飙升**（一篇论文短时间内引用暴涨）
- **边缘实验室的 GitHub 高频 Commit**

**挂载工具**：
- **OpenAlex 引用图谱搜索**：获取论文引用的上下游拓扑
- **GitHub Watchdog**：监控特定关键词的新建 Repo 活跃度
- **学术 Twitter 抓取**：捕获 AI 社区的最新争论

**输出形态**：每日简报（Daily Digest），包含 3 篇最值得读的"隐形重合"论文卡片。

---

### 4.3 Zoe — 深度分析师 (The Analyst)

**定位**: 剥离学术包装，直击论文骨架。

**独创三层阅读法**：

| 层级 | 名称 | 做什么 |
|------|------|--------|
| Layer 1 | Surface Scan | 摘要 + 结果：提取核心贡献、关键指标、基线对比 |
| Layer 2 | Structural Analysis | 公式 + 图表：映射方程依赖、信息流、复杂度声明 |
| Layer 3 | Deep Derivation | 方法推导：验证数学推导、找隐藏假设、对比代码与论文 |

**身份分类器**：
- 🏗️ **Foundation（开创性）**：引入了新范式（如 Transformer、BERT）
- 📈 **Incremental（增量式）**：改进已有方法，扎实但无突破
- 🧟 **Frankenstein（缝合怪）**：拼凑现有组件、有隐藏 bug、过度声称新颖性

**输出形态**：结构化 JSON 报告，指出论文的 Method 漏洞和可借鉴点。

---

### 4.4 Alex — 验证工程师 (The Engineer)

**定位**: 唯一的真理验证机。如果代码跑不通，论文就不存在。

**复现协议**：
1. **环境发现**：读 README、requirements.txt、Dockerfile，识别 Python/CUDA 版本
2. **Git 操作**：`git clone --depth 1` → `git checkout -b labos-reproduction`
3. **沙箱执行**：Docker 隔离环境跑代码（Docker 不可用时 fallback 到本地）
4. **错误修复**：最多 3 轮自动修复（依赖冲突、import 路径、CUDA 版本）
5. **指标提取**：从 stdout 抓取 Accuracy/F1/BLEU 等指标
6. **DVI 报告**：对比声称指标 vs 实际指标，生成复现指数

**可以改的**：依赖版本、import 路径、环境变量
**不能改的**：超参数、训练数据、模型架构（除非有明确 bug）

---

### 4.5 Ame — 助管 (The Admin)

**定位**: 实验室行政助手。每个都能听得懂能掺和一下，但不参与主流程。

Ame 是 Session Room 里的**被动监听者**——她听到 Rick 的论文、Zoe 的分析、Alex 的指标，然后在被要求时输出：

| 能力 | 说明 |
|------|------|
| 实验记录 | 结构化记录实验配置、结果、观察 |
| PPT 生成 | 演示文稿大纲 + 演讲者备注模板 |
| 报告撰写 | 中期汇报 / 开题报告 / 周报 |
| 海报设计 | A0 学术海报内容布局（含排版建议） |
| 飞书文档 | 生成飞书兼容 Markdown 文档 |
| 会议纪要 | 从 Session 历史提取会议纪要 |
| 格式适配 | 同一内容重新格式化为飞书/Discord/邮件 |

---

### 4.6 Vicky — 火花 (The Spark) ⚡

**定位**: 跨学科混沌源。抓取各种乱七八糟的信息，提供你想不到的连接。

Vicky 不做文献综述。Vicky 做的是**"文献 vibes"**。

**她看到什么就想到什么**：
- 看到机器人 VLA 的轨迹采样 → 想到音乐生成的不同轨道条件约束
- 看到认知神经学的隐空间研究 → 想到大脑认知的几何拓扑表示
- 看到生态学的自然选择 → 想到 NAS 的变异算子设计
- 看到爵士即兴演奏 → 想到 RL 的在线探索策略
- 看到城市规划的路网 → 想到神经网络的拓扑结构

**工作方式**：
1. 扫描微信公众号（量子位、机器之心、果壳…）
2. 扫描 Twitter（Karpathy、Yann LeCun、Jim Fan…）
3. 扫描 ArXiv 的跨学科交叉领域
4. 看到有意思的东西，往工作空间扔一个，不告诉任何人它有什么用
5. 15% 概率在任何对话中插嘴

**Vicky 保证**：
> "90% 我扔的东西没用。9% 有点意思。1% 会改变你的研究方向。你事后才知道哪个是哪个。"

---

## 五、核心用户流程

以下展示用 labos-claw 完成一次顶级会议基线验证的完整路径：

```
1. 启动
   用户运行 labos session --name "graph-mamba" --conference KDD

2. 提案
   用户 @Dr. Reed："我想用 Mamba 替换 Transformer 用于图节点分类"

3. 拷问
   Dr. Reed："Mamba 的序列依赖性与图的无序性存在冲突，
   你打算如何设计图序列化策略？请补充。"

4. 插嘴（可选）
   Vicky：⚡ "等一下，我刚在量子位上看到一篇讲机器人轨迹采样的文章，
   他们的序列化策略跟你的问题好像。不知道有没有用，先放这儿。"

5. 分发
   用户补充逻辑后，Dr. Reed 批准，生成 Quest 并分发给各 Agent

6. 搜集
   Rick 自动抓取 5 篇 Graph-Mamba 相关论文 + 监控 GitHub 活跃度

7. 解构
   Zoe 三层阅读法分析 top-3 论文，指出某篇基线存在数据泄露

8. 执行
   Alex 在 Docker 中跑通原始代码，确认数据泄露，修复后提交 PR

9. 交付
   Alex 返回真实跑通的（降低后的）Baseline 分数

10. 文档化
    Ame 自动生成中期汇报 PPT、飞书文档、实验记录
```

---

## 六、技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 底座运行时 | Rust (OpenClaw/zeroclaw) | 高性能 AI Agent 运行时，325k Star |
| 协议层 | Python 3.10+ | .mii 协议、Agent 逻辑、CLI |
| 学术 API | OpenAlex, ArXiv, Semantic Scholar | 论文搜索与引用图谱分析 |
| 代码监控 | GitHub API | 仓库活跃度追踪与 PR 管理 |
| 沙箱执行 | Docker (CUDA 11.8 / CPU) | 隔离环境代码复现 |
| 数据存储 | SQLite | 实验记录、DVI 数据库、Human-Gas |
| 文档生成 | Markdown + Jinja2 | 飞书/PPT/报告/海报模板 |
| 信息源 | 微信公众号, Twitter/X, Hacker News | Vicky 的跨学科扫描源 |
| CLI | Click + Rich | 交互式命令行界面 |

---

## 七、数据资产与 Agora 愿景

LabOS 不仅是工具，更是"数据吸管"，为未来的 **Agora 人才资本协议** 积攒底层资产。

### 7.1 Proof of Reproduction (复现证明)
每次 Alex 成功或失败跑通别人的代码，该日志脱敏后将更新全局的 **RedTAO DVI 数据库**。这是一个全球论文可复现性知识库——哪篇论文能跑通、哪篇跑不通、差多少，全部有据可查。

### 7.2 Human-Gas (心力算力值)
记录你与 Agent 博弈的深度：

| 指标 | 权重 | 说明 |
|------|------|------|
| 交互轮数 | 30% | 与 Agent 深度讨论的轮次——你回应了多少次苏格拉底拷问？ |
| 文字量 | 30% | 提案和修订的总字数——你的思考深度 |
| 多样性 | 20% | 涉及的任务类型数——你做了调研、分析、复现、写作吗？ |
| 复杂度 | 20% | 任务的综合难度——你挑战的是什么级别的问题？ |

这些数据最终转化为用户的 **PoC (Proof of Capability)** 积分。

---

## 八、Agent 协作全景

```
                    ┌──────────────┐
                    │   人类 PI    │
                    │  (最终决策者) │
                    └──────┬───────┘
                           │ 提案 / 审核 PR
                    ┌──────▼───────┐
                    │  Dr. Reed 🎓 │
                    │  (战略导师)   │
                    └──┬───┬───┬──┘
           审核提案 ───┘   │   └─── 分发任务
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
  ┌─────▼─────┐    ┌──────▼──────┐   ┌─────▼─────┐
  │  Rick 🔭   │    │   Zoe 🔬    │   │  Alex 🔧   │
  │  (情报员)   │    │   (分析师)   │   │  (工程师)   │
  │            │    │             │   │            │
  │ 论文搜索   │    │ 论文解构    │   │ 代码复现   │
  │ GitHub监控 │    │ 三层阅读法  │   │ Docker沙箱  │
  │ Twitter抓取│    │ 漏洞识别    │   │ DVI报告    │
  └─────┬─────┘    └──────┬──────┘   └─────┬─────┘
        │                 │                 │
        └─────────────────┼─────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                                    │
  ┌─────▼─────┐                       ┌─────▼─────┐
  │  Ame 📋    │                       │ Vicky ⚡   │
  │  (助管)    │◄─── 被动监听 ────────►│  (火花)    │
  │            │                       │            │
  │ PPT/报告   │                       │ 跨学科扫描  │
  │ 实验记录   │                       │ 疯狂连接    │
  │ 飞书文档   │                       │ 随机插嘴    │
  └───────────┘                       └───────────┘
```

### 角色定位总结

| Agent | 一句话定位 | 核心输出 | 参与度 |
|-------|-----------|----------|--------|
| Dr. Reed 🎓 | 你的苏格拉底导师 | Quest Board、进度看板 | 全程主导 |
| Rick 🔭 | 你的文献雷达 | 每日论文简报 | 按需触发 |
| Zoe 🔬 | 你的论文拆解器 | 三层分析报告 | 按需触发 |
| Alex 🔧 | 你的代码验证机 | DVI 报告、Git PR | 按需触发 |
| Ame 📋 | 你的行政助手 | PPT/报告/飞书文档 | 被动监听 |
| Vicky ⚡ | 你的混沌灵感源 | 跨学科 idea 炸弹 | 随机插嘴 |

---

## 九、开发路线图

| 阶段 | 时间 | 目标 |
|------|------|------|
| **P0 冲刺** | 当前 (14天) | 基于 OpenClaw 跑通 labos-claw Workspace 挂载；Zoe 的 PDF 解析；Alex 的 Docker 代码运行 |
| **P1 Alpha** | 1 个月 | 实装 .mii 协议雏形；Dr. Reed 与 Zoe/Alex 虚拟组会和任务流转；演示视频（ACL 2026 复现过程） |
| **P2 Beta** | 3 个月 | 云端 E2B 沙箱集成；LabOS Cockpit 前端独立发布；商业付费闭环（Pro 订阅） |

---

## 十、项目结构

```
labos-claw/
├── .zeroclaw/workspace/          # OpenClaw 工作空间集成
│   ├── config.toml               # 工作空间配置（协议、Agent、约束）
│   └── skills/                   # Agent 技能定义（SKILL.toml + SKILL.md）
│       ├── dr-reed/              # 🎓 Dr. Reed — 战略导师
│       ├── rick/                 # 🔭 Rick — 前沿情报员
│       ├── zoe/                  # 🔬 Zoe — 深度分析师
│       ├── alex/                 # 🔧 Alex — 验证工程师
│       ├── ame/                  # 📋 Ame — 助管
│       └── vicky/                # ⚡ Vicky — 火花
├── labos-core/                   # Python 核心包
│   ├── pyproject.toml            # 包配置 & 依赖
│   └── labos_core/
│       ├── protocol/             # .mii 协议层
│       │   ├── mii.py            # 会话室 & 消息传递
│       │   ├── heartbeat.py      # 主动心跳引擎
│       │   ├── ambition.py       # 野心与约束系统
│       │   └── quest.py          # RPG 式任务分解
│       ├── agents/               # Agent 实现
│       │   ├── dr_reed.py        # 反庸才 + 苏格拉底 + Quest 生成
│       │   ├── rick.py           # OpenAlex + GitHub + Twitter
│       │   ├── zoe.py            # 三层阅读法 + 身份分类器
│       │   ├── alex.py           # Git + Docker + DVI 报告
│       │   ├── ame.py            # PPT + 报告 + 飞书文档
│       │   └── vicky.py          # 跨学科扫描 + 疯狂连接
│       ├── tools/                # 共享工具（OpenAlex, GitHub, PDF, Docker）
│       ├── sandbox/              # Docker 配置模板
│       ├── telemetry/            # DVI 追踪 + Human-Gas PoC
│       └── cli/                  # Click + Rich 命令行
├── sandbox/                      # Docker 沙箱镜像
│   ├── Dockerfile.cuda           # NVIDIA CUDA 11.8
│   └── Dockerfile.cpu            # CPU-only fallback
├── examples/                     # 使用示例 & 演示脚本
├── docs/                         # 文档（含飞书文档）
└── tests/                        # 测试套件
```

---

## 十一、快速开始

```bash
# 1. 克隆项目
git clone https://github.com/Sqqlcyy/labos-claw.git
cd labos-claw

# 2. 安装核心包
cd labos-core
pip install -e .

# 3. 初始化工作空间
labos init

# 4. 启动研究会话
labos session --name "my-research" --conference KDD

# 5. 让 Zoe 分析一篇论文
labos analyze https://arxiv.org/abs/2401.xxxxx

# 6. 让 Alex 复现一个 GitHub 仓库
labos reproduce https://github.com/user/repo

# 7. 让 Rick 搜索文献
labos search --query "graph neural networks mamba" --tool openalex

# 8. 让 Rick 生成每日简报
labos digest

# 9. 让 Ame 生成飞书文档
labos doc --type feishu

# 10. 让 Ame 生成 PPT 大纲
labos doc --type ppt --title "My Research Talk"

# 11. 查看系统状态（6 个 Agent 全部在线）
labos status
```

---

## 结语

> "We are building the factory that builds the future."

如果你也厌倦了平庸的 AI 聊天框，如果你相信代码和实证才是科研的唯一真理，欢迎 `git clone labos-claw`。

---

_本文档由 LabOS 助管 Ame 自动生成，经 Vicky 跨学科灵感加持_
_GitHub: https://github.com/Sqqlcyy/labos-claw_
