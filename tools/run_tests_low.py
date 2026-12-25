"""Run pytest at BELOW_NORMAL priority (children inherit it).

Args pass through to pytest, defaulting to `-n 8` when no `-n` or
`--numprocesses` flag is given so `pyproject.toml`'s `-n auto` does not spawn
one worker per logical core on high-core machines. Any explicit value wins,
including `-n 0`.

Run from the checkout whose src/ you want tested (pyproject's
`pythonpath = ["src"]` picks that copy, not the live install):

    python tools/run_tests_low.py -q -p no:cacheprovider
    python ../../tools/run_tests_low.py -q -n 4 tests/test_x.py   # from a worktree
"""
from __future__ import annotations

import sys

DEFAULT_NUMPROCESSES = 8


def _has_numprocesses(args: list[str]) -> bool:
    """Return True when args explicitly pass -n or --numprocesses."""
    for arg in args:
        if arg == "--":
            return False
        if arg.startswith("-n"):
            return True
        if arg == "--numprocesses" or arg.startswith("--numprocesses="):
            return True
    return False


def build_pytest_args(
    argv: list[str],
    default_workers: int = DEFAULT_NUMPROCESSES,
) -> list[str]:
    """Return pytest args with `-n <default_workers>` prepended when unset."""
    if _has_numprocesses(argv):
        return list(argv)
    return ["-n", str(default_workers), *argv]


def set_low_priority() -> None:
    """Lower the current process priority to BELOW_NORMAL on Windows."""
    if sys.platform == "win32":
        import ctypes

        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS


def main(argv: list[str] | None = None) -> int:
    set_low_priority()
    import pytest

    args = sys.argv[1:] if argv is None else argv
    return pytest.main(build_pytest_args(args))


if __name__ == "__main__":
    sys.exit(main())
