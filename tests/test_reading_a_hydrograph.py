"""reading-a-hydrograph: SCS-CN demo is non-degenerate and its numbers match the formula; §6 uses real data."""
import json
import re

import pytest

from helpers import SHARED, core_block, json_blob, module_text, run_node, run_python, shared_js

T = module_text("reading-a-hydrograph")


def q(P, CN=75):
    S = 25400 / CN - 254
    Ia = 0.2 * S
    return 0 if P <= Ia else (P - Ia) ** 2 / (P - Ia + S)


def test_scs_numbers_in_text_match_formula():
    S = 25400 / 75 - 254
    assert f"{S:.1f}" in T and f"{0.2 * S:.1f}" in T
    from helpers import quiz_item
    q3 = quiz_item("reading-a-hydrograph", "q3")   # prompt and explanation are computed in the page
    assert f"{q(25):.2f} mm" in q3["prompt"] and f"{q(50):.2f} mm" in q3["prompt"]
    assert q(25) > 0 and q(50) > 0
    assert f"{q(50) / q(25):.0f}-fold" in q3["explain"]
    assert round(q(50) / q(25)) == 13
    assert q3["expected"] == 2                    # runoff more than doubles when rainfall doubles


def test_formula_typo_and_wrong_quiz_are_gone():
    assert "P · (P − Ia)² / (P − Ia + S)" not in T
    assert "already-wet" not in T
    assert "saturated soil at work" not in T
    assert "published Lyne–Hollick default" not in T
    assert "Small storm (10 mm)" not in T


def test_python_cells_run_for_each_real_gauge_and_bfi_matches_js():
    blob = json_blob(T, "camels-wy")["gauges"]
    assert set(blob) == {"14305500", "01031500", "02472000"}
    js = shared_js("lyne_hollick.js") + "\nvar PY_LH=%s;\n" % json.dumps((SHARED / "lyne_hollick.py").read_text().rstrip("\n")) + \
        core_block(T, "CORE2") + """
var G=%s, out={};
for (var k in G){var g=G[k];var qm=g.q_cfs.map(function(v){return v*0.028316846592;});
  out[k]={src:buildPySource(g),bfi:baseflowIndex(qm,lyneHollick(qm,0.925))};}
console.log(JSON.stringify(out));""" % json.dumps(blob)
    out = run_node(js)
    for gid, o in out.items():
        res = run_python(o["src"])
        bfi = float(re.search(r"BFI \(LH\)\s+: ([0-9.]+)", res).group(1))
        assert bfi == pytest.approx(o["bfi"], abs=5e-4), gid
        assert "observed" in res and "CAMELS" in res
        g = blob[gid]
        assert g["n"] == 365 and len(g["prcp_mm_day"]) == 365
        # runoff ratio printed from the data
        qmm = sum(g["q_cfs"]) * 0.028316846592 * 86400 / (g["area_km2"] * 1e6) * 1000
        pm = sum(g["prcp_mm_day"])
        assert f"Total P      : {pm:.0f} mm   Total Q: {qmm:.0f} mm" in res


def test_gauge_labels_corrected():
    for ok in ["Siletz River at Siletz, OR", "Piscataquis River near Dover-Foxcroft, ME", "Leaf River near Collins, MS"]:
        assert ok in T
    for bad in ["Cascades", "Medford", "Mississippi)", "real-shape", "synthesises a year", "rng.gamma"]:
        assert bad not in T, bad


def test_bfi_explorer_uses_shared_filter_and_quiz_direction_holds():
    assert "lyneHollickProper" not in T
    js = shared_js("lyne_hollick.js") + core_block(T) + \
        "var b=function(a){return baseflowIndex(EVENT_Q,lyneHollick(EVENT_Q,a));};console.log(JSON.stringify([b(0.925),b(0.985)]));"
    a, b = run_node(js)
    assert b < a


