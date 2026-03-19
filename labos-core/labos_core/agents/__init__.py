"""
LabOS Agents — The Six Research Agents

Dr. Reed (Mentor), Rick (Scout), Zoe (Analyst), Alex (Engineer), Ame (Admin), Vicky (Spark)
"""

from labos_core.agents.dr_reed import DrReed
from labos_core.agents.rick import Rick
from labos_core.agents.zoe import Zoe
from labos_core.agents.alex import Alex
from labos_core.agents.ame import Ame
from labos_core.agents.vicky import Vicky

__all__ = ["DrReed", "Rick", "Zoe", "Alex", "Ame", "Vicky"]

AGENT_REGISTRY: dict[str, type] = {
    "dr-reed": DrReed,
    "rick": Rick,
    "zoe": Zoe,
    "alex": Alex,
    "ame": Ame,
    "vicky": Vicky,
}
