"""Double-click to connect (or disconnect) Pingu and Claude Code.

Same as right-click Pingu > Connect to Claude Code.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pingu.claude_connect import run_connect_dialog  # noqa: E402

run_connect_dialog()
