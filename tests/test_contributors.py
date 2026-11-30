"""CONTRIBUTORS.md is generated from the manifests; only people are credited."""
import sys

from helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import gen_contributors  # noqa: E402


def test_contributors_file_is_current():
    text, ai = gen_contributors.render()
    assert (ROOT / "CONTRIBUTORS.md").read_text(encoding="utf-8") == text
    assert ai == [], "an AI tool is named as an author in a manifest"


def test_ai_tools_are_not_credited_as_people(monkeypatch):
    mans = {"x": {"author": "AI-Hydro Agent, AI-Hydro", "contributors": ["Ada Lovelace, Analytical Society", "Claude"]}}
    monkeypatch.setattr(gen_contributors, "manifests", lambda: mans)
    monkeypatch.setattr(gen_contributors, "courses", lambda: [])
    text, ai = gen_contributors.render()
    assert [a[0] for a in ai] == ["AI-Hydro Agent", "Claude"]
    assert "| Ada Lovelace |" in text and "| AI-Hydro Agent |" not in text
    assert "AI-Hydro Agent (author of module `x`)" in text
