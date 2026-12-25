"""Tests for tools/run_tests_low.py argument handling."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "run_tests_low.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("run_tests_low", _SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


run_tests_low = _load_module()


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["-q", "tests/test_x.py"],
        ["--no-header", "tests/test_x.py"],
        ["--new-first"],
        ["--nf"],
        ["--numprocesses-extra"],
        ["--", "-n", "4"],
        ["--", "--numprocesses=2"],
    ],
)
def test_adds_default_n8_when_unset(argv):
    assert run_tests_low.build_pytest_args(argv) == ["-n", "8", *argv]


@pytest.mark.parametrize(
    "argv",
    [
        ["-n", "4", "tests/test_x.py"],
        ["-n4", "tests/test_x.py"],
        ["-n=4", "tests/test_x.py"],
        ["-n", "0", "tests/test_x.py"],
        ["-n0"],
        ["-n", "auto"],
        ["-n", "logical"],
        ["--numprocesses", "4", "tests/test_x.py"],
        ["--numprocesses=4", "tests/test_x.py"],
        ["--numprocesses=0"],
        ["--numprocesses=auto"],
        ["-q", "--numprocesses", "2"],
    ],
)
def test_explicit_numprocesses_wins(argv):
    assert run_tests_low.build_pytest_args(argv) == argv


@pytest.mark.parametrize(
    "argv",
    [
        ["-n"],
        ["--numprocesses"],
        ["--numprocesses="],
        ["-n", "bad"],
    ],
)
def test_malformed_explicit_flag_passes_through_unmasked(argv):
    # Appending/prepending -n 8 must not hide a missing or invalid value from pytest.
    assert run_tests_low.build_pytest_args(argv) == argv


def test_build_pytest_args_is_idempotent():
    once = run_tests_low.build_pytest_args(["-q", "tests/test_x.py"])
    twice = run_tests_low.build_pytest_args(once)
    assert twice == once == ["-n", "8", "-q", "tests/test_x.py"]


def test_main_forwards_defaulted_args_to_pytest(monkeypatch):
    captured: list[list[str]] = []
    monkeypatch.setattr(run_tests_low, "set_low_priority", lambda: None)
    monkeypatch.setattr(pytest, "main", lambda args: (captured.append(args), 0)[1])

    assert run_tests_low.main(["-q", "tests/test_x.py"]) == 0
    assert run_tests_low.main(["-n", "0", "-q", "tests/test_x.py"]) == 0
    assert captured == [
        ["-n", "8", "-q", "tests/test_x.py"],
        ["-n", "0", "-q", "tests/test_x.py"],
    ]
