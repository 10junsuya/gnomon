#!/usr/bin/env node
/* 분석 엔진을 실제 자료로 돌려 봐요:  node aleph/engine_cli.js NVDA [견줄 회사들...]
 * 견줄 회사를 안 주면 data/companies.json 에서 같은 분야 회사를 써요. */
const fs = require("fs"), path = require("path");
const E = require("./engine.js");
const root = path.join(__dirname, "..", "data");
const read = (f) => JSON.parse(fs.readFileSync(path.join(root, f), "utf8"));
const data = E.load(read("quarterly.json"), read("fundamentals.json"));
const CO = read("companies.json").co;
const t = process.argv[2];
if (!t || !data[t]) { console.log("종목 기호를 적어 주세요. 예: node aleph/engine_cli.js NVDA"); process.exit(1); }
let peers = process.argv.slice(3);
if (!peers.length && CO[t]) peers = Object.keys(CO).filter((u) => u !== t && CO[u].cat === CO[t].cat);
const r = E.report(data, t, {peers});
const money = (v) => (typeof v === "number" ? (v / 1e8).toLocaleString("ko-KR", {maximumFractionDigits: 0}) + "억 " + r.cur : "—");
console.log(`\n${t} · ${CO[t] ? CO[t].cat : ""} · 기준 분기 ${r.label} (1년 전 ${r.prev || "없음"}) · 분기 ${r.quarters}개`);
console.log(`견준 회사 ${r.peers.length}곳: ${r.peers.map((p) => p.t).join(", ") || "없음"}`);
console.log(`최근 네 분기 매출 ${money(r.base.rev)} · 영업이익 ${money(r.base.op)} · 영업 현금흐름 ${money(r.base.cfo)}\n`);
let g = "";
for (const m of r.metrics) {
  if (m.group !== g) { g = m.group; console.log(`[${g}]`); }
  const p = m.pos ? `  ${m.pos.n}곳 중 ${m.pos.rank}번째 · 중간값 ${E.fmt(m.pos.median, m.unit)}` : "";
  console.log(`  ${m.name.padEnd(30)} ${m.text.padStart(9)}${p}`);
}
if (r.dupont) console.log(`\n[수익률 쪼개기] 자기자본이익률 ${E.fmt(r.dupont.roe, "pct")} = 순이익률 ${E.fmt(r.dupont.npm, "pct")} × 자산 회전 ${E.fmt(r.dupont.at, "x")} × 레버리지 ${E.fmt(r.dupont.lev, "x")}`);
if (r.gap) { console.log(`\n[영업이익률 차이 나누기] 이 회사 ${E.fmt(r.gap.self, "pct")} · 견준 ${r.gap.n}곳 중간값 ${E.fmt(r.gap.peer, "pct")} · 차이 ${E.fmt(r.gap.gap, "pp")}`);
  for (const x of r.gap.parts) console.log(`  ${x.name.padEnd(28)} ${E.fmt(x.effect, "pp")}${x.self != null ? `  (이 회사 ${E.fmt(x.self, "pct")}, 중간값 ${E.fmt(x.peer, "pct")})` : ""}`); }
if (r.piotroski) console.log(`\n[피오트로스키 점수] ${r.piotroski.of}개 중 ${r.piotroski.score}개  (아닌 것: ${r.piotroski.signals.filter((s) => s.ok === false).map((s) => s.name).join(" / ") || "없음"})`);
if (r.beneish) console.log(r.beneish.m == null ? `\n[베니시 점수] 계산하지 않음 · 없는 항목: ${r.beneish.missing.join(", ")}` : `\n[베니시 점수] ${r.beneish.m.toFixed(2)}  (논문의 기준선 ${r.beneish.line})`);
console.log("\n[눈에 띄는 것]");
for (const f of r.findings.slice(0, 7)) console.log(`  (${f.kind}) ${f.text}`);
if (!r.findings.length) console.log("  없음");
