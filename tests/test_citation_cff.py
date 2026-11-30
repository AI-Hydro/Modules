"""Shape check of CITATION.cff (no cffconvert here; run `cffconvert --validate` once in CI or by the owner)."""
import re

import pytest

from helpers import ROOT

SPDX = {"CC-BY-4.0", "MIT"}


def load():
    yaml = pytest.importorskip("yaml")
    return yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))


def test_citation_cff_has_the_required_keys_and_a_valid_licence():
    c = load()
    assert c["cff-version"] == "1.2.0"
    for k in ("message", "title", "authors"):
        assert c[k], k
    assert c["authors"] and all("family-names" in a or "name" in a for a in c["authors"])
    assert c["license"] in SPDX and c["license"] == "CC-BY-4.0"
    assert re.fullmatch(r"https://github\.com/AI-Hydro/Modules", c["repository-code"])
    assert "doi" not in c      # none issued yet
