#!/usr/bin/env python3
"""Backward-compatible entry point for the standalone sing-box builder."""

import os
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
runpy.run_path(str(ROOT / "singbox" / "scripts" / "build.py"), run_name="__main__")
