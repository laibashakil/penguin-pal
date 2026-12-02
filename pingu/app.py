"""Start Pingu: settings, logging, one-at-a-time, then the penguin."""
import argparse
import datetime
import os
import sys

from . import __version__
from . import config as cfg
from .lines import load_custom_lines
from .prayer import start_test_prayer
from .winapi import already_running, enable_dpi_awareness

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ARGV = []


def relaunch_args():
    """Command line to start Pingu again the same way it was started this time."""
    args = [a for a in (_ARGV or sys.argv[1:]) if a != "--setup"]
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if os.path.exists(pyw):
        exe = pyw
    launcher = os.path.join(PROJECT_DIR, "penguin.pyw")
    if os.path.exists(launcher):
        return [exe, launcher] + args
    return [exe, "-m", "pingu"] + args             # installed with pip: no launcher file


def setup_logging():
    """pythonw has nowhere to print errors, so they go to ~/.penguin-pal/pingu.log (kept small)."""
    if sys.stderr is not None and sys.stderr.isatty():
        return
    try:
        os.makedirs(cfg.PAL_DIR, exist_ok=True)
        if os.path.exists(cfg.LOG_FILE) and os.path.getsize(cfg.LOG_FILE) > 512 * 1024:
            os.replace(cfg.LOG_FILE, cfg.LOG_FILE + ".old")
        sys.stderr = open(cfg.LOG_FILE, "a", encoding="utf-8", buffering=1)
        sys.stderr.write("\n--- Pingu %s started %s ---\n" % (__version__, datetime.datetime.now().isoformat(" ", "seconds")))
    except OSError:
        pass


def parse_args(argv):
    p = argparse.ArgumentParser(prog="pingu", description="A pixel-art desktop penguin for Windows.")
    p.add_argument("--test", action="store_true",
                   help="test mode: reminders within minutes and a pretend prayer 20 seconds after launch")
    p.add_argument("--setup", action="store_true", help="show the welcome / settings window on launch")
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    return p.parse_args(argv)


def main(argv=None):
    global _ARGV
    _ARGV = list(sys.argv[1:] if argv is None else argv)
    args = parse_args(_ARGV)
    setup_logging()
    if already_running():
        return 0
    first_run = cfg.is_first_run()
    cfg.load()
    load_custom_lines(cfg.LINES_FILE)
    from .claude_connect import sync as sync_claude
    sync_claude()                                  # connected before? connect any new Claude account too
    if args.test:
        cfg.enable_test_mode()
        start_test_prayer()
    enable_dpi_awareness()

    from .penguin import Penguin
    Penguin(first_run=first_run or args.setup).run()
    return 0
