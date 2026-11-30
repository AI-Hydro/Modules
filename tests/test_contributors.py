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
    mans = {"x": {"author": "AI-Hydro Agent, AI-Hydro", "contributors": ["Ada Lovelace, Analytical Society", "Claude", "AI-Hydro Team"]}}
    monkeypatch.setattr(gen_contributors, "manifests", lambda: mans)
    monkeypatch.setattr(gen_contributors, "courses", lambda: [])
    text, ai = gen_contributors.render()
    assert [a[0] for a in ai] == ["AI-Hydro Agent", "Claude"]
    assert "| Ada Lovelace |" in text and "| AI-Hydro Agent |" not in text
    assert "AI-Hydro Agent (author of module `x`)" in text


import pytest  # noqa: E402


@pytest.mark.parametrize("name", ["Claude Monet", "Maria Bot", "Codex Ng", "Ana Gemini", "Gemma Copilot-Smith"])
def test_real_people_are_not_false_positives(name):
    assert gen_contributors.classify(name) == "human"


@pytest.mark.parametrize("name", ["AI-Hydro Agent", "ChatGPT", "dependabot[bot]", "claude", "AI assistant", "GitHub Copilot"])
def test_ai_tool_names_are_caught(name):
    assert gen_contributors.classify(name) == "ai"


def test_organisational_label_is_listed_not_failed(monkeypatch):
    monkeypatch.setattr(gen_contributors, "manifests", lambda: {"x": {"author": "AI-Hydro Team"}})
    monkeypatch.setattr(gen_contributors, "courses", lambda: [])
    text, ai = gen_contributors.render()
    assert ai == [] and "## Not attributed to an individual" in text and "- AI-Hydro Team (author of module `x`)" in text


def test_human_confirmed_overrides_and_none_name_and_pipes_are_safe(monkeypatch):
    mans = {"x": {"author": "Claude, Somewhere | Else", "human_confirmed": True}}
    monkeypatch.setattr(gen_contributors, "manifests", lambda: mans)
    monkeypatch.setattr(gen_contributors, "courses", lambda: [(None, {"courseId": "c", "authors": [{"name": None}]})])
    text, ai = gen_contributors.render()
    assert ai == [] and "| Claude | Somewhere \\| Else |" in text
