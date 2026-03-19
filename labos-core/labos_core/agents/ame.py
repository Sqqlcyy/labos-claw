"""
Ame — The Admin (助管)
Lab manager handling experiment records, reports, PPT, and all administrative tasks.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from labos_core.protocol.mii import SessionMessage, MessageType


@dataclass
class ExperimentRecord:
    """A structured experiment record."""
    experiment_id: str = ""
    title: str = ""
    date: str = ""
    hypothesis: str = ""
    configuration: dict[str, Any] = field(default_factory=dict)
    results: dict[str, Any] = field(default_factory=dict)
    observations: str = ""
    conclusion: str = ""
    next_steps: str = ""
    conducted_by: str = ""
    artifacts: list[str] = field(default_factory=list)


@dataclass
class DocumentRequest:
    """A request for document generation."""
    doc_type: str = ""  # ppt, report, poster, feishu, minutes, experiment_log
    title: str = ""
    language: str = "zh"  # zh, en, bilingual
    format: str = "markdown"
    data: dict[str, Any] = field(default_factory=dict)


class Ame:
    """
    Ame — The Admin (助管)

    Responsibilities:
    1. Experiment Logger: Record and organize experiment data
    2. PPT Generator: Create presentation outlines and content
    3. Report Writer: Mid-term, opening, weekly reports
    4. Poster Designer: Conference poster content layout
    5. Document Formatter: Feishu documents, meeting minutes
    6. Channel Adapter: Reformat for different platforms
    """

    def __init__(self, storage_dir: str = "./data/ame"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.experiments: list[ExperimentRecord] = []
        self.generated_docs: list[dict[str, Any]] = []
        self._load_experiments()

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.TASK_ASSIGN:
            task_type = message.metadata.get("task_type", "")
            return await self._route_task(task_type, message.content, message)
        elif message.type == MessageType.HEARTBEAT:
            return await self.compile_weekly_summary(message)
        elif message.type == MessageType.TASK_COMPLETE:
            # Auto-log experiment results from Alex
            if message.sender == "alex":
                return await self._auto_log_from_alex(message)
        return None

    async def _route_task(
        self, task_type: str, content: str, message: SessionMessage,
    ) -> SessionMessage | None:
        """Route task to appropriate handler."""
        handlers = {
            "ppt": self.generate_ppt_outline,
            "slide": self.generate_ppt_outline,
            "presentation": self.generate_ppt_outline,
            "report": self.generate_report,
            "mid_term": self.generate_report,
            "opening": self.generate_report,
            "poster": self.generate_poster_content,
            "experiment": self.log_experiment,
            "log": self.log_experiment,
            "feishu": self.generate_feishu_doc,
            "doc": self.generate_feishu_doc,
            "document": self.generate_feishu_doc,
            "minutes": self.generate_meeting_minutes,
            "summary": self.compile_weekly_summary,
            "weekly": self.compile_weekly_summary,
            "format": self.format_for_channel,
        }
        for key, handler in handlers.items():
            if key in task_type.lower():
                return await handler(content, message)
        # Default: generate a general document
        return await self.generate_feishu_doc(content, message)

    async def generate_ppt_outline(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate a PPT slide outline."""
        # Parse content for key information
        title = content.split("\n")[0][:100] if content else "Research Presentation"

        slides = [
            {"slide": 1, "title": title, "content": "Subtitle, Authors, Affiliation, Date"},
            {"slide": 2, "title": "研究动机 / Motivation", "content": "Problem statement, why this matters"},
            {"slide": 3, "title": "相关工作 / Related Work", "content": "Key prior art, gap identification"},
            {"slide": 4, "title": "方法概述 / Method Overview", "content": "High-level architecture diagram"},
            {"slide": 5, "title": "核心技术 / Key Technical Details", "content": "Core equations, algorithm pseudocode"},
            {"slide": 6, "title": "实验设置 / Experiment Setup", "content": "Datasets, baselines, metrics, environment"},
            {"slide": 7, "title": "实验结果 / Results", "content": "Main results table, comparison charts"},
            {"slide": 8, "title": "消融实验 / Ablation Study", "content": "Component analysis, sensitivity analysis"},
            {"slide": 9, "title": "结论与展望 / Conclusion", "content": "Key contributions, future directions"},
            {"slide": 10, "title": "谢谢 / Thank You", "content": "Q&A, Contact info, QR code"},
        ]

        lines = [
            f"## 📊 PPT Outline: {title}",
            f"**Slides**: {len(slides)}",
            f"**Generated**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            "",
        ]
        for s in slides:
            lines.append(f"### Slide {s['slide']}: {s['title']}")
            lines.append(f"_{s['content']}_")
            lines.append("")

        lines.extend([
            "---",
            "### Speaker Notes Template",
            "- 开场 (30s): 自我介绍，一句话概括工作",
            "- 动机 (1min): 为什么要做这个？现有方法有什么问题？",
            "- 方法 (3min): 我们怎么做？核心创新点是什么？",
            "- 实验 (2min): 结果如何？比别人好在哪？",
            "- 结论 (30s): 贡献总结，未来方向",
        ])

        doc = {
            "type": "ppt_outline",
            "title": title,
            "slides": slides,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.generated_docs.append(doc)

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata=doc,
        )

    async def generate_report(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate a formatted report (mid-term, opening, weekly)."""
        # Determine report type from content
        report_type = "中期汇报"
        if "开题" in content or "opening" in content.lower():
            report_type = "开题报告"
        elif "weekly" in content.lower() or "周" in content:
            report_type = "周报"

        if report_type == "开题报告":
            template = self._opening_report_template(content)
        elif report_type == "周报":
            template = self._weekly_report_template(content)
        else:
            template = self._mid_term_report_template(content)

        doc = {
            "type": "report",
            "report_type": report_type,
            "title": content.split("\n")[0][:100],
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.generated_docs.append(doc)

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=template,
            parent_id=parent_message.id if parent_message else None,
            metadata=doc,
        )

    async def generate_poster_content(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate conference poster content layout."""
        title = content.split("\n")[0][:100] if content else "Research Poster"

        poster = f"""# 🖼️ Conference Poster Layout: {title}

## Recommended Size: A0 (841mm × 1189mm) or Custom

```
┌──────────────────────────────────────────────────────────────────┐
│                        {title[:50]}                        │
│                   Author1, Author2, Affiliation                  │
├────────────────────────┬────────────────────────┬────────────────┤
│                        │                        │                │
│    🔥 Motivation       │   🧠 Method            │  📈 Results    │
│                        │                        │                │
│ • Problem statement    │ • Architecture diagram │ • Main table   │
│ • Why it matters       │ • Key equations        │ • Comparison   │
│ • Gap in literature    │ • Algorithm steps      │ • Charts       │
│                        │                        │                │
├────────────────────────┴────────────────────────┴────────────────┤
│                                                                  │
│  📐 Technical Details          🔬 Ablation & Analysis            │
│                                                                  │
│ • Core mechanism               • Component contribution          │
│ • Complexity analysis          • Hyperparameter sensitivity      │
│ • Training details             • Error analysis                  │
│                                                                  │
├──────────────────────────────────────────────────────────────────┤
│  💡 Conclusion    │  📚 References    │  📱 QR Code & Contact   │
│  • Key findings   │  [1] ... [2] ...  │  GitHub: user/repo      │
│  • Contributions  │  [3] ... [4] ...  │  Email: name@uni.edu    │
└──────────────────────────────────────────────────────────────────┘
```

## Content Sections to Fill:

### 1. Motivation (200 words max)
- What problem are you solving?
- Why existing solutions fail?
- Your key insight

### 2. Method (300 words max)
- Architecture overview (include diagram)
- Core innovation (1-2 equations)
- Training/inference pipeline

### 3. Results (3 tables/charts max)
- Main comparison table
- Ablation results
- Efficiency analysis (FLOPs, memory, speed)

### 4. Visual Design Tips
- Use 3-4 colors max
- Font size: Title 72pt, Headers 36pt, Body 24pt
- Include QR code linking to paper/code
- Leave 30% whitespace
"""

        doc = {
            "type": "poster",
            "title": title,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.generated_docs.append(doc)

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=poster,
            parent_id=parent_message.id if parent_message else None,
            metadata=doc,
        )

    async def log_experiment(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Record an experiment."""
        exp_id = f"EXP-{datetime.now().strftime('%Y-%m-%d')}-{len(self.experiments)+1:03d}"

        record = ExperimentRecord(
            experiment_id=exp_id,
            title=content.split("\n")[0][:100] if content else "Untitled Experiment",
            date=datetime.now().strftime("%Y-%m-%d %H:%M"),
            observations=content,
            conducted_by=parent_message.sender if parent_message else "unknown",
        )

        # Try to extract metrics from Alex's output
        if parent_message and parent_message.metadata:
            if "metrics" in parent_message.metadata:
                record.results["metrics"] = parent_message.metadata["metrics"]
            if "environment" in parent_message.metadata:
                record.configuration = parent_message.metadata["environment"]

        self.experiments.append(record)
        self._save_experiments()

        lines = [
            f"## 📋 Experiment Logged: {exp_id}",
            f"**Title**: {record.title}",
            f"**Date**: {record.date}",
            f"**Conducted by**: {record.conducted_by}",
            "",
        ]
        if record.results.get("metrics"):
            lines.append("### Metrics")
            for k, v in record.results["metrics"].items():
                lines.append(f"- {k}: {v}")

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"experiment_id": exp_id, "record": json.dumps(record.__dict__, default=str)},
        )

    async def generate_feishu_doc(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate a Feishu-compatible Markdown document."""
        doc = self._build_feishu_document(content)

        # Save to file
        output_path = self.storage_dir / "feishu_docs"
        output_path.mkdir(parents=True, exist_ok=True)
        filename = f"labos_project_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = output_path / filename
        filepath.write_text(doc, encoding="utf-8")

        result_doc = {
            "type": "feishu_doc",
            "filepath": str(filepath),
            "filename": filename,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.generated_docs.append(result_doc)

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=(
                f"## 📄 Feishu Document Generated\n\n"
                f"**File**: `{filepath}`\n"
                f"**Size**: {len(doc)} characters\n\n"
                f"---\n\n{doc}"
            ),
            parent_id=parent_message.id if parent_message else None,
            metadata=result_doc,
        )

    async def generate_meeting_minutes(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate meeting minutes from session history."""
        minutes = f"""# 📝 会议纪要

**日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**主题**: {content[:100] if content else 'LabOS Team Meeting'}

## 参会成员
- Dr. Reed (战略导师)
- Rick (前沿情报员)
- Zoe (深度分析师)
- Alex (验证工程师)
- Ame (助管)

## 议题
1. {content[:80] if content else '项目进展汇报'}

## 讨论要点
_从 Session Room 消息历史中提取_

## 决议事项
- [ ] 待补充

## 下次会议
- 时间: TBD
- 议题: TBD
"""
        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=minutes,
            parent_id=parent_message.id if parent_message else None,
        )

    async def compile_weekly_summary(
        self, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Compile weekly summary from all agent outputs."""
        summary = f"""# 📊 LabOS 周报

**周期**: {datetime.now().strftime('%Y年第%W周')}
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## 本周进展

### 🔬 研究进展 (Dr. Reed)
_从 Quest Board 提取任务完成情况_

### 📚 文献调研 (Rick)
_本周发现的相关论文_

### 📊 论文分析 (Zoe)
_本周分析的论文及发现_

### 💻 代码复现 (Alex)
_本周执行的实验及结果_

## 关键数据
- 实验总数: {len(self.experiments)}
- 生成文档数: {len(self.generated_docs)}

## 问题与风险
_从各 Agent 报告中提取的 blocker_

## 下周计划
_从 Dr. Reed 的 Quest Board 提取 pending tasks_
"""
        return SessionMessage(
            type=MessageType.PROGRESS_REPORT,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=summary,
            parent_id=parent_message.id if parent_message else None,
        )

    async def format_for_channel(
        self, content: str, parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Reformat content for specific channels."""
        channel = parent_message.metadata.get("channel", "feishu") if parent_message else "feishu"

        if channel == "feishu":
            formatted = f"📌 {content}\n\n_来自 LabOS 助管 Ame_"
        elif channel == "discord":
            formatted = f"```\n{content}\n```\n*— Ame*"
        elif channel == "email":
            formatted = f"Subject: LabOS Update\n\n{content}\n\nBest regards,\nAme (Lab Manager)"
        else:
            formatted = content

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="ame",
            recipients=[parent_message.sender] if parent_message else [],
            content=formatted,
            parent_id=parent_message.id if parent_message else None,
        )

    async def _auto_log_from_alex(self, message: SessionMessage) -> SessionMessage | None:
        """Auto-log experiment when Alex completes a task."""
        if message.metadata.get("metrics"):
            return await self.log_experiment(
                f"Auto-logged from Alex: {message.content[:100]}",
                message,
            )
        return None

    def _build_feishu_document(self, context: str = "") -> str:
        """Build a complete Feishu document introducing the LabOS project."""
        return generate_labos_feishu_doc()

    def _mid_term_report_template(self, content: str) -> str:
        return f"""# 项目中期报告

## 1. 项目基本信息
- **项目名称**: {content.split(chr(10))[0][:80] if content else 'LabOS Research'}
- **负责人**: [待填写]
- **目标会议**: [待填写]
- **起止时间**: {datetime.now().strftime('%Y-%m')} ~ TBD

## 2. 研究背景与动机
[由 Rick 提供文献调研结果]

## 3. 研究目标与方法
[由 Dr. Reed 审核的研究提案]

## 4. 已完成工作
| 任务 | 负责人 | 状态 | 完成时间 |
|------|--------|------|----------|
| 文献调研 | Rick | ✅ | - |
| 论文分析 | Zoe | 🔄 | - |
| 基线复现 | Alex | ⏳ | - |

## 5. 实验结果
[由 Alex 的 DVI 报告和指标提取提供]

## 6. 问题与挑战
[由 Zoe 的分析红旗和 Alex 发现的问题提供]

## 7. 下一步计划
[由 Dr. Reed 的待处理 Quest 提供]

## 8. 参考文献
[由 Rick 的论文收集提供]
"""

    def _opening_report_template(self, content: str) -> str:
        return f"""# 开题报告

## 一、选题背景与研究意义
_为什么选这个题目？解决了什么问题？_

## 二、国内外研究现状
_当前领域有哪些代表性工作？有什么不足？_

## 三、研究目标与内容
_要做什么？达到什么目标？_

## 四、研究方案与技术路线
_怎么做？用什么方法？_

## 五、创新点
_和别人有什么不同？_

## 六、预期成果
_预计产出什么？论文？系统？_

## 七、研究计划与时间安排
| 阶段 | 时间 | 任务 |
|------|------|------|
| 调研 | 第1-2月 | 文献阅读、基线复现 |
| 实现 | 第3-4月 | 方法设计、代码实现 |
| 实验 | 第5-6月 | 实验验证、论文撰写 |

## 八、参考文献
[由 Rick 提供]
"""

    def _weekly_report_template(self, content: str) -> str:
        return f"""# LabOS 周报 — {datetime.now().strftime('%Y年第%W周')}

## 本周完成
- [ ] 任务1
- [ ] 任务2

## 实验记录
| 实验ID | 日期 | 结果 | 备注 |
|--------|------|------|------|
| - | - | - | - |

## 遇到的问题
1. 

## 下周计划
1. 

---
_Generated by Ame (助管)_
"""

    def _load_experiments(self) -> None:
        """Load experiments from storage."""
        db_file = self.storage_dir / "experiments.json"
        if db_file.exists():
            try:
                data = json.loads(db_file.read_text(encoding="utf-8"))
                for item in data:
                    self.experiments.append(ExperimentRecord(**item))
            except Exception:
                pass

    def _save_experiments(self) -> None:
        """Save experiments to storage."""
        db_file = self.storage_dir / "experiments.json"
        data = [
            {
                "experiment_id": e.experiment_id,
                "title": e.title,
                "date": e.date,
                "hypothesis": e.hypothesis,
                "configuration": e.configuration,
                "results": e.results,
                "observations": e.observations,
                "conclusion": e.conclusion,
                "next_steps": e.next_steps,
                "conducted_by": e.conducted_by,
                "artifacts": e.artifacts,
            }
            for e in self.experiments
        ]
        db_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def generate_labos_feishu_doc() -> str:
    """
    Generate a complete Feishu document introducing the entire LabOS project.
    This is the practical test for Ame.
    """
    return r"""# LabOS / labos-claw 项目介绍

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
_生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M") + r"""_
"""
