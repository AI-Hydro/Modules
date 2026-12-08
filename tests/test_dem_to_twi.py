"""dem-to-twi: directions and TWI are computed, the python cell reproduces the JS pipeline, text numbers match."""
import json
import math
import re
import sys

import pytest

from helpers import SHARED, core_block, module_text, run_node, run_python, shared_js, static_cell_sources, json_blob

T = module_text("dem-to-twi")
sys.path.insert(0, str(SHARED))
from d8 import d8_route  # noqa: E402


def _js():
    js = shared_js("d8.js") + core_block(T) + """
console.log(JSON.stringify({flow:FLOW_TO,twi:ROUTE.twi,acc:ROUTE.acc,T1:T1,T2:T2,hill:SYNTH_TWI,dem:HILL_DEM,third:THIRD,
  hillAll:HILL.twi,hillTan:HILL.tanBeta,hillOut:HILL.outlet,cls:SYNTH_TWI.map(function(v){return relClass(v).t;}),ve:verticalExaggeration(),
  point:buildPointTwiSource(120,8)}));"""
    return run_node(js)


def _surface():
    """A separate copy of the slope-area construction written in the section 6 cell (same seed, same rounding)."""
    n, KS, THETA, OUT, state = 32, 0.45, 0.45, (31, 16), [11]
    def rnd():
        state[0] = (state[0] * 1664525 + 1013904223) % 4294967296
        return state[0] / 4294967296
    r6 = lambda v: math.floor(v * 1e6 + 0.5) / 1e6
    dem = [[r6(math.sqrt((c - OUT[1]) ** 2 + (OUT[0] - r) ** 2) * 2 + rnd() * 6) for c in range(n)] for r in range(n)]
    steep = [0.4 + 1.2 * rnd() for _ in range(n * n)]
    for it in range(12):
        R = d8_route(dem, 30.0, outlet=OUT)
        zz = [0.0] * (n * n)
        for k in sorted(range(n * n), key=lambda i: R["filled"][i]):
            d = R["rec"][k]
            if d >= 0:
                diag = (k // n != d // n) and (k % n != d % n)
                zz[k] = r6(zz[d] + (math.sqrt(2) if diag else 1.0) * 30.0 * KS * steep[k] * R["acc"][k] ** -THETA)
        dem = [[r6(zz[r * n + c] + (8.0 if it < 11 and R["rec"][r * n + c] >= 0 and (r in (0, n - 1) or c in (0, n - 1)) else 0.0))
                for c in range(n)] for r in range(n)]
    return dem


def _stats():
    """Every number the page quotes about the catchment, from the copy above and the shared D8 (outlets left out)."""
    dem, n = _surface(), 32
    coarse = [[(dem[2*r][2*c] + dem[2*r+1][2*c] + dem[2*r][2*c+1] + dem[2*r+1][2*c+1]) / 4 for c in range(n // 2)] for r in range(n // 2)]
    a, b = d8_route(dem, 30.0), d8_route(coarse, 60.0)
    def land(R):
        o = R["outlet"][0] * R["C"] + R["outlet"][1]
        return [i for i in range(R["R"] * R["C"]) if i != o]
    la, lb = land(a), land(b)
    mean = lambda v: sum(v) / len(v)
    med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2
    s = sorted(a["twi"][i] for i in la)
    hol = [i for i in lb if b["tan_beta"][i] <= 1e-3]
    return dict(dem=dem, a=a, b=b, la=la, lb=lb, s=s, e30=mean(s), e60=mean([b["twi"][i] for i in lb]),
                e60_no_hollows=mean([b["twi"][i] for i in lb if i not in hol]), hollows=hol,
                slope_term=mean([-math.log(b["tan_beta"][i]) for i in lb]) - mean([-math.log(a["tan_beta"][i]) for i in la]),
                count_term=mean([math.log(b["acc"][i]) for i in lb]) - mean([math.log(a["acc"][i]) for i in la]),
                s30=math.degrees(math.atan(med([a["tan_beta"][i] for i in la]))), s60=math.degrees(math.atan(med([b["tan_beta"][i] for i in lb]))))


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
    out = run_python(static_cell_sources(T)["twi-grid"] + "\nimport json\nprint('DEM=' + json.dumps(dem))\n")
    m30 = float(re.search(r"Mean TWI at 30 m : ([0-9.]+)", out).group(1))
    m60 = float(re.search(r"Mean TWI at 60 m : ([0-9.]+)", out).group(1))
    t1, t2 = map(float, re.search(r"Terciles of the 30 m grid: ([0-9.]+) \| ([0-9.]+)", out).groups())
    assert len(j["hill"]) == 1023                                         # the outlet is left out
    assert m30 == pytest.approx(sum(j["hill"]) / 1023, abs=5e-4)
    assert t1 == pytest.approx(j["T1"], abs=6e-3) and t2 == pytest.approx(j["T2"], abs=6e-3)
    # the page (JavaScript), the cell and a separate copy of the construction build the same surface, cell by cell
    st = _stats()
    cell_dem = json.loads(re.search(r"DEM=(.*)", out).group(1))
    flat = lambda g: [v for row in g for v in row]
    assert max(abs(x - y) for x, y in zip(flat(j["dem"]), flat(cell_dem))) < 1e-9
    assert max(abs(x - y) for x, y in zip(flat(j["dem"]), flat(st["dem"]))) < 1e-9
    assert max(abs(x - y) for x, y in zip(sorted(j["hill"]), st["s"])) < 1e-9
    from helpers import quiz_item
    q3 = quiz_item("dem-to-twi", "q3")                       # computed in the page from the same pipeline
    assert f"{st['e30']:.2f} at 30 m and {st['e60']:.2f} at 60 m" in q3["prompt"]
    assert f"{abs(st['e60'] - st['e30']):.2f}" in q3["options"][2]
    assert m30 == pytest.approx(st["e30"], abs=5e-4) and m60 == pytest.approx(st["e60"], abs=5e-4)
    assert int(re.search(r"(\d+) cells left flat take the slope floor", out).group(1)) == len(st["hollows"])


def test_no_plateau_thirds_by_rank_and_the_outlet_is_left_out():
    """The hillslopes are not one slope; the classes are equal thirds whatever the rounding; the floor sets no statistic."""
    j, st = _js(), _stats()
    s = st["s"]
    assert len(set(round(v, 9) for v in s)) == len(s) == 1023            # no two cells share a TWI
    assert max(s.count(v) for v in set(s)) == 1
    # each boundary lies strictly between two neighbouring cells, so class membership cannot depend on rounding
    assert s[340] + 1e-6 < j["T1"] < s[341] - 1e-6 and s[681] + 1e-6 < j["T2"] < s[682] - 1e-6
    assert j["third"] == 341
    assert sorted(j["cls"].count(c) for c in set(j["cls"])) == [341, 341, 341]
    # the outlet is the only 30 m cell on the slope floor, and it is in no statistic
    o = j["hillOut"]["r"] * 32 + j["hillOut"]["c"]
    assert [i for i, v in enumerate(j["hillTan"]) if v <= 1e-3] == [o] == [31 * 32 + 16]
    assert j["hillAll"][o] > max(j["hill"]) and j["hillAll"][o] not in j["hill"]
    out = (SHARED.parent / "modules/dem-to-twi/static/twi-grid.txt").read_text()
    assert f"TWI {s[0]:.2f} to {s[-1]:.2f}" in out and f"Wettest cell: TWI {s[-1]:.2f} at" in out
    wet = max(st["la"], key=lambda i: st["a"]["twi"][i])
    assert f"({wet // 32}, {wet % 32}), with {st['a']['acc'][wet]} cells draining through it" in out
    assert "(341 cells in each third" in out and "(1023 cells)" in out
    assert f"{math.log(30720000):.2f}" not in out and "30720000" not in out      # the old floor artefact
    # figure description
    alt = json.load(open(SHARED.parent / "modules/dem-to-twi/static/alt.json"))["twi-grid"]
    assert f"{sum(1 for v in s if v < 4.5)} of the other 1,023 cells lie below 4.5" in alt
    assert f"toward {s[-1]:.0f}" in alt and f"mean of {st['e30']:.2f}" in alt


def test_resolution_note_and_exaggeration_are_computed():
    j, st = _js(), _stats()
    rise = st["e60"] - st["e30"]
    assert f"raises the mean TWI by {rise:.2f}" in T
    assert f"ln 2 ≈ {math.log(2):.2f}" in T and f"adds about {st['slope_term']:.2f} more" in T
    assert rise == pytest.approx(math.log(2) + st["slope_term"] + st["count_term"], abs=1e-9) and abs(st["count_term"]) < 0.05
    assert f"median slope {st['s30']:.0f}° at 30 m, {st['s60']:.0f}° at 60 m" in T
    assert f"lifts the 60 m mean by {st['e60'] - st['e60_no_hollows']:.2f}" in T
    # the 60 m cells on the slope floor, and how many of them depression filling raised (hollows made by the averaging)
    b, n2 = st["b"], 16
    coarse = [[sum(st["dem"][2*r + i][2*c + k] for i in (0, 1) for k in (0, 1)) / 4 for c in range(n2)] for r in range(n2)]
    raised = sum(1 for i in st["hollows"] if b["filled"][i] - coarse[i // n2][i % n2] > 1e-3)
    assert f"averaging leaves {len(st['hollows'])} cells flat ({raised} of them in hollows that depression filling levels)" in T
    # vertical exaggeration of the 3-D view: scene rise over scene span against relief over ground extent
    flat = [v for row in st["dem"] for v in row]
    assert j["ve"] == pytest.approx((2.5 / (max(flat) - min(flat))) / (10 / (31 * 30)), rel=1e-12)
    assert "SCENE_SPAN = 10, SCENE_RISE = 2.5" in T and 'id="dem3dVE"' in T
    assert "Flint, J.J. (1974)" in T and "10.1029/WR010i005p00969" in T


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
