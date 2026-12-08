"""water-cycle: no unsourced magnitudes, computed lapse rates, mass-conserving bucket, working scrubber."""
import re

import pytest

from helpers import core_block, module_text, run_node, run_python, static_cell_sources

T = module_text("water-cycle-in-motion")


def test_dew_point_cell_numbers_match_text():
    out = run_python(static_cell_sources(T)["dewpoint-lapse"])
    dry = float(re.search(r"Dry adiabatic lapse rate : ([0-9.]+) K/km", out).group(1))
    dew = float(re.search(r"Dew-point lapse rate     : ([0-9.]+) K/km", out).group(1))
    g, cp, Rd, Rv, Lv, Tk, Td = 9.80665, 1005.0, 287.05, 461.5, 2.5e6, 288.15, 283.15
    assert dry == pytest.approx(g / cp * 1000, abs=5e-3)
    assert dew == pytest.approx((g / (Rd * Tk)) * (Rv * Td ** 2 / Lv) * 1000, abs=5e-3)
    assert f"{dry:.2f} K/km" in T and f"{dew:.2f} K/km" in T
    assert dew < dry / 4                                       # dew point falls far more slowly than the air


def test_bucket_conserves_mass():
    js = core_block(T) + """
var S=45,err=0,seq=[0,3,10,10,0.5,7,10,10,0],bal=0;
for(var k=0;k<3000;k++){var P=seq[k%seq.length],s=stepBucket(S,P,2,0.05);bal+= (P-s.ET-s.R)*0.05;
 err=Math.max(err,Math.abs(S+(P-s.ET-s.R)*0.05-s.S));S=s.S;}
console.log(JSON.stringify({err:err,closure:45+bal-S}));"""
    r = run_node(js)
    assert r["err"] < 1e-10 and abs(r["closure"]) < 1e-8


def test_unsourced_magnitudes_removed():
    for stale in ["1 200 mm", "1 000 mm", "≈ 1 000", "≈ 40 %", "40 000 km", "1 °C per 100 m", "1–300 mm", "snowpack", "default_rng"]:
        assert stale not in T, stale
    assert "ΔS" in T and "Only over many years" in T


def test_scrubber_has_a_range_fallback_and_balance_readouts():
    assert 'id="stageRange"' in T and "wireStageRange" in T
    for ident in ['id="bET"', 'id="bR"', 'id="bDS"', 'id="bS"']:
        assert ident in T


def test_pictures_are_one_side_view_with_an_ocean_and_follow_the_theme():
    # the cycle diagram and the film share one composition: ocean on the left, land on the right
    svg = T[T.index('<svg id="cycleSvg"'):T.index("</svg>", T.index('<svg id="cycleSvg"'))]
    assert ">ocean<" in svg and "water table" in svg and "groundwater flow" in svg
    for ident in ["arrow-evap", "arrow-transp", "arrow-cond", "arrow-precip", "arrow-infil", "arrow-runoff", "cloud-glow"]:
        assert f'id="{ident}"' in svg, ident
    assert "#" not in re.sub(r"url\(#\w+\)", "", svg).replace('fill="#fff"', "")       # colours are tokens, not literals
    film = static_cell_sources(T)["water-cycle-film"]
    assert film.startswith("from manim import *")
    assert '"ocean"' in film and "groundwater flow" in film and "background_color" in film
    assert "css:shared/theme.css" in T and "js:shared/theme.js" in T
    BODY = T[T.index("<body"):T.index("/*@@BEGIN js:shared/ready.js")]            # the lesson's own markup, before the shared scripts
    for stale in ["Hover to begin", "Plants pump", "plants pump", "without the bridge", "falls back gracefully", "kernel environment",
                  "none are quoted here", "not quoted here", "The bathtub"]:
        assert stale not in BODY, stale
    assert "it is not pumped by the plant" in BODY


def test_bucket_text_reads_its_numbers_from_the_model():
    js = core_block(T) + "console.log(JSON.stringify(BUCKET));"
    b = run_node(js)
    assert f'<span id="bkThr">{b["thr"]}</span>' in T and f'<span id="bkK">{b["k"]}</span>' in T and f'<span id="bkCap">{b["cap"]}</span>' in T
