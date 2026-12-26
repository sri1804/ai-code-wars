"""All settings in one place. Everything here is written into every run log."""
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGETS = ROOT / "targets"
RESULTS = ROOT / "results"


@dataclass(frozen=True)
class Condition:
    key: str
    name: str
    red: bool        # does a Red Team attack report exist?
    debate: bool     # do the teams exchange arguments? (nothing else changes, see tests/test_fairness.py)
    execution: bool  # do the agents SEE test results? (the referee always runs them for the logs)


CONDITIONS = {
    c.key: c
    for c in [
        Condition("A", "Blue only", False, False, False),
        Condition("B", "Red -> Blue", True, False, False),
        Condition("C", "Red <-> Blue debate", True, True, False),
        Condition("D", "Debate + execution", True, True, True),
        Condition("E", "Red -> Blue + execution (RvB-style)", True, False, True),
    ]
}


@dataclass(frozen=True)
class Settings:
    model: str = "qwen2.5-coder:7b-instruct-q4_K_M"
    ollama_url: str = "http://127.0.0.1:11434"
    temperature: float = 0.4
    num_ctx: int = 16384     # large enough that a long debate is never cut
    num_predict: int = 2048
    request_timeout: int = 600
    max_rounds: int = 5      # RvB: max_epoch = 5
    red_attempts: int = 3    # attacks Red may try in each round before Blue's turn
    patch_retries: int = 3   # RvB: up to 3 retries when a repair fails
    patience: int = 2        # stop after this many rounds with no progress (RvB uses 3)
    protocol: str = "v3"     # v1 was the pilot, v2 had a fault, see PROTOCOL.md

    def as_dict(self):
        return asdict(self)
