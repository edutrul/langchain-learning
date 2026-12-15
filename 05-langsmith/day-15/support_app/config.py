"""Explicit application settings; defaults require no server or cloud."""
from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

DAY_DIR = Path(__file__).resolve().parents[1]
ROOT = DAY_DIR.parents[1]

@dataclass(frozen=True)
class Settings:
    generator: str = "deterministic"
    judge: str = "deterministic"
    model: str = "gemma3:4b"
    regressed: bool = False
    cloud: bool = False
    db_path: str = str(ROOT / ".local/langgraph/day15.sqlite")
    fail_after_generation: bool = False
    generation_journal: str | None = None

def configured(*, cloud=False, generator="deterministic", judge="deterministic"):
    """Load private configuration without allowing .env to opt into cloud use."""
    load_dotenv(DAY_DIR / ".env", override=False)
    load_dotenv(ROOT / ".env", override=False)
    return Settings(generator=generator, judge=judge, cloud=cloud,
                    model=os.getenv("DAY15_MODEL", "gemma3:4b"))
