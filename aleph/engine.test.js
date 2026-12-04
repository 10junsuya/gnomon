/* 분석 엔진 시험. 인터넷 없이 돌아요:  node aleph/engine.test.js */
const E = require("./engine.js");
const assert = require("assert");
const near = (a, b, e) => assert(Math.abs(a - b) < (e || 1e-9), `${a} != ${b}`);
let n = 0; const test = (name, fn) => { fn(); n++; console.log("통과:", name); };

/* 가짜 회사: 8분기. 값은 손으로 검산할 수 있게 단순하게 */
function fake(o) {
  o = o || {};
  const labels = ["2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4"];
  const Q = {co: {X: {cur: "USD", name: "가짜", q: labels.map((l, i) => [l, i < 4 ? 100 : 125, i < 4 ? 20 : 30, i < 4 ? 10 : 20, 0])}}};
  const cols = ["cogs", "gp", "sga", "ga", "sm", "rnd", "da", "tax", "cfo", "capex", "assets", "ca", "cash", "ar", "inv", "ppe", "liab", "cl", "ltd", "eq"];
  const row = (i) => { const y = i < 4;
    const v = {cogs: y ? 60 : 70, gp: null, sga: y ? 10 : 12.5, ga: null, sm: null, rnd: y ? 5 : 5, da: y ? 4 : 5, tax: 2, cfo: y ? 12 : 15, capex: 5,
      assets: y ? 800 : 1000, ca: y ? 300 : 400, cash: 100, ar: y ? 80 : 150, inv: y ? 60 : 70, ppe: y ? 200 : 250, liab: null, cl: y ? 150 : 160, ltd: y ? 200 : 200, eq: y ? 400 : 500};
    return cols.map((k) => (k in (o.drop || {}) ? null : v[k])); };
  const F = {cols, co: {X: {cur: "USD", q: labels.map((l, i) => [l].concat(row(i), [0]))}}};
  return E.load(Q, F);
}

test("네 분기 합과 1년 전 대비", () => {
  const d = fake(), s = E.snapshot(d.X);
  assert.equal(s.label, "2025Q4"); assert.equal(s.prev, "2024Q4");
  assert.equal(s.base.rev, 500); assert.equal(s.prevBase.rev, 400);
  near(s.m.g_rev, 0.25); near(s.m.gm, (500 - 280) / 500); near(s.m.opm, 120 / 500);
  near(s.m.sga_r, 50 / 500); near(s.m.dso, 150 / 500 * 365); near(s.m.dio, 70 / 280 * 365);
  near(s.m.cfo_ni, 60 / 80); near(s.m.liab_a, 0.5);                 // 부채 = 자산 − 자본 = 500
  near(s.m.ar_gap, (150 / 80 - 1) - 0.25);
});

test("중간에 분기가 빠지면 합을 내지 않아요", () => {
  const d = fake(); delete d.X.q["2025Q2"]; d.X.labels = Object.keys(d.X.q).sort();
  const s = E.snapshot(d.X);
  assert.equal(s.base.rev, null); assert.equal(s.m.opm, null);
  assert.equal(s.base.assets, 1000);                                 // 잔액은 그 분기 값이라 그대로
});

test("없는 항목으로는 계산하지 않아요", () => {
  const s = E.snapshot(fake({drop: {inv: 1, cfo: 1}}).X);
  assert.equal(s.m.dio, null); assert.equal(s.m.cfo_ni, null); assert.equal(s.m.fcf_r, null);
  assert(s.m.gm !== null);
});

test("수익률 쪼개기: 세 요소를 곱하면 자기자본이익률", () => {
  const s = E.snapshot(fake().X), du = E.dupont(s);
  near(du.npm, 80 / 500); near(du.at, 500 / 900); near(du.lev, 900 / 450);
  near(du.roe, 80 / 450); near(du.check, du.roe);
});

test("베니시 점수: 손으로 계산한 값과 같아요", () => {
  const b = E.beneish(fake().X), r = b.ratios;
  near(r.DSRI, (150 / 500) / (80 / 400)); near(r.GMI, (160 / 400) / (220 / 500));
  near(r.AQI, (1 - 650 / 1000) / (1 - 500 / 800)); near(r.SGI, 1.25);
  near(r.DEPI, (16 / 216) / (20 / 270)); near(r.SGAI, (50 / 500) / (40 / 400));
  near(r.LVGI, (360 / 1000) / (350 / 800)); near(r.TATA, (80 - 60) / 1000);
  const m = -4.84 + 0.92 * r.DSRI + 0.528 * r.GMI + 0.404 * r.AQI + 0.892 * r.SGI + 0.115 * r.DEPI - 0.172 * r.SGAI + 4.679 * r.TATA - 0.327 * r.LVGI;
  near(b.m, m);
  const miss = E.beneish(fake({drop: {ppe: 1}}).X);
  assert.equal(miss.m, null); assert(miss.missing.includes("유형자산"));
});

test("피오트로스키 점수", () => {
  const p = E.piotroski(fake().X);
  assert.equal(p.of, 8);
  const ok = Object.fromEntries(p.signals.map((s) => [s.name, s.ok]));
  assert.equal(ok["영업 현금흐름이 순이익보다 큼"], false);              // 60 < 80
  assert.equal(ok["장기차입금 ÷ 자산이 1년 전보다 낮음"], true);       // 0.2 < 0.25
  assert.equal(p.score, p.signals.filter((s) => s.ok).length);
});

test("묶음 안 위치", () => {
  const p = E.position(10, [10, 1, 2, 3, 4]);
  assert.equal(p.n, 5); assert.equal(p.rank, 1); assert.equal(p.median, 3); assert(p.dev > 0);
  assert.equal(E.position(1, [1, 2, 3]), null);                        // 네 곳 미만이면 위치를 말하지 않아요
  assert.equal(E.position(null, [1, 2, 3, 4]), null);
});

test("영업이익률 차이 나누기: 중간값 기준, 줄별 차이와 나머지를 더하면 전체 차이", () => {
  const mk = (opm, c, s, r) => ({m: {opm, cogs_r: c, sga_r: s, rnd_r: r}});
  const g = E.marginGap(mk(0.10, 0.60, 0.20, 0.05), [mk(0.20, 0.55, 0.15, 0.05), mk(0.25, 0.50, 0.15, 0.05), mk(-3, 2.6, 1.0, 0.4)]);
  near(g.peer, 0.20); near(g.gap, -0.10);                              // 적자가 큰 한 곳에 흔들리지 않아요
  near(g.parts.reduce((a, x) => a + x.effect, 0), g.gap);
  near(g.parts.find((x) => x.k === "sga_r").effect, 0.15 - 0.20);
  assert.equal(E.marginGap(mk(0.1, 0.6, 0.2, 0.05), [mk(0.2, 0.5, 0.1, 0.1)]), null);   // 견줄 곳이 세 곳 미만
});

test("보고서와 눈에 띄는 것", () => {
  const d = fake(); const rep = E.report(d, "X", {peers: []});
  assert.equal(rep.label, "2025Q4"); assert(rep.metrics.every((m) => m.basis === "계산값"));
  const f = rep.findings.map((x) => x.k);
  assert(f.includes("ar_gap"));                                        // 매출채권 +87.5%, 매출 +25%
  assert(rep.findings.every((x) => !/의심|좋|나쁘|위험|조작/.test(x.text)));   // 판단하는 말은 쓰지 않아요
});
console.log(`\n시험 ${n}개 모두 통과`);
