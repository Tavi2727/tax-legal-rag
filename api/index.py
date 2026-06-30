import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from main import app  # noqa: E402

# Vercel's Python runtime looks for a variable named `app` (ASGI) in this file.
