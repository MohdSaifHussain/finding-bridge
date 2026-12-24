"""Offline pin and line-ending checks. The full lock check also queries PyPI."""

import re

from tools import lock


def test_reviewed_pins_match_constraints():
    rows = re.findall(r"^([\w-]+)==(\S+)", lock.LOCK.read_text(encoding="utf-8"), re.M)
    assert rows == list(lock.PINS.items())


def test_windows_regeneration_keeps_lf_for_the_container(tmp_path, monkeypatch):
    target = tmp_path / "constraints.txt"
    monkeypatch.setattr(lock, "LOCK", target)
    monkeypatch.setattr(lock, "fetch_all", lambda: {name: ["a" * 64] for name in lock.PINS})
    assert lock.main(["lock.py"]) == lock.EXIT_OK
    assert b"\\\n" in target.read_bytes()
    assert b"\r" not in target.read_bytes()
