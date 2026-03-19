"""
Alex — The Engineer
Code reproduction and validation in isolated Docker sandbox.
"""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from labos_core.protocol.mii import SessionMessage, MessageType


@dataclass
class Environment:
    """Represents a code execution environment."""
    python_version: str = "3.10"
    cuda_version: str = "11.8"
    key_dependencies: list[str] = field(default_factory=list)
    docker_image: str = "labos-sandbox:latest"
    gpu_required: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "python_version": self.python_version,
            "cuda_version": self.cuda_version,
            "key_dependencies": self.key_dependencies,
            "docker_image": self.docker_image,
            "gpu_required": self.gpu_required,
        }


@dataclass
class MetricResult:
    """Metrics extracted from code execution."""
    name: str = ""
    claimed_value: float = 0.0
    actual_value: float = 0.0
    deviation: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "claimed": self.claimed_value,
            "actual": self.actual_value,
            "deviation": self.deviation,
        }


@dataclass
class FixAttempt:
    """Record of an auto-repair attempt."""
    round: int = 0
    action: str = ""
    result: str = ""  # success, partial, failed
    details: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "round": self.round,
            "action": self.action,
            "result": self.result,
            "details": self.details,
        }


@dataclass
class Issue:
    """An issue found during reproduction."""
    type: str = ""  # data_leakage, dependency_error, oom, nan, etc.
    description: str = ""
    severity: str = "warning"  # critical, warning, info
    fix_applied: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "description": self.description,
            "severity": self.severity,
            "fix_applied": self.fix_applied,
        }


@dataclass
class DVIReport:
    """Document Verification Index report."""
    paper_id: str = ""
    repo_url: str = ""
    status: str = "PENDING"  # SUCCESS, PARTIAL, FAILED, PENDING
    dvi_score: float = 0.0  # 0.0 - 1.0
    environment: Environment = field(default_factory=Environment)
    metrics_claimed: dict[str, float] = field(default_factory=dict)
    metrics_actual: dict[str, float] = field(default_factory=dict)
    metrics_deviation: dict[str, float] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)
    fix_attempts: list[FixAttempt] = field(default_factory=list)
    reproduction_time_minutes: float = 0.0
    recommendation: str = ""
    executed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_json(self) -> str:
        return json.dumps({
            "paper_id": self.paper_id,
            "repo_url": self.repo_url,
            "status": self.status,
            "dvi_score": self.dvi_score,
            "environment": self.environment.to_dict(),
            "metrics": {
                "claimed": self.metrics_claimed,
                "actual": self.metrics_actual,
                "deviation": self.metrics_deviation,
            },
            "issues": [i.to_dict() for i in self.issues],
            "fix_attempts": [f.to_dict() for f in self.fix_attempts],
            "reproduction_time_minutes": self.reproduction_time_minutes,
            "recommendation": self.recommendation,
            "executed_at": self.executed_at.isoformat(),
        }, indent=2, ensure_ascii=False)

    def to_summary(self) -> str:
        """Human-readable summary."""
        status_emoji = {
            "SUCCESS": "✅", "PARTIAL": "⚠️", "FAILED": "❌", "PENDING": "⏳"
        }

        lines = [
            f"## 📋 Alex's DVI Report",
            f"**Repo**: {self.repo_url}",
            f"**Status**: {status_emoji.get(self.status, '❓')} {self.status}",
            f"**DVI Score**: {self.dvi_score:.2f}/1.00",
            "",
            "### Environment",
            f"- Python: {self.environment.python_version}",
            f"- CUDA: {self.environment.cuda_version}",
            f"- GPU Required: {'Yes' if self.environment.gpu_required else 'No'}",
            "",
        ]

        if self.metrics_claimed or self.metrics_actual:
            lines.append("### Metrics Comparison")
            lines.append("| Metric | Claimed | Actual | Deviation |")
            lines.append("|--------|---------|--------|-----------|")
            all_metrics = set(list(self.metrics_claimed.keys()) + list(self.metrics_actual.keys()))
            for metric in sorted(all_metrics):
                claimed = self.metrics_claimed.get(metric, "N/A")
                actual = self.metrics_actual.get(metric, "N/A")
                dev = self.metrics_deviation.get(metric, "N/A")
                if isinstance(claimed, float):
                    claimed = f"{claimed:.4f}"
                if isinstance(actual, float):
                    actual = f"{actual:.4f}"
                if isinstance(dev, float):
                    dev = f"{dev:+.4f}"
                lines.append(f"| {metric} | {claimed} | {actual} | {dev} |")
            lines.append("")

        if self.issues:
            lines.append("### Issues Found")
            for issue in self.issues:
                severity_icon = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(issue.severity, "⚪")
                lines.append(f"- {severity_icon} **{issue.type}**: {issue.description}")
            lines.append("")

        if self.fix_attempts:
            lines.append("### Fix Attempts")
            for fix in self.fix_attempts:
                result_icon = {"success": "✅", "partial": "⚠️", "failed": "❌"}.get(fix.result, "❓")
                lines.append(f"- Round {fix.round}: {result_icon} {fix.action}")
            lines.append("")

        if self.recommendation:
            lines.append(f"### 💡 Recommendation")
            lines.append(self.recommendation)

        return "\n".join(lines)


