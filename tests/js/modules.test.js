'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('./helpers');

/* ── water-cycle bathtub: mass conservation ─────────────────── */
test('water-cycle bucket conserves mass for every step and over long runs', () => {
  const ctx = H.load([], H.coreBlock(H.moduleText('water-cycle-in-motion')));
  let S = 45, maxErr = 0, sumP = 0, sumET = 0, sumR = 0;
  const seq = [0, 3, 10, 10, 10, 0.5, 7, 2, 0, 10, 10, 10, 10, 0];
  for (let k = 0; k < 2000; k++) {
    const P = seq[k % seq.length], dt = 0.05;
    const s = ctx.stepBucket(S, P, 2.0, dt);
    maxErr = Math.max(maxErr, Math.abs((S + (P - s.ET - s.R) * dt) - s.S));
    assert.ok(s.S >= -1e-12 && s.S <= ctx.BUCKET.cap + 1e-12);
    sumP += P * dt; sumET += s.ET * dt; sumR += s.R * dt; S = s.S;
  }
  assert.ok(maxErr < 1e-10, `per-step balance error ${maxErr}`);
  assert.ok(Math.abs(45 + sumP - sumET - sumR - S) < 1e-8, 'closure over the whole run');
});

/* ── reading-a-hydrograph: SCS curve number + volume conservation ─ */
const rd = H.moduleText('reading-a-hydrograph');
const r = H.load(['lyne_hollick.js'], H.coreBlock(rd));

test('reading: SCS-CN Q(P) matches (P-Ia)^2/(P+0.8S) and is zero below Ia', () => {
  const S = 25400 / 75 - 254, Ia = 0.2 * S;
  for (const P of [5, Ia, 25, 50, 100]) {
    const want = P <= Ia ? 0 : (P - Ia) ** 2 / (P + 0.8 * S);
    assert.ok(Math.abs(r.STORM.runoff(P) - want) < 1e-12, `P=${P}`);
  }
});

test('reading: both demo storms (25 mm and 50 mm) produce runoff; ratio is only formed then', () => {
  const a = r.STORM.stats(r.STORM.P_SMALL), b = r.STORM.stats(r.STORM.P_SMALL * 2);
  assert.ok(a.runoff_mm > 0 && b.runoff_mm > 0 && a.peakQuick > 0 && b.peakQuick > 0);
  for (let m = 1; m <= 4; m += 0.1) assert.ok(r.STORM.stats(r.STORM.P_SMALL * m).runoff_mm > 0);
});

test('reading: routed quickflow volume equals runoff depth x area', () => {
  for (const P of [25, 37.5, 50, 100]) {
    const s = r.STORM.stats(P);
    const want = s.runoff_mm / 1000 * r.STORM.A_KM2 * 1e6;
    assert.ok(Math.abs(s.volume_m3 - want) / want < 1e-9, `P=${P}`);
  }
});

test('reading: the straight-line baseflow never exceeds the hydrograph and ends at the recession inflection', () => {
  const Q = r.EVENT_Q, sep = r.straightLineBaseflow(Q, 4);
  assert.equal(sep.base.length, Q.length);
  for (let i = 0; i < Q.length; i++) assert.ok(sep.base[i] <= Q[i] + 1e-12, `baseflow above flow at hour ${i}`);
  assert.ok(sep.start < sep.peak && sep.peak < sep.infl && sep.infl < Q.length - 1);
  /* the inflection: concave down just before it, concave up at it */
  const d2 = (i) => Q[i + 1] - 2 * Q[i] + Q[i - 1];
  assert.ok(d2(sep.infl) > 0 && d2(sep.infl - 1) <= 0);
  /* outside start..infl all flow is baseflow; inside there is quickflow */
  for (let i = 0; i <= sep.start; i++) assert.equal(sep.base[i], Q[i]);
  for (let i = sep.infl; i < Q.length; i++) assert.equal(sep.base[i], Q[i]);
  assert.ok(Q[sep.peak] - sep.base[sep.peak] > 0.5);
});

test('reading: the synthetic responses end smoothly (no cut-off corner in the recession)', () => {
  const rise = (q) => Math.max(...q) - q[0];
  const maxStep = (q, from) => { let m = 0; for (let i = from; i < q.length; i++) m = Math.max(m, Math.abs(q[i] - q[i - 1])); return m; };
  const Q = r.EVENT_Q;
  assert.ok(Q[Q.length - 1] - Q[0] < 0.01 * rise(Q));                 /* back to the starting flow by the end */
  assert.ok(maxStep(Q, Q.length - 36) < 0.03 * rise(Q));             /* no jump in the last 36 hours */
  const h = r.STORM.hydrograph(r.STORM.P_SMALL * 2);
  assert.ok(h[h.length - 1] - h[0] < 0.01 * rise(h));
  assert.ok(maxStep(h, h.length - 24) < 0.03 * rise(h));
});

test('reading: axis ticks are round, evenly spaced and start at zero', () => {
  for (const [max, k] of [[8.77, 5], [10, 2], [4.71, 3], [2.39, 3], [27.9, 6], [43, 3], [0.7, 4], [123, 5]]) {
    const ax = r.niceAxis(max, k);
    assert.equal(ax.ticks[0], 0);
    assert.ok(ax.max >= max && ax.ticks.length - 1 <= k, `max=${max}`);
    const lead = ax.step / Math.pow(10, Math.floor(Math.log10(ax.step) + 1e-9));
    assert.ok([1, 2, 5].some((m) => Math.abs(lead - m) < 1e-9), `step ${ax.step}`);
    ax.ticks.forEach((t, i) => assert.ok(Math.abs(t - i * ax.step) < 1e-9));
  }
  assert.equal(JSON.stringify(r.niceAxis(8.77, 5).ticks), '[0,2,4,6,8,10]');
});

test('reading: the rain of the synthetic event is on the time axis in mm/h and precedes the peak', () => {
  const hours = r.RAIN_MM_H.map((v, i) => (v > 0 ? i : -1)).filter((i) => i >= 0);
  assert.equal(JSON.stringify(hours), '[4,5,6,7]');
  const sep = r.straightLineBaseflow(r.EVENT_Q, 4);
  assert.ok(sep.peak > hours[hours.length - 1]);
  assert.ok(r.EVENT_Q[sep.peak] > 3 * r.EVENT_Q[0]);                  /* a storm peak several times the pre-event flow */
});

test('reading: the 96-hour BFI falls as alpha rises (quiz Q2)', () => {
  const bfi = (a) => r.baseflowIndex(r.EVENT_Q, r.lyneHollick(r.EVENT_Q, a));
  assert.ok(bfi(0.985) < bfi(0.925));
});

/* ── real-streamflow-data ───────────────────────────────────── */
const rs = H.moduleText('real-streamflow-data');
const rsc = H.load([], H.coreBlock(rs));

test('real-streamflow: custom gauge ids are validated before use', () => {
  for (const ok of ['01013500', '123456789012345']) assert.ok(rsc.validSite(ok));
  for (const bad of ['', 'abc', '0101350', '01013500; import os', '1234567890123456', "01013500'"])
    assert.ok(!rsc.validSite(bad), bad);
});

test('real-streamflow: there is no synthetic-data branch in the generated cells', () => {
  const g = H.blob(rs, 'camels-5yr').gauges['01013500'];
  const src = rsc.buildSnapshotSource(g, '2026-11-17') + rsc.buildNwisSource('01013500');
  for (const banned of ['default_rng', 'synthetic fallback', 'rng.', 'np.random'])
    assert.ok(!src.includes(banned), banned);
});
