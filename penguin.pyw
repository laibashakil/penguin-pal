"""Double-click to start Pingu (the .pyw extension means no console window).

Same as `python -m pingu`. Options: --test (everything happens within minutes),
--setup (show the welcome / settings window).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pingu.app import main  # noqa: E402

sys.exit(main())
