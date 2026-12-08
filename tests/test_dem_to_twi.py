"""dem-to-twi: directions and TWI are computed, the python cell reproduces the JS pipeline, text numbers match."""
import json
import re
import sys

import pytest

from helpers import SHARED, core_block, module_text, run_node, run_python, shared_js, static_cell_sources, json_blob

T = module_text("dem-to-twi")
sys.path.insert(0, str(SHARED))
from d8 import d8_route  # noqa: E402


def _js():
    js = shared_js("d8.js") + core_block(T) + """
console.log(JSON.stringify({flow:FLOW_TO,twi:ROUTE.twi,acc:ROUTE.acc,T1:T1,T2:T2,hill:SYNTH_TWI,demsum:HILL_DEM.reduce(function(a,r){return a+r.reduce(function(x,y){return x+y;},0);},0),
  point:buildPointTwiSource(120,8)}));"""
    return run_node(js)


def test_flow_directions_are_computed_from_the_dem():
    dem = [[92, 90, 88, 86, 85], [85, 82, 79, 78, 79], [78, 75, 72, 73, 76], [74, 71, 68, 70, 72], [72, 69, 66, 68, 71]]
    r = d8_route(dem, 10.0)
    flow = _js()["flow"]
    for rr in range(5):
        for cc in range(5):
            k = r["rec"][rr * 5 + cc]
            assert flow[rr][cc] == (None if k < 0 else [k // 5, k % 5])


def test_python_cell_reproduces_js_means_and_terciles():
    j = _js()
    out = run_python(static_cell_sources(T)["twi-grid"])
    m30 = float(re.search(r"Mean TWI at 30 m : ([0-9.]+)", out).group(1))
    m60 = float(re.search(r"Mean TWI at 60 m : ([0-9.]+)", out).group(1))
    t1, t2 = map(float, re.search(r"Terciles of the 30 m grid: ([0-9.]+) \| ([0-9.]+)", out).groups())
    assert m30 == pytest.approx(sum(j["hill"]) / 1024, abs=5e-4)
    assert t1 == pytest.approx(j["T1"], abs=6e-3) and t2 == pytest.approx(j["T2"], abs=6e-3)
    # quiz Q3 quotes these numbers (difference taken from the unrounded means)
    import math
    # an independent copy of the slope-area construction written in the cell
    n, KS, THETA, OUT, state = 32, 0.45, 0.45, (31, 16), [11]
    def rnd():
        state[0] = (state[0] * 1664525 + 1013904223) % 4294967296
        return state[0] / 4294967296
    r6 = lambda v: math.floor(v * 1e6 + 0.5) / 1e6
    dem = [[r6(math.sqrt((c - OUT[1]) ** 2 + (OUT[0] - r) ** 2) * 2 + rnd() * 6) for c in range(n)] for r in range(n)]
    for it in range(12):
        R = d8_route(dem, 30.0, outlet=OUT)
        zz = [0.0] * (n * n)
        for k in sorted(range(n * n), key=lambda i: R["filled"][i]):
            d = R["rec"][k]
            if d >= 0:
                diag = (k // n != d // n) and (k % n != d % n)
                zz[k] = r6(zz[d] + (math.sqrt(2) if diag else 1.0) * 30.0 * KS * R["acc"][k] ** -THETA)
        dem = [[r6(zz[r * n + c] + (8.0 if it < 11 and R["rec"][r * n + c] >= 0 and (r in (0, n - 1) or c in (0, n - 1)) else 0.0))
                for c in range(n)] for r in range(n)]
    assert j["demsum"] == pytest.approx(sum(map(sum, dem)), abs=1e-6)      # the page (JavaScript) builds the same surface
    coarse = [[(dem[2*r][2*c] + dem[2*r+1][2*c] + dem[2*r][2*c+1] + dem[2*r+1][2*c+1]) / 4 for c in range(n // 2)] for r in range(n // 2)]
    e30 = sum(d8_route(dem, 30.0)["twi"]) / 1024
    e60 = sum(d8_route(coarse, 60.0)["twi"]) / 256
    from helpers import quiz_item
    q3 = quiz_item("dem-to-twi", "q3")                       # computed in the page from the same pipeline
    assert f"{e30:.2f} at 30 m and {e60:.2f} at 60 m" in q3["prompt"]
    assert f"{abs(e60 - e30):.2f}" in q3["options"][2]
    assert m60 == pytest.approx(e60, abs=5e-4)


def test_point_cell_runs_and_states_floor():
    out = run_python(_js()["point"])
    assert "TWI      →" in out and "Floor effect" in out
    assert "TAN_FLOOR = 0.001" in _js()["point"]


def test_numbers_quoted_in_text_match_computation():
    j = _js()
    assert f"{j['twi'][22]:.2f}" in T                           # outlet TWI 12.43
    assert f"TWI 2.65 and 2.81" in T and f"{j['twi'][0]:.2f}" == "2.65" and f"{j['twi'][4]:.2f}" == "2.81"
    import math
    assert f"{math.log(100 / 1e-3):.1f}" in T and f"{math.log(100 / 1e-6):.1f}" in T
    assert j["acc"][22] == 25
    from helpers import quiz_item
    q2 = quiz_item("dem-to-twi", "q2")
    assert "6.25" in q2["explain"] and f"{math.log(6.25):.2f}" in q2["explain"]


def test_marker_is_the_camels_outlet_and_catchment_map_has_no_fake_overlay():
    meta = json.load(open(SHARED.parent / "modules/dem-to-twi/data/camels_gauges.json"))["01031500"]
    assert meta["lat"] == 45.17501 and meta["lon"] == -69.3147
    assert 'data-marker-lat="45.17501"' in T and 'data-marker-lng="-69.3147"' in T
    assert "Medford" not in T
    assert "makeTwiCanvas" not in T and "imageOverlay" not in T


def test_no_unsourced_thresholds_or_claims():
    for stale in ["5 – 8", "8 – 11", "&lt; 5", "mean TWI ≈ 8", "1–2 units", "≈ 40,000", "default to <code>method", "pysheds"]:
        assert stale not in T, stale
    assert "relative" in T.lower()


def test_polygon_boundary_ends_at_the_gauge_vertex():
    m = re.search(r'<script type="application/geo\+json">\s*(\{.*?\})\s*</script>', T, re.S)
    coords = json.loads(m.group(1))["geometry"]["coordinates"][0]
    lon, lat = -69.3147, 45.17501
    assert min(abs(x - lon) + abs(y - lat) for x, y in coords) < 0.001


def test_forward_claims_match_what_the_capstone_does():
    """The capstone runs the same steps in a Python cell on its own 24x24 SYNTHETIC hillslope; it has no 3-D scene."""
    cap = module_text("capstone-basin-story")
    assert "scene3d" not in cap and "data-aihydro-scene3d" not in cap
    assert "SYNTHETIC" in cap and "24×24" in cap
    assert "scene3d</code> for the TWI heatmap" not in T                      # old, false claim
    assert "This view shows elevation only; it is not a TWI map." in T
    assert "does not use the 3-D view" in T and "different synthetic hillslope (24×24 cells)" in T
    assert "run this same pipeline on a synthetic hillslope" not in T
    course = json.load(open(SHARED.parent / "courses/intro-to-hydrology/course.json"))
    order = [m["id"] for m in course["modules"]]
    assert order.index("dem-to-twi") == 8 and order.index("capstone-basin-story") == 9   # Module 9 -> Module 10
    assert "Module 10 Capstone" in T


def test_bridge_wait_is_the_shared_helper_and_the_only_poll():
    """No private timers: whenReady is the inlined shared/ready.js, and the 3-D scene is requested once."""
    assert shared_js("ready.js").strip() in T
    assert len(re.findall(r"\bsetInterval\(", T)) == 1                         # the one inside the shared helper
    assert "setTimeout(" not in T
    assert T.count("window.aihydro.scene3d(") == 1
