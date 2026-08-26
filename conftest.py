"""Root conftest.

Guarantees the project root is importable as `app.*` regardless of how
pytest is invoked (bare `pytest` vs `python -m pytest`, or a different
--import-mode). Without this, `from app import storage` in
tests/conftest.py can fail with `ModuleNotFoundError: No module named
'app'` depending on invocation.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
