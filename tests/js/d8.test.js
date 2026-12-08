'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('./helpers');

/* ── watershed-runoff ───────────────────────────────────────── */
const ws = H.moduleText('watershed-runoff');
const w = H.load(['d8.js'], H.coreBlock(ws));

test('watershed DEM: at least 95% of cells reach the outlet (claim in the lesson)', () => {
  assert.ok(w.reachFraction() >= 0.95, `reach fraction ${w.reachFraction()}`);
});

test('watershed DEM: outlet is the lowest cell on the grid edge', () => {
  const N = w.N, dem = w.DEM;
  let best = Infinity;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++)
    if (r === 0 || c === 0 || r === N - 1 || c === N - 1) best = Math.min(best, dem[r][c]);
  assert.equal(dem[w.ROUTE.outlet.r][w.ROUTE.outlet.c], best);
});

test('the synthetic terrain has no pits and one outlet; filling still removes a pit dug into it (the old bug)', () => {
  const N = w.N, dirs = w.D8_DIRS;
  const pitsOf = (dem) => { let n = 0; for (let r = 1; r < N - 1; r++) for (let c = 1; c < N - 1; c++) if (!dirs.some(([a, b]) => dem[r + a][c + b] < dem[r][c])) n++; return n; };
  assert.equal(pitsOf(w.DEM), 0, 'the slope-area terrain is built without pits');
  const R = w.ROUTE, o = R.outlet.r * N + R.outlet.c;
  for (let i = 0; i < N * N; i++) if (i !== o) assert.ok(R.rec[i] >= 0, 'every non-outlet cell has a receiver');
  for (let i = 0; i < N * N; i++) assert.ok(Math.abs(R.filled[i] - w.DEM[(i / N) | 0][i % N]) < 1e-9, 'nothing to fill');
  const dug = w.DEM.map((row) => Array.from(row)); dug[10][10] -= 500; dug[20][7] -= 500;
  assert.ok(pitsOf(dug) >= 2, 'the test terrain must contain pits or this proves nothing');
  const R2 = w.d8Route(dug, w.CELL_M);
  for (let i = 0; i < N * N; i++) if (i !== R2.outlet.r * N + R2.outlet.c) assert.ok(R2.rec[i] >= 0);
});

test('no stream cell lies on the edge of the synthetic model, except the outlet', () => {
  const N = w.N, R = w.ROUTE, o = R.outlet.r * N + R.outlet.c;
  for (let i = 0; i < N * N; i++) {
    const r = (i / N) | 0, c = i % N;
    if (i !== o && (r === 0 || c === 0 || r === N - 1 || c === N - 1)) assert.ok(R.acc[i] < w.STREAM_MIN_CELLS, `edge cell (${r}, ${c}) carries ${R.acc[i]} cells`);
  }
});

test('the synthetic terrain drains as a branching network (not a single trunk)', () => {
  const N = w.N, R = w.ROUTE, T = w.STREAM_MIN_CELLS;
  const stream = (i) => R.acc[i] >= T;
  let heads = 0, junctions = 0;
  for (let i = 0; i < N * N; i++) {
    if (!stream(i)) continue;
    let ups = 0; for (let k = 0; k < N * N; k++) if (R.rec[k] === i && stream(k)) ups++;
    if (ups === 0) heads++; if (ups >= 2) junctions++;
  }
  assert.ok(heads >= 6 && junctions >= 5, `stream heads ${heads}, junctions ${junctions}`);
  /* slope falls as drainage area grows (the rule the terrain is built by) */
  const slope = (i) => { const d = R.rec[i]; const diag = ((i / N) | 0) !== ((d / N) | 0) && i % N !== d % N; return (R.filled[i] - R.filled[d]) / (w.CELL_M * (diag ? Math.SQRT2 : 1)); };
  const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length, hill = [], chan = [];
  for (let i = 0; i < N * N; i++) if (R.rec[i] >= 0) (R.acc[i] >= T ? chan : hill).push(slope(i));
  assert.ok(mean(chan) < mean(hill) / 2);
});

test('every flow step goes strictly downhill on the filled surface; paths are guarded', () => {
  const R = w.ROUTE;
  for (let i = 0; i < R.rec.length; i++) if (R.rec[i] >= 0) assert.ok(R.filled[i] > R.filled[R.rec[i]]);
  const p = w.d8Path(R.rec, 0, 3);
  assert.ok(p.length <= 4, 'step guard must bound the walk');
});

test('D8 uses drop / distance, not raw drop', () => {
  /* centre 10; E neighbour drops 3 at distance 1 (=3.0); SE neighbour drops 4 at distance √2 (=2.83) */
  const dem = [[20, 20, 20, 20], [20, 10, 7, 20], [20, 20, 6, 20], [0, 0, 0, 0]];
  const R = w.d8Route(dem, 1, { outlet: { r: 3, c: 0 } });
  assert.equal(R.rec[1 * 4 + 1], 1 * 4 + 2, 'raw drop would pick SE (4); drop/distance picks E');
});

test('stream network is derived from flow accumulation', () => {
  const R = w.ROUTE;
  const streams = R.acc.filter((a) => a >= w.STREAM_MIN_CELLS).length;
  assert.ok(streams > 0 && streams < R.acc.length / 2);
});

/* ── dem-to-twi ─────────────────────────────────────────────── */
const dm = H.moduleText('dem-to-twi');
const d = H.load(['d8.js'], H.coreBlock(dm));

/* independent brute-force steepest drop/distance neighbour */
function steepest(dem, r, c, cell) {
  let best = 0, to = null;
  for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
    if (!dr && !dc) continue;
    const nr = r + dr, nc = c + dc;
    if (nr < 0 || nc < 0 || nr > 4 || nc > 4) continue;
    const g = (dem[r][c] - dem[nr][nc]) / (cell * (dr && dc ? Math.SQRT2 : 1));
    if (g > best) { best = g; to = [nr, nc]; }
  }
  return to;
}

test('dem-to-twi: FLOW_TO is computed from the DEM, equal to an independent brute force', () => {
  for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) {
    if (r === 4 && c === 2) { assert.equal(d.FLOW_TO[r][c], null); continue; }
    assert.deepEqual(Array.from(d.FLOW_TO[r][c]), steepest(d.DEM_EL, r, c, 10), `cell ${r},${c}`);
  }
});

test('dem-to-twi: the four cells the old hand-typed table got wrong now follow drop/distance', () => {
  const old = { '0,1': [1, 2], '0,2': [1, 3], '0,4': [1, 3], '1,3': [2, 2] };
  for (const k of Object.keys(old)) {
    const [r, c] = k.split(',').map(Number);
    assert.notDeepEqual(Array.from(d.FLOW_TO[r][c]), old[k], `cell ${k}`);
  }
});

test('dem-to-twi: the source holds no hand-typed FLOW_TO literal', () => {
  assert.ok(!/FLOW_TO\s*=\s*\[\s*\[\s*\[/.test(dm));
});

test('dem-to-twi: TWI = ln(a / tan beta) with a = accumulation * cell, slope floor applied', () => {
  const R = d.ROUTE;
  for (let i = 0; i < 25; i++)
    assert.ok(Math.abs(R.twi[i] - Math.log(R.acc[i] * 10 / Math.max(R.tanBeta[i], 0.001))) < 1e-12);
  assert.ok(R.tanBeta.every((t) => t >= 0.001));
});
