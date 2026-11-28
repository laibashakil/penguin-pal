"""Import this first in every test: it points Pingu at a throwaway home folder,
so tests never touch your real ~/.penguin-pal."""
import os
import sys
import tempfile

HOME = tempfile.mkdtemp(prefix="pingu-test-home-")
os.environ["USERPROFILE"] = HOME
os.environ["HOME"] = HOME
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pingu import config as cfg  # noqa: E402

assert cfg.PAL_DIR.startswith(HOME), "tests must not use the real home folder"


def tk_available():
    try:
        import tkinter as tk
        root = tk.Tk()
        root.destroy()
        return True
    except Exception:
        return False