def test_wording_and_stored_figure_rules():
    # the lesson speaks to a student: no tool names, no repository file names, no over-claim about the peak
    for gone in ["fetch_streamflow_data", "extract_hydrological_signatures", "CITATIONS.verified.md", "preview kernel",
                 "the peak is everything", "Damped = large / forested / dry"]:
        assert gone not in T, gone
    assert "inflection point of the recession" in T and "a choice, not a measurement" in T
    assert "Source file  :" not in T and "(sha256 " not in T          # provenance sits in "Data details", not in the cell's printout
    assert 'class="data-details"' in T and 'id="realSummary"' in T
    # no cause is asserted for the gap to the CAMELS baseflow index: one water year cannot test it
    for gone in ["The two differ because", "differs: period and implementation", "the rain that fell on that basin", "data/PROVENANCE.json"]:
        assert gone not in T, gone
    assert "can both move the index" in T and "One possible reason, not tested here" in T and "Daymet's estimate" in T
    # the stored figure is not cut by the preview's 320 px output cap
    assert ".aihydro-cell .aihydro-output:has(.aihydro-static-figure) { max-height:none; }" in T


def test_section6_summary_agrees_with_the_python_cell():
    """The themed chart's summary (JavaScript) and the cell's printout (Python) are computed separately from the same record."""
    blob = json_blob(T, "camels-wy")["gauges"]
    js = shared_js("lyne_hollick.js") + "\nvar PY_LH=%s;\n" % json.dumps((SHARED / "lyne_hollick.py").read_text().rstrip("\n")) + \
        core_block(T, "CORE2") + """
var G=%s, out={};
for (var k in G){var R=realYear(G[k]);
  out[k]={src:buildPySource(G[k]),meanQ:R.meanQ,meanQmm:R.meanQmm,peakQ:R.peakQ,peakQmm:R.peakQmm,peakDate:R.dateText(R.iPeak),
          totalP:R.totalP,totalQ:R.totalQ,ratio:R.ratio,bfi:R.bfi,months:R.months.map(function(m){return m.label;}),wy:R.waterYear};}
console.log(JSON.stringify(out));""" % json.dumps(blob)
    out = run_node(js)
    import datetime as dt
    for gid, o in out.items():
        res = run_python(o["src"])
        m = re.search(r"Mean Q       : ([0-9.]+) m3/s  \(([0-9.]+) mm/day", res)
        assert float(m.group(1)) == pytest.approx(o["meanQ"], abs=6e-4) and float(m.group(2)) == pytest.approx(o["meanQmm"], abs=6e-4)
        m = re.search(r"Peak Q       : ([0-9.]+) m3/s  \(([0-9.]+) mm/day\) on (\d{4})-(\d{2})-(\d{2})", res)
        assert float(m.group(1)) == pytest.approx(o["peakQ"], abs=6e-3) and float(m.group(2)) == pytest.approx(o["peakQmm"], abs=6e-3)
        d = dt.date(int(m.group(3)), int(m.group(4)), int(m.group(5)))
        assert o["peakDate"] == f"{d.day} {d.strftime('%b')} {d.year}"
        m = re.search(r"Total P      : (\d+) mm   Total Q: (\d+) mm   Q/P = ([0-9.]+)", res)
        assert int(m.group(1)) == round(o["totalP"]) and int(m.group(2)) == round(o["totalQ"])
        assert float(m.group(3)) == pytest.approx(o["ratio"], abs=6e-4)
        assert o["months"] == ["Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"] and o["wy"] == 1997


def test_no_stored_matplotlib_figure_in_section6():
    """Owner decision 2026-12-08: the themed chart is the only figure before Run; the cell still plots when run."""
    from helpers import ROOT
    sdir = ROOT / "modules" / "reading-a-hydrograph" / "static"
    assert not (sdir / "hydrograph-camels.png").exists()
    block = T[T.index("@@BEGIN static:hydrograph-camels@@"):T.index("@@END static:hydrograph-camels@@")]
    assert "<img" not in block and "Run the cell to draw this chart" in block and "BFI (LH)" in block
    assert 'data-aihydro-cell-id="hydrograph-camels" data-language="python" data-static-figure="none"' in T
    assert "ax_q.plot(days, Q_MM" in T and 'id="realSvg"' in T      # the cell keeps its plotting code; the themed chart is in the page
