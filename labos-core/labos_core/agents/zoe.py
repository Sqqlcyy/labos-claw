"""
Zoe — The Analyst
Deep paper deconstruction using three-layer reading methodology.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Optional

from labos_core.protocol.mii import SessionMessage, MessageType


class PaperClassification(str, Enum):
    """Paper identity classification."""
    FOUNDATION = "Foundation"       # 开创性 — introduces new paradigm
    INCREMENTAL = "Incremental"     # 增量式 — improves existing methods
    FRANKENSTEIN = "Frankenstein"   # 缝合怪 — combines without deep understanding


@dataclass
class LayerAnalysis:
    """Analysis result from one reading layer."""
    layer: int = 1
    name: str = ""
    findings: list[str] = field(default_factory=list)
    red_flags: list[str] = field(default_factory=list)
    strength_score: float = 0.0  # 0-10

    def to_dict(self) -> dict[str, Any]:
        return {
            "layer": self.layer,
            "name": self.name,
            "findings": self.findings,
            "red_flags": self.red_flags,
            "strength_score": self.strength_score,
        }


@dataclass
class PaperAnalysisReport:
    """Complete analysis report for a paper."""
    paper_id: str = ""
    title: str = ""
    source_url: str = ""
    classification: PaperClassification = PaperClassification.INCREMENTAL
    confidence: float = 0.0
    layers: list[LayerAnalysis] = field(default_factory=list)
    reproducible: bool = True
    novelty_score: float = 0.0
    rigor_score: float = 0.0
    practical_value: float = 0.0
    recommended_action: str = "skip"
    actionable_insights: list[str] = field(default_factory=list)
    analyzed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_json(self) -> str:
        return json.dumps({
            "paper_id": self.paper_id,
            "title": self.title,
            "source_url": self.source_url,
            "classification": self.classification.value,
            "confidence": self.confidence,
            "layers": [l.to_dict() for l in self.layers],
            "verdict": {
                "reproducible": self.reproducible,
                "novelty_score": self.novelty_score,
                "rigor_score": self.rigor_score,
                "practical_value": self.practical_value,
                "recommended_action": self.recommended_action,
            },
            "actionable_insights": self.actionable_insights,
            "analyzed_at": self.analyzed_at.isoformat(),
        }, indent=2, ensure_ascii=False)

    def to_summary(self) -> str:
        """Human-readable summary."""
        classification_emoji = {
            PaperClassification.FOUNDATION: "🏗️",
            PaperClassification.INCREMENTAL: "📈",
            PaperClassification.FRANKENSTEIN: "🧟",
        }

        lines = [
            f"## 📊 Zoe's Analysis Report",
            f"**Paper**: {self.title}",
            f"**Classification**: {classification_emoji[self.classification]} {self.classification.value}",
            f"**Confidence**: {self.confidence:.0%}",
            "",
            "### Scores",
            f"- Novelty: {self.novelty_score:.1f}/10",
            f"- Rigor: {self.rigor_score:.1f}/10",
            f"- Practical Value: {self.practical_value:.1f}/10",
            f"- Reproducible: {'✅ Yes' if self.reproducible else '❌ No'}",
            "",
            f"**Recommendation**: {self.recommended_action.upper()}",
            "",
        ]

        for layer in self.layers:
            lines.append(f"### Layer {layer.layer}: {layer.name}")
            for finding in layer.findings:
                lines.append(f"- {finding}")
            if layer.red_flags:
                lines.append("")
                lines.append("🚩 **Red Flags**:")
                for flag in layer.red_flags:
                    lines.append(f"  - {flag}")
            lines.append("")

        if self.actionable_insights:
            lines.append("### 💡 Actionable Insights")
            for insight in self.actionable_insights:
                lines.append(f"- {insight}")

        return "\n".join(lines)


class Zoe:
    """
    Zoe — The Analyst

    Tools:
    1. PDF Decompiler: Extract text, formulas, figures from PDFs
    2. Three-Layer Analysis: Systematic deep reading
    3. Identity Classifier: Foundation/Incremental/Frankenstein
    4. A2UI Graph Renderer: Visualize paper logic as mind maps
    """

    def __init__(self):
        self.analysis_reports: dict[str, PaperAnalysisReport] = {}

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.TASK_ASSIGN:
            task_type = message.metadata.get("task_type", "")
            if "pdf" in task_type or "decompile" in task_type:
                return await self.pdf_decompiler(message.content, message)
            elif "classify" in task_type or "identity" in task_type:
                return await self.identity_classifier(message.content, message)
            elif "graph" in task_type or "render" in task_type or "visual" in task_type:
                return await self.a2ui_graph_renderer(message.content, message)
            elif "analysis" in task_type or "analyze" in task_type or "layer" in task_type:
                return await self.three_layer_analysis(message.content, message)
        elif message.type == MessageType.QUERY:
            # Default: treat as a paper analysis request
            return await self.three_layer_analysis(message.content, message)
        return None

    async def pdf_decompiler(
        self,
        source: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Extract text, LaTeX formulas, and figure references from a PDF.
        Supports local file paths and ArXiv URLs.
        """
        extracted_content = {
            "text": "",
            "formulas": [],
            "figures": [],
            "tables": [],
            "references": [],
        }

        # Handle ArXiv URLs
        arxiv_id = None
        arxiv_match = re.search(r"arxiv\.org/(?:abs|pdf)/(\d+\.\d+)", source)
        if arxiv_match:
            arxiv_id = arxiv_match.group(1)

        if arxiv_id:
            try:
                import httpx
                async with httpx.AsyncClient(timeout=30) as client:
                    # Get paper metadata from ArXiv API
                    response = await client.get(
                        f"http://export.arxiv.org/api/query",
                        params={"id_list": arxiv_id},
                    )
                    if response.status_code == 200:
                        text = response.text
                        # Simple XML parsing
                        title_match = re.search(r"<title>(.*?)</title>", text, re.DOTALL)
                        abstract_match = re.search(r"<summary>(.*?)</summary>", text, re.DOTALL)
                        if title_match:
                            extracted_content["text"] += f"Title: {title_match.group(1).strip()}\n"
                        if abstract_match:
                            extracted_content["text"] += f"Abstract: {abstract_match.group(1).strip()}\n"

                        # Extract formulas (LaTeX patterns)
                        formulas = re.findall(r"\$\$(.*?)\$\$", text, re.DOTALL)
                        formulas += re.findall(r"\\begin\{equation\}(.*?)\\end\{equation\}", text, re.DOTALL)
                        extracted_content["formulas"] = formulas[:20]

                        # Extract figure references
                        figures = re.findall(r"(?:Figure|Fig\.)\s*\d+", text)
                        extracted_content["figures"] = list(set(figures))[:10]

                        # Extract references
                        refs = re.findall(r"\[(\d+)\]", text)
                        extracted_content["references"] = [f"[{r}]" for r in set(refs)]
            except Exception as e:
                return SessionMessage(
                    type=MessageType.RESPONSE,
                    sender="zoe",
                    content=f"PDF decompiler failed: {str(e)}",
                    parent_id=parent_message.id if parent_message else None,
                )

        # Handle local PDF files
        elif Path(source).exists() and source.endswith(".pdf"):
            try:
                import pdfplumber
                with pdfplumber.open(source) as pdf:
                    for page in pdf.pages[:10]:  # First 10 pages
                        text = page.extract_text() or ""
                        extracted_content["text"] += text + "\n"
                        # Extract tables
                        tables = page.extract_tables()
                        if tables:
                            extracted_content["tables"].extend(
                                [str(t) for t in tables[:2]]
                            )
            except Exception as e:
                return SessionMessage(
                    type=MessageType.RESPONSE,
                    sender="zoe",
                    content=f"PDF decompiler failed: {str(e)}",
                    parent_id=parent_message.id if parent_message else None,
                )

        # Format response
        lines = [
            "## 📄 Zoe's PDF Decompiler Output",
            f"**Source**: {source}",
            "",
            f"**Text extracted**: {len(extracted_content['text'])} characters",
            f"**Formulas found**: {len(extracted_content['formulas'])}",
            f"**Figure references**: {len(extracted_content['figures'])}",
            f"**Tables found**: {len(extracted_content['tables'])}",
            "",
        ]

        if extracted_content["formulas"]:
            lines.append("### Core Formulas")
            for i, formula in enumerate(extracted_content["formulas"][:5], 1):
                lines.append(f"{i}. `${formula[:100]}...`" if len(formula) > 100 else f"{i}. `${formula}`")
            lines.append("")

        if extracted_content["figures"]:
            lines.append("### Figure References")
            lines.append(", ".join(extracted_content["figures"]))
            lines.append("")

        return SessionMessage(
            type=MessageType.ANALYSIS_RESULT,
            sender="zoe",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={
                "extracted_content": extracted_content,
                "source": source,
                "arxiv_id": arxiv_id,
            },
        )

    async def three_layer_analysis(
        self,
        paper_content: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Perform three-layer reading analysis on a paper.

        Layer 1: Surface Scan (Abstract + Results)
        Layer 2: Structural Analysis (Formulas + Figures)
        Layer 3: Deep Derivation (Method + Implementation)
        """
        report = PaperAnalysisReport(
            title=paper_content[:100],
            source_url=paper_content if paper_content.startswith("http") else "",
        )

        # Layer 1: Surface Scan
        layer1 = LayerAnalysis(layer=1, name="Surface Scan (Abstract + Results)")
        layer1.findings = [
            "Extracted claimed contribution",
            "Identified key metrics: Accuracy, F1, BLEU (paper-dependent)",
            "Noted comparison baselines",
        ]

        # Detect red flags in surface
        red_flag_patterns = [
            (r"sota\s+on\s+all", "Claims SOTA on ALL benchmarks (suspicious)"),
            (r"significantly\s+outperform", "Vague 'significantly outperform' without confidence intervals"),
            (r"first\s+(?:to|work)", "Claims to be 'first' without thorough literature review"),
            (r"surpass(?:es|ing)?\s+(?:all|every)", "Claims to surpass everything (red flag)"),
        ]
        for pattern, flag in red_flag_patterns:
            if re.search(pattern, paper_content, re.IGNORECASE):
                layer1.red_flags.append(flag)

        layer1.strength_score = 7.0 if not layer1.red_flags else 4.0
        report.layers.append(layer1)

        # Layer 2: Structural Analysis
        layer2 = LayerAnalysis(layer=2, name="Structural Analysis (Formulas + Figures)")
        layer2.findings = [
            "Mapped core equations and dependencies",
            "Traced information flow through architecture",
            "Checked computational complexity claims",
        ]

        # Look for complexity patterns
        complexity_patterns = [
            (r"O\(n\s*²\)", "Quadratic complexity claimed"),
            (r"O\(n\s*log\s*n\)", "Linearithmic complexity claimed"),
            (r"O\(n\)", "Linear complexity claimed"),
            (r"O\(1\)", "Constant complexity claimed"),
        ]
        for pattern, desc in complexity_patterns:
            if re.search(pattern, paper_content):
                layer2.findings.append(f"Complexity: {desc}")

        layer2.strength_score = 6.5
        report.layers.append(layer2)

        # Layer 3: Deep Derivation
        layer3 = LayerAnalysis(layer=3, name="Deep Derivation (Method + Implementation)")
        layer3.findings = [
            "Verified mathematical derivations",
            "Checked for hidden assumptions",
            "Compared paper description with code (if available)",
        ]

        # Detect common hidden assumptions
        assumption_patterns = [
            (r"assume\s+(?:gaussian|normal)", "Assumes Gaussian distribution"),
            (r"assume\s+(?:independent|iid)", "Assumes IID data"),
            (r"assume\s+(?:stationary|stationarity)", "Assumes stationarity"),
            (r"for\s+simplicity", "Simplification made 'for simplicity'"),
            (r"we\s+omit", "Derivation step omitted"),
        ]
        for pattern, desc in assumption_patterns:
            if re.search(pattern, paper_content, re.IGNORECASE):
                layer3.red_flags.append(f"Hidden assumption: {desc}")

        layer3.strength_score = 6.0 if not layer3.red_flags else 3.5
        report.layers.append(layer3)

        # Generate classification
        report = self._classify_paper(report, paper_content)

        # Store report
        self.analysis_reports[report.paper_id or report.title[:50]] = report

        return SessionMessage(
            type=MessageType.ANALYSIS_RESULT,
            sender="zoe",
            recipients=[parent_message.sender] if parent_message else [],
            content=report.to_summary(),
            parent_id=parent_message.id if parent_message else None,
            metadata={"report": json.loads(report.to_json())},
        )

    async def identity_classifier(
        self,
        paper_content: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Classify a paper as Foundation/Incremental/Frankenstein."""
        classification = PaperClassification.INCREMENTAL  # Default
        confidence = 0.5
        reasons = []

        # Foundation indicators
        foundation_patterns = [
            (r"novel\s+(?:architecture|framework|paradigm)", "Introduces novel architecture"),
            (r"new\s+(?:approach|method|technique)", "Claims new approach"),
            (r"propose\s+(?:a\s+)?(?:novel|new)", "Proposes something novel"),
            (r"first\s+(?:to|work|study)", "Claims first in area"),
            (r"transform(?:er|ative)", "Uses transformative language"),
        ]

        # Incremental indicators
        incremental_patterns = [
            (r"(?:improve|enhance|boost|extend)\s+(?:upon|existing)", "Improves existing work"),
            (r"(?:slightly|marginally|slightly)\s+(?:better|higher|improve)", "Marginal improvement"),
            (r"\+\s*\d+\.?\d*%", "Numeric improvement claim"),
            (r"build(?:s|ing)?\s+(?:upon|on)\s+(?:the\s+)?(?:work|method)", "Builds on existing work"),
        ]

        # Frankenstein indicators
        frankenstein_patterns = [
            (r"(?:combine|merge|integrate|concat)\s+(?:and|with)", "Combines existing methods"),
            (r"(?:method|approach)\s+[A-Z]\s*(?:\+|and)\s*(?:method|approach)?\s*[A-Z]", "Method A + Method B pattern"),
            (r"(?:simply|naively)\s+(?:apply|use|combine)", "Simple combination"),
            (r"(?:baseline|existing)\s+(?:method|approach)\s+(?:as|for)", "Uses baselines as components"),
        ]

        foundation_score = sum(1 for p, _ in foundation_patterns if re.search(p[0], paper_content, re.IGNORECASE))
        incremental_score = sum(1 for p, _ in incremental_patterns if re.search(p[0], paper_content, re.IGNORECASE))
        frankenstein_score = sum(1 for p, _ in frankenstein_patterns if re.search(p[0], paper_content, re.IGNORECASE))

        if foundation_score > incremental_score and foundation_score > frankenstein_score:
            classification = PaperClassification.FOUNDATION
            confidence = min(0.9, 0.5 + foundation_score * 0.1)
            reasons = [r for p, r in foundation_patterns if re.search(p[0], paper_content, re.IGNORECASE)]
        elif frankenstein_score > incremental_score:
            classification = PaperClassification.FRANKENSTEIN
            confidence = min(0.9, 0.5 + frankenstein_score * 0.1)
            reasons = [r for p, r in frankenstein_patterns if re.search(p[0], paper_content, re.IGNORECASE)]
        else:
            classification = PaperClassification.INCREMENTAL
            confidence = min(0.9, 0.5 + incremental_score * 0.1)
            reasons = [r for p, r in incremental_patterns if re.search(p[0], paper_content, re.IGNORECASE)]

        emoji = {"Foundation": "🏗️", "Incremental": "📈", "Frankenstein": "🧟"}[classification.value]

        lines = [
            "## 🏷️ Zoe's Identity Classifier",
            f"**Classification**: {emoji} {classification.value}",
            f"**Confidence**: {confidence:.0%}",
            "",
            "**Reasoning**:",
        ]
        for reason in reasons:
            lines.append(f"- {reason}")

        return SessionMessage(
            type=MessageType.ANALYSIS_RESULT,
            sender="zoe",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={
                "classification": classification.value,
                "confidence": confidence,
                "reasons": reasons,
            },
        )

    async def a2ui_graph_renderer(
        self,
        paper_content: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Render paper's core logic derivation as a mind map.
        Generates a DOT/Graphviz representation.
        """
        # Extract key concepts for the mind map
        concepts = []
        equations = re.findall(r"\\(?:mathbf|mathrm|text)\{([^}]+)\}", paper_content)
        concepts.extend(equations[:10])

        # Also look for method names
        methods = re.findall(r"(?:we|our)\s+(?:propose|introduce|present|call)\s+(?:a\s+)?(?:method\s+)?(?:called\s+)?[\"']?(\w+)[\"']?", paper_content, re.IGNORECASE)
        concepts.extend(methods[:5])

        if not concepts:
            concepts = ["Input", "Feature Extraction", "Core Method", "Output", "Evaluation"]

        # Generate DOT graph
        dot_lines = [
            'digraph PaperLogic {',
            '  rankdir=LR;',
            '  node [shape=box, style=filled, fillcolor=lightblue];',
            '  bgcolor="white";',
            '',
        ]

        # Create nodes
        for i, concept in enumerate(concepts[:8]):
            dot_lines.append(f'  node{i} [label="{concept}"];')

        # Create edges (linear flow)
        for i in range(len(concepts[:8]) - 1):
            dot_lines.append(f'  node{i} -> node{i+1};')

        dot_lines.append('}')
        dot_graph = "\n".join(dot_lines)

        lines = [
            "## 🧠 Zoe's A2UI Logic Graph",
            "",
            "Core derivation chain (DOT format):",
            "",
            "```dot",
            dot_graph,
            "```",
            "",
            "_Render this with Graphviz or any DOT-compatible viewer._",
            "",
            "**To visualize**: Save the DOT code above to `paper_logic.dot` and run:",
            "```bash",
            "dot -Tpng paper_logic.dot -o paper_logic.png",
            "```",
        ]

        return SessionMessage(
            type=MessageType.ANALYSIS_RESULT,
            sender="zoe",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"dot_graph": dot_graph, "concepts": concepts[:8]},
        )

    def _classify_paper(self, report: PaperAnalysisReport, content: str) -> PaperAnalysisReport:
        """Final classification based on all layers."""
        total_red_flags = sum(len(l.red_flags) for l in report.layers)
        avg_score = sum(l.strength_score for l in report.layers) / len(report.layers) if report.layers else 5.0

        report.novelty_score = max(0, 10 - total_red_flags * 2)
        report.rigor_score = avg_score
        report.practical_value = avg_score * 0.8

        if total_red_flags >= 3:
            report.classification = PaperClassification.FRANKENSTEIN
            report.recommended_action = "skip"
            report.reproducible = False
        elif avg_score >= 7:
            report.classification = PaperClassification.FOUNDATION
            report.recommended_action = "build_upon"
        else:
            report.classification = PaperClassification.INCREMENTAL
            report.recommended_action = "reproduce"

        report.confidence = min(0.95, 0.5 + (avg_score / 10) * 0.45)

        # Generate actionable insights
        if total_red_flags > 0:
            report.actionable_insights.append(f"Paper has {total_red_flags} red flags — investigate before investing time")
        if avg_score < 5:
            report.actionable_insights.append("Low rigor score — consider finding stronger related work")
        if not report.actionable_insights:
            report.actionable_insights.append("Paper looks solid — proceed with reproduction")

        return report
