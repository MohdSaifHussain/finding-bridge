"""Offline controls for the weekly currency job (D-090, #20 and #35)."""

import json
import subprocess

import pytest

from tools import currency_check as currency


def run_check(monkeypatch, page):
    def fetch(url):
        if "owasp.org" in url:
            return "Top 10 for LLM Applications 2026"
        if "atlas-data" in url:
            return "version: 5.6.0"
        if url.endswith("/si-risk-management-framework-resources"):
            return page
        # The old RMF landing page no longer lists the profile.
        return "<h1>SI Risk Management Framework</h1>"

    opened = []
    monkeypatch.setattr(currency, "_get", fetch)
    monkeypatch.setattr(currency, "latest_garak", lambda: (currency.pinned_garak(), "test"))
    monkeypatch.setattr(currency, "open_issue", lambda *args: opened.append(args) or "opened")
    return currency.main(["currency_check.py"]), opened


def test_current_profile_on_resources_page(monkeypatch, capsys):
    page = (
        "<li>NIST-AI-<span>600-1</span>, Generative AI Profile (July 26, 2024)</li>"
        "<li>Another document, revised</li>"
    )
    assert run_check(monkeypatch, page) == (0, [])
    assert (
        "NIST AI 600-1: pinned 600-1 (July 2024), observed 600-1: current"
        in capsys.readouterr().out
    )


def test_missing_profile_is_inconclusive(monkeypatch, capsys):
    assert run_check(monkeypatch, "<h1>Resources</h1>") == (1, [])
    out = capsys.readouterr().out
    assert "could-not-check" in out and "NIST AI 600-1" in out
    assert "MITRE ATLAS: pinned" in out


@pytest.mark.parametrize(
    ("page", "observed"),
    [
        ("NIST AI 600-1 revised", "600-1 revised"),
        ("NIST-AI-600-1 withdrawn", "600-1 withdrawn"),
        ("NIST&nbsp;AI 600-1 superseded", "600-1 superseded"),
        ("NIST-AI-600-1 and NIST-AI-600-2", "600-2"),
        ("NIST AI 600-10", "600-10"),
    ],
)
def test_explicit_nist_signals_still_raise_one_alert(monkeypatch, page, observed):
    rc, opened = run_check(monkeypatch, page)
    assert rc == 0 and len(opened) == 1
    label, title, _, _ = opened[0]
    assert label == "standards-currency"
    assert title == f"NIST AI 600-1: review required ({observed}), pinned 600-1 (July 2024)"


def test_existing_release_only_suppresses_its_own_version(monkeypatch):
    old = "garak 0.17.1 released: re-check fixture currency (pinned 0.17.0)"
    new = old.replace("0.17.1", "0.18.0")
    created = []

    def gh(args, **kwargs):
        if args[2] == "list":
            return subprocess.CompletedProcess(args, 0, json.dumps([{"title": old}]))
        assert args[2] == "create"
        created.append(args[args.index("--title") + 1])
        return subprocess.CompletedProcess(args, 0, "new issue")

    monkeypatch.setattr(subprocess, "run", gh)
    assert currency.open_issue("fixture-currency", old, "", False) == "already-open"
    assert currency.open_issue("fixture-currency", new, "", False) == "new issue"
    assert created == [new]


def test_dry_run_needs_no_github_login(monkeypatch):
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: pytest.fail("gh called in dry run"))
    assert currency.open_issue("fixture-currency", "garak 9.9.9 released", "", True) == "WOULD-OPEN"
