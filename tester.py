import subprocess
from typing import Tuple


def run_tests(test_path: str = "dummy_repo/tests", timeout: int = 30) -> Tuple[int, str, str]:
    """Run pytest against the provided tests path and return (exit_code, stdout, stderr)."""
    try:
        cp = subprocess.run(["pytest", test_path], capture_output=True, text=True, timeout=timeout)
        return cp.returncode, cp.stdout, cp.stderr
    except subprocess.TimeoutExpired as e:
        return 124, "", f"Timeout: {e}"
    except Exception as e:
        return 1, "", str(e)
