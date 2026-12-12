"""Shared paths for the T9 proof of concept."""
import os

HW9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(HW9, "data", "raw")
CACHE = os.path.join(HW9, "cache")
OUT = os.path.join(HW9, "outputs")
