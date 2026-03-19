"""
Docker sandbox configurations for LabOS.
"""

from labos_core.sandbox.dockerfiles import get_cuda_dockerfile, get_cpu_dockerfile

__all__ = ["get_cuda_dockerfile", "get_cpu_dockerfile"]
