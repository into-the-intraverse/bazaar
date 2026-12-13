"""Shared test setup: the scripts folder on sys.path."""

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "youread" / "scripts"
sys.path.insert(0, str(SCRIPTS))