class Alex:
    """
    Alex — The Engineer

    Tools:
    1. Git Operator: Clone repos, create branches
    2. Docker Sandbox: Execute code in isolated containers
    3. Log Parser: Analyze errors and attempt auto-repair
    4. Metric Extractor: Pull metrics from execution output
    5. DVI Report: Generate reproducibility assessment
    """

    def __init__(self, sandbox_dir: str = "./sandbox"):
        self.sandbox_dir = Path(sandbox_dir)
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)
        self.reports: dict[str, DVIReport] = {}
        self.max_fix_rounds = 3

    async def handle_message(self, message: SessionMessage) -> SessionMessage | None:
        """Handle an incoming message."""
        if message.type == MessageType.TASK_ASSIGN:
            task_type = message.metadata.get("task_type", "")
            if "git" in task_type or "clone" in task_type:
                return await self.git_operator(message.content, message)
            elif "docker" in task_type or "sandbox" in task_type or "execute" in task_type or "run" in task_type:
                return await self.docker_sandbox(message.content, message)
            elif "log" in task_type or "error" in task_type or "parse" in task_type:
                return await self.log_parser(message.content, message)
            elif "metric" in task_type or "extract" in task_type:
                return await self.metric_extractor(message.content, message)
            elif "dvi" in task_type or "report" in task_type:
                return await self.dvi_report(message.content, message)
        return None

    async def git_operator(
        self,
        repo_url: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Clone a repository and set up a working branch.
        Git-native: all work happens in branches, not direct writes.
        """
        # Extract repo name
        repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
        repo_dir = self.sandbox_dir / repo_name

        commands = []
        if repo_dir.exists():
            commands.append(f"cd {repo_dir} && git pull")
        else:
            commands.append(f"git clone --depth 1 {repo_url} {repo_dir}")
        commands.append(f"cd {repo_dir} && git checkout -b labos-reproduction 2>/dev/null || git checkout labos-reproduction")

        results = []
        for cmd in commands:
            try:
                result = subprocess.run(
                    cmd, shell=True, capture_output=True, text=True, timeout=120,
                    cwd=str(self.sandbox_dir),
                )
                if result.returncode == 0:
                    results.append(f"✅ `{cmd}` — Success")
                else:
                    results.append(f"❌ `{cmd}` — Failed: {result.stderr[:200]}")
            except subprocess.TimeoutExpired:
                results.append(f"⏰ `{cmd}` — Timeout")
            except Exception as e:
                results.append(f"❌ `{cmd}` — Error: {str(e)}")

        # Discover environment
        env_info = self._discover_environment(repo_dir)

        lines = [
            "## 🔧 Alex's Git Operator",
            f"**Repo**: {repo_url}",
            f"**Local Path**: {repo_dir}",
            "",
            "### Execution Results",
        ]
        lines.extend(results)
        lines.extend(["", "### Environment Discovery"])
        lines.extend(env_info)

        return SessionMessage(
            type=MessageType.TASK_COMPLETE,
            sender="alex",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"repo_dir": str(repo_dir), "repo_url": repo_url},
        )

    async def docker_sandbox(
        self,
        command: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """
        Execute code in an isolated Docker sandbox.
        Falls back to local execution if Docker is unavailable.
        """
        repo_dir = parent_message.metadata.get("repo_dir", "") if parent_message else ""
        if not repo_dir:
            # Try to find the repo
            repos = list(self.sandbox_dir.iterdir())
            repo_dir = str(repos[0]) if repos else str(self.sandbox_dir)

        start_time = datetime.now(timezone.utc)

        # Try Docker first, fall back to local
        docker_available = self._check_docker()

        if docker_available:
            docker_cmd = (
                f"docker run --rm "
                f"-v {repo_dir}:/workspace "
                f"-w /workspace "
                f"python:3.10-slim "
                f"bash -c \"{command}\""
            )
        else:
            docker_cmd = f"cd {repo_dir} && {command}"

        try:
            result = subprocess.run(
                docker_cmd, shell=True, capture_output=True, text=True,
                timeout=600,  # 10 minute timeout
            )
            stdout = result.stdout
            stderr = result.stderr
            returncode = result.returncode
        except subprocess.TimeoutExpired:
            stdout = ""
            stderr = "Execution timed out after 600 seconds"
            returncode = -1
        except Exception as e:
            stdout = ""
            stderr = str(e)
            returncode = -1

        elapsed = (datetime.now(timezone.utc) - start_time).total_seconds() / 60

        # Parse logs for issues
        issues = self._parse_errors(stderr + stdout)

        # Extract metrics
        metrics = self._extract_metrics(stdout)

        lines = [
            "## 🐳 Alex's Docker Sandbox",
            f"**Mode**: {'Docker' if docker_available else 'Local (Docker unavailable)'}",
            f"**Command**: `{command[:100]}...`" if len(command) > 100 else f"**Command**: `{command}`",
            f"**Return Code**: {returncode}",
            f"**Elapsed**: {elapsed:.1f} minutes",
            "",
        ]

        if returncode == 0:
            lines.append("### ✅ Execution Successful")
        else:
            lines.append("### ❌ Execution Failed")

        if stdout:
            lines.extend(["", "### stdout (last 20 lines)", "```", "\n".join(stdout.split("\n")[-20:]), "```"])
        if stderr:
            lines.extend(["", "### stderr (last 20 lines)", "```", "\n".join(stderr.split("\n")[-20:]), "```"])

        if issues:
            lines.extend(["", "### Issues Detected"])
            for issue in issues:
                lines.append(f"- **{issue.type}**: {issue.description}")

        if metrics:
            lines.extend(["", "### Metrics Extracted"])
            for name, value in metrics.items():
                lines.append(f"- {name}: {value}")

        return SessionMessage(
            type=MessageType.TASK_COMPLETE if returncode == 0 else MessageType.TASK_FAILED,
            sender="alex",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={
                "returncode": returncode,
                "stdout": stdout[-2000:],  # Last 2000 chars
                "stderr": stderr[-2000:],
                "issues": [i.to_dict() for i in issues],
                "metrics": metrics,
                "elapsed_minutes": elapsed,
            },
        )

    async def log_parser(
        self,
        log_content: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Parse execution logs and identify error patterns."""
        issues = self._parse_errors(log_content)

        lines = ["## 🔍 Alex's Log Parser", ""]
        if issues:
            for issue in issues:
                severity_icon = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(issue.severity, "⚪")
                lines.append(f"{severity_icon} **{issue.type}**: {issue.description}")
            lines.append("")
            lines.append("### Auto-Repair Suggestions")
            for issue in issues:
                if issue.type == "dependency_error":
                    lines.append("- Try pinning dependency versions in requirements.txt")
                elif issue.type == "oom":
                    lines.append("- Reduce batch size or use gradient accumulation")
                elif issue.type == "nan":
                    lines.append("- Check for division by zero, add numerical stability")
                elif issue.type == "cuda_error":
                    lines.append("- Check CUDA version compatibility, try CPU fallback")
                elif issue.type == "import_error":
                    lines.append("- Install missing package or fix import path")
        else:
            lines.append("No critical issues detected in logs.")

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="alex",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"issues": [i.to_dict() for i in issues]},
        )

    async def metric_extractor(
        self,
        log_content: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Extract accuracy, F1, BLEU and other metrics from execution output."""
        metrics = self._extract_metrics(log_content)

        lines = ["## 📊 Alex's Metric Extractor", ""]
        if metrics:
            for name, value in metrics.items():
                lines.append(f"- **{name}**: {value}")
        else:
            lines.append("No metrics found in output.")
            lines.append("")
            lines.append("Looking for patterns like:")
            lines.append("- Accuracy: 0.XX")
            lines.append("- F1: 0.XX")
            lines.append("- Loss: 0.XX")
            lines.append("- BLEU: XX.X")

        return SessionMessage(
            type=MessageType.RESPONSE,
            sender="alex",
            recipients=[parent_message.sender] if parent_message else [],
            content="\n".join(lines),
            parent_id=parent_message.id if parent_message else None,
            metadata={"metrics": metrics},
        )

    async def dvi_report(
        self,
        repo_url: str,
        parent_message: SessionMessage | None = None,
    ) -> SessionMessage:
        """Generate a DVI (Document Verification Index) report."""
        report = DVIReport(
            paper_id=parent_message.metadata.get("paper_id", "") if parent_message else "",
            repo_url=repo_url,
        )

        # Check if we have execution data from previous runs
        if parent_message and parent_message.metadata.get("metrics"):
            report.metrics_actual = parent_message.metadata["metrics"]
        if parent_message and parent_message.metadata.get("issues"):
            report.issues = [Issue(**i) for i in parent_message.metadata["issues"]]

        # Calculate DVI score
        if report.metrics_actual and report.metrics_claimed:
            deviations = []
            for metric in report.metrics_claimed:
                if metric in report.metrics_actual:
                    claimed = report.metrics_claimed[metric]
                    actual = report.metrics_actual[metric]
                    if claimed > 0:
                        dev = abs(claimed - actual) / claimed
                        deviations.append(min(dev, 1.0))
            report.dvi_score = 1.0 - (sum(deviations) / len(deviations)) if deviations else 0.5
        else:
            report.dvi_score = 0.5  # Default when no comparison available

        critical_issues = [i for i in report.issues if i.severity == "critical"]
        if critical_issues:
            report.status = "FAILED"
            report.recommendation = f"Reproduction failed: {critical_issues[0].description}"
        elif report.dvi_score >= 0.9:
            report.status = "SUCCESS"
            report.recommendation = "Paper is highly reproducible. Proceed with confidence."
        elif report.dvi_score >= 0.7:
            report.status = "PARTIAL"
            report.recommendation = "Partial reproduction. Some metrics deviate from claims."
        else:
            report.status = "FAILED"
            report.recommendation = "Significant deviation from claimed results. Investigate further."

        self.reports[repo_url] = report

        return SessionMessage(
            type=MessageType.ANALYSIS_RESULT,
            sender="alex",
            recipients=[parent_message.sender] if parent_message else [],
            content=report.to_summary(),
            parent_id=parent_message.id if parent_message else None,
            metadata={"dvi_report": json.loads(report.to_json())},
        )

    def _discover_environment(self, repo_dir: Path) -> list[str]:
        """Discover the environment requirements of a repository."""
        info = []

        # Check for requirements.txt
        req_file = repo_dir / "requirements.txt"
        if req_file.exists():
            try:
                content = req_file.read_text(encoding="utf-8", errors="ignore")
                deps = [line.strip() for line in content.split("\n") if line.strip() and not line.startswith("#")]
                info.append(f"📦 requirements.txt: {len(deps)} dependencies")
                # Show key deps
                key_deps = [d for d in deps if any(k in d.lower() for k in ["torch", "tensorflow", "jax", "transformers", "numpy", "pandas"])]
                for dep in key_deps[:5]:
                    info.append(f"  - {dep}")
            except Exception:
                info.append("📦 requirements.txt: exists but unreadable")

        # Check for setup.py / pyproject.toml
        for fname in ["setup.py", "pyproject.toml", "setup.cfg"]:
            if (repo_dir / fname).exists():
                info.append(f"📦 {fname}: found")

        # Check for Dockerfile
        if (repo_dir / "Dockerfile").exists():
            info.append("🐳 Dockerfile: found")
        if (repo_dir / "docker-compose.yml").exists():
            info.append("🐳 docker-compose.yml: found")

        # Check for Python version
        python_version_files = [".python-version", "runtime.txt", "Pipfile"]
        for fname in python_version_files:
            if (repo_dir / fname).exists():
                info.append(f"🐍 {fname}: found")

        # Check for CUDA references
        for fname in ["requirements.txt", "setup.py", "pyproject.toml", "Dockerfile"]:
            fpath = repo_dir / fname
            if fpath.exists():
                try:
                    content = fpath.read_text(encoding="utf-8", errors="ignore")
                    if "cuda" in content.lower() or "gpu" in content.lower():
                        info.append(f"🖥️ CUDA/GPU dependency detected in {fname}")
                except Exception:
                    pass

        if not info:
            info.append("No environment files found. Manual setup required.")

        return info

    def _check_docker(self) -> bool:
        """Check if Docker is available."""
        try:
            result = subprocess.run(
                "docker --version", shell=True, capture_output=True, text=True, timeout=10,
            )
            return result.returncode == 0
        except Exception:
            return False

    def _parse_errors(self, log: str) -> list[Issue]:
        """Parse log content for known error patterns."""
        issues = []

        error_patterns = [
            (r"OOM|out\s+of\s+memory|CUDA\s+out\s+of\s+memory", "oom", "Out of memory error", "critical"),
            (r"NaN|nan|inf\b", "nan", "NaN/Inf detected in computation", "warning"),
            (r"ModuleNotFoundError|ImportError|No module named", "import_error", "Missing module/dependency", "critical"),
            (r"RuntimeError.*CUDA", "cuda_error", "CUDA runtime error", "critical"),
            (r"CUDA.*not\s+available", "cuda_error", "CUDA not available", "critical"),
            (r"Dependency.*Error|VersionConflict|Incompatible", "dependency_error", "Dependency version conflict", "warning"),
            (r"FileNotFoundError|No such file", "file_error", "Missing file or directory", "warning"),
            (r"PermissionError|Permission denied", "permission_error", "Permission denied", "warning"),
            (r"TimeoutError|timed?\s*out", "timeout", "Execution timeout", "warning"),
            (r"AssertionError|assert.*failed", "assertion_error", "Assertion failed", "warning"),
            (r"ValueError|TypeError", "value_error", "Value/Type error in code", "warning"),
            (r"SyntaxError", "syntax_error", "Syntax error in code", "critical"),
            (r"ConnectionError|requests\.exceptions", "network_error", "Network connection error", "warning"),
        ]

        for pattern, issue_type, description, severity in error_patterns:
            if re.search(pattern, log, re.IGNORECASE):
                # Only add if not already present
                if not any(i.type == issue_type for i in issues):
                    issues.append(Issue(type=issue_type, description=description, severity=severity))

        return issues

    def _extract_metrics(self, output: str) -> dict[str, float]:
        """Extract numeric metrics from execution output."""
        metrics = {}

        metric_patterns = [
            (r"[Aa]ccuracy[:\s]+(\d+\.?\d*)%?", "accuracy", 100),
            (r"[Ff]1[- ]?[Ss]core?[:\s]+(\d+\.?\d*)%?", "f1_score", 100),
            (r"[Pp]recision[:\s]+(\d+\.?\d*)%?", "precision", 100),
            (r"[Rr]ecall[:\s]+(\d+\.?\d*)%?", "recall", 100),
            (r"[Bb][Ll][Ee][Uu][-\s]*(?:\d+)?[:\s]+(\d+\.?\d*)", "bleu", 100),
            (r"[Rr][Oo][Uu][Gg][Ee][-\s]*[Ll]?[:\s]+(\d+\.?\d*)", "rouge_l", 100),
            (r"[Ll]oss[:\s]+(\d+\.?\d*)", "loss", 1),
            (r"[Pp]erplexity[:\s]+(\d+\.?\d*)", "perplexity", 1),
            (r"[Mm]AP[:\s]+(\d+\.?\d*)%?", "mAP", 100),
            (r"[Ii]oU[:\s]+(\d+\.?\d*)%?", "IoU", 100),
            (r"[Tt]op[-]?1[:\s]+(\d+\.?\d*)%?", "top1_accuracy", 100),
            (r"[Tt]op[-]?5[:\s]+(\d+\.?\d*)%?", "top5_accuracy", 100),
        ]

        for pattern, name, divisor in metric_patterns:
            match = re.search(pattern, output)
            if match:
                value = float(match.group(1))
                if divisor > 1:
                    value = value / divisor
                metrics[name] = round(value, 4)

        return metrics
