"""
Runs every test and prints a pass / fail report.

    cd ai-career-profiler
    python tests/run_tests.py

Works offline: Groq and MyCareersFuture are replaced by fakes during the tests.
"""

import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_backend  # noqa: E402
import test_app  # noqa: E402

passed, failed = 0, []
start = time.time()
for module in [test_backend, test_app]:
    print(f"\n=== {module.__name__} ===")
    for name in dir(module):
        if not name.startswith("test_"):
            continue
        test_start = time.time()
        try:
            getattr(module, name)()
            passed += 1
            print(f"  PASS  {name}  ({time.time() - test_start:.1f}s)")
        except Exception:
            failed.append(name)
            print(f"  FAIL  {name}")
            traceback.print_exc()

print(f"\n{passed} passed, {len(failed)} failed in {time.time() - start:.0f}s")
sys.exit(1 if failed else 0)
