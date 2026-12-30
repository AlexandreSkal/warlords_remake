"""Finds the design of a building: `../<building>.py` with make(level), and ruin(level) when it has its own ruin."""
import importlib.util
from pathlib import Path


def make(which, level, what="make"):
    f = Path(__file__).resolve().parents[1] / f"{which.replace('-', '_')}.py"
    s = importlib.util.spec_from_file_location(f.stem, f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return getattr(m, what)(level)
