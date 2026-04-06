#!/usr/bin/env python3
"""
Error Recovery — Gold Tier AI Employee
Provides log_error() for structured error logging
and safe_run() for exception-safe function execution with fallback.
"""

import os
import traceback
from datetime import datetime, date
from pathlib import Path
from typing import Any, Callable, Optional

VAULT_ROOT = Path(__file__).parent.parent
ERROR_LOGS_DIR = VAULT_ROOT / "Error_Logs"
ERROR_LOGS_DIR.mkdir(parents=True, exist_ok=True)


def log_error(source: str, error_msg: str, recovery_action: str = "None") -> str:
    """
    Append a structured error entry to today's error log.
    Returns the path of the error log file.
    """
    today = date.today().strftime("%Y-%m-%d")
    log_path = ERROR_LOGS_DIR / f"errors_{today}.md"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Create file with header if it doesn't exist
    if not log_path.exists():
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"# Error Log — {today}\n\n")
            f.write(f"**System:** Gold Tier AI Employee  \n")
            f.write(f"**Generated:** {timestamp}\n\n")
            f.write("---\n\n")

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"## [{timestamp}] ERROR — {source}\n\n")
        f.write(f"**Source:** {source}  \n")
        f.write(f"**Error:** {error_msg}  \n")
        f.write(f"**Recovery Action:** {recovery_action}  \n\n")
        f.write("---\n\n")

    print(f"[ERROR LOGGED] {source}: {error_msg}", flush=True)
    return str(log_path)


def safe_run(
    func: Callable,
    source_name: str,
    fallback: Optional[Callable] = None,
    *args,
    **kwargs,
) -> Any:
    """
    Execute func safely. On exception:
    - Log the error to today's error log
    - Run fallback() if provided
    - Return None if no fallback

    Usage:
        result = safe_run(my_function, "MyModule", fallback_fn, arg1, arg2)
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        tb = traceback.format_exc()
        error_msg = f"{type(e).__name__}: {e}"
        recovery_desc = f"Fallback '{fallback.__name__}' executed" if fallback else "No fallback provided"

        log_error(source_name, error_msg, recovery_desc)

        # Log full traceback to stderr for debugging
        import sys
        print(f"[TRACEBACK — {source_name}]\n{tb}", file=sys.stderr)

        if fallback:
            try:
                return fallback()
            except Exception as fe:
                log_error(
                    f"{source_name}::fallback",
                    f"{type(fe).__name__}: {fe}",
                    "Fallback also failed — returning None"
                )
        return None


# --- Convenience decorators ---
def with_error_recovery(source_name: str, fallback_value: Any = None):
    """
    Decorator: wraps a function with safe_run error handling.
    
    @with_error_recovery("MyModule", fallback_value=False)
    def risky_function():
        ...
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                tb = traceback.format_exc()
                log_error(source_name, f"{type(e).__name__}: {e}", f"Returning fallback: {fallback_value}")
                import sys
                print(f"[TRACEBACK — {source_name}]\n{tb}", file=sys.stderr)
                return fallback_value
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


if __name__ == "__main__":
    print("=== Error Recovery Module — Self-Test ===\n")

    # Test log_error
    path = log_error(
        "error_recovery.py (self-test)",
        "This is a test error entry",
        "Self-test — no real recovery needed"
    )
    print(f"Error log written to: {path}\n")

    # Test safe_run with a failing function
    def always_fails():
        raise ValueError("Intentional test exception")

    def my_fallback():
        return "FALLBACK_RESULT"

    result = safe_run(always_fails, "TestModule", my_fallback)
    print(f"safe_run result with fallback: {result}")

    # Test safe_run with a working function
    def works_fine(x, y):
        return x + y

    result2 = safe_run(works_fine, "MathModule", None, 3, 4)
    print(f"safe_run result (no error): {result2}")

    print("\nSelf-test complete.")
