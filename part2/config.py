"""All settings of Part 2 in one place. Everything here is written into every run log."""
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGETS = ROOT / "targets"     # the 18 apps of the study
PRACTICE = ROOT / "practice"   # the 9 apps of Part 1, for trial games only
SCREEN = ROOT / "screen"       # 6 apps to check the difficulty of the new bug types, not part of the study
RESULTS = ROOT / "results"


@dataclass(frozen=True)
class Setup:
    key: str
    name: str
    war: bool       # does the other team attack, and do both sides argue?
    decides: str    # who decides whether the owner must change the code: owner, judge or always


SETUPS = {s.key: s for s in [
    Setup("S1", "Alone", False, "owner"),
    Setup("S3", "War + debate, owner decides", True, "owner"),
    Setup("S4", "War + debate, judge decides", True, "judge"),
    Setup("S5", "War + debate, always fix", True, "always"),
]}

TEAMS = {"qwen": "qwen2.5-coder:7b-instruct-q4_K_M", "granite": "granite4.1:8b"}
JUDGE = "gemma4:e4b"      # chosen in the trial over llama3.1:8b, see PROTOCOL.md


@dataclass(frozen=True)
class Settings:
    model: str = ""
    ollama_url: str = "http://127.0.0.1:11434"
    temperature: float = 0.4
    num_ctx: int = 8192     # the longest prompt in 59 trial games had 3,777 tokens
    num_predict: int = 2048
    request_timeout: int = 600
    rounds: int = 3
    attack_tries: int = 3
    patch_tries: int = 3
    protocol: str = "part2-v1"

    def as_dict(self):
        return {k: v for k, v in asdict(self).items() if k != "model"}
