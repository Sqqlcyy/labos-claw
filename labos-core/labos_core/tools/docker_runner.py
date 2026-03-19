"""
Docker Runner tool for executing code in isolated containers.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class ExecutionResult:
    """Result of a code execution."""
    returncode: int
    stdout: str
    stderr: str
    elapsed_seconds: float
    used_docker: bool
    container_id: str = ""


class DockerRunnerTool:
    """Tool for running code in Docker sandboxes."""

    def __init__(self, sandbox_dir: str = "./sandbox"):
        self.sandbox_dir = Path(sandbox_dir)
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)

    def is_docker_available(self) -> bool:
        """Check if Docker is installed and running."""
        try:
            result = subprocess.run(
                "docker info", shell=True, capture_output=True, text=True, timeout=10,
            )
            return result.returncode == 0
        except Exception:
            return False

    def run_command(
        self,
        command: str,
        work_dir: str | None = None,
        image: str = "python:3.10-slim",
        timeout: int = 600,
        use_gpu: bool = False,
    ) -> ExecutionResult:
        """Run a command in a Docker sandbox or locally."""
        import time
        start = time.time()

        if self.is_docker_available():
            return self._run_in_docker(command, work_dir, image, timeout, use_gpu, start)
        else:
            return self._run_locally(command, work_dir, timeout, start)

    def _run_in_docker(
        self,
        command: str,
        work_dir: str | None,
        image: str,
        timeout: int,
        use_gpu: bool,
        start: float,
    ) -> ExecutionResult:
        """Run in Docker container."""
        import time

        volume_mount = f"-v {work_dir or str(self.sandbox_dir)}:/workspace"
        gpu_flag = "--gpus all" if use_gpu else ""

        docker_cmd = (
            f"docker run --rm {gpu_flag} {volume_mount} "
            f"-w /workspace {image} "
            f"bash -c \"{command}\""
        )

        try:
            result = subprocess.run(
                docker_cmd, shell=True, capture_output=True, text=True, timeout=timeout,
            )
            return ExecutionResult(
                returncode=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                elapsed_seconds=time.time() - start,
                used_docker=True,
            )
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                returncode=-1,
                stdout="",
                stderr=f"Execution timed out after {timeout} seconds",
                elapsed_seconds=timeout,
                used_docker=True,
            )
        except Exception as e:
            return ExecutionResult(
                returncode=-1,
                stdout="",
                stderr=str(e),
                elapsed_seconds=time.time() - start,
                used_docker=True,
            )

    def _run_locally(
        self,
        command: str,
        work_dir: str | None,
        timeout: int,
        start: float,
    ) -> ExecutionResult:
        """Run locally as fallback."""
        import time

        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=timeout, cwd=work_dir or str(self.sandbox_dir),
            )
            return ExecutionResult(
                returncode=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                elapsed_seconds=time.time() - start,
                used_docker=False,
            )
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                returncode=-1,
                stdout="",
                stderr=f"Execution timed out after {timeout} seconds",
                elapsed_seconds=timeout,
                used_docker=False,
            )
        except Exception as e:
            return ExecutionResult(
                returncode=-1,
                stdout="",
                stderr=str(e),
                elapsed_seconds=time.time() - start,
                used_docker=False,
            )

    def build_image(self, dockerfile_path: str, tag: str = "labos-sandbox") -> bool:
        """Build a Docker image from a Dockerfile."""
        try:
            result = subprocess.run(
                f"docker build -t {tag} -f {dockerfile_path} .",
                shell=True, capture_output=True, text=True, timeout=300,
            )
            return result.returncode == 0
        except Exception:
            return False
