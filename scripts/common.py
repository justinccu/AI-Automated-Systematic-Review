"""Shared paths for the T10 evaluation (code copied from T9 and extended; T9 caches are reused unchanged)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HW9 = ROOT  # T9 scripts import this name
RAW = os.path.join(ROOT, "data", "raw")
CACHE = os.path.join(ROOT, "cache")
OUT = os.path.join(ROOT, "outputs")
