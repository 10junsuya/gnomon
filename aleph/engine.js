/* 노몬 분석 엔진 ("계산하는 머리")
 *
 * 공시 숫자만 받아서 비율, 수익률 쪼개기, 숫자 점검, 점수, 같은 분야 대비 위치를 계산하고
 * 그중 눈에 띄는 것을 골라 문장으로 만들어요. 인터넷도, 다른 AI도 쓰지 않아요.
 *
 * 원칙
 *  - 입력에 없는 숫자는 만들지 않아요. 재료가 하나라도 없으면 그 지표는 null 이에요.
 *  - 판단하지 않아요. "좋다·나쁘다·의심된다"가 아니라 숫자와 위치만 말해요.
 *  - 모든 지표는 "계산값"이고, 어떤 공시 항목으로 계산했는지 남겨요.
 *
 * 근거 (자세한 건 프로젝트의 연구 노트)
 *  - 비율과 수익률 쪼개기: MIT 15.535 5강, CFA 재무 분석 기법
 *  - 숫자 점검: MIT 15.535 7·8강, Sloan(1996)
 *  - 점수: Piotroski(2000), Beneish(1999)
 *
 * 쓰는 법 (브라우저와 Node 둘 다)
 *   const E = NomonEngine;  const data = E.load(quarterlyJson, fundamentalsJson);
 *   const rep = E.report(data, "NVDA", {peers: ["AMD", "AVGO", ...]});
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.NomonEngine = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const FLOW = ["rev", "op", "ni", "cogs", "gp", "sga", "ga", "sm", "rnd", "da", "tax", "cfo", "capex"];
  const STOCK = ["assets", "ca", "cash", "ar", "inv", "ppe", "liab", "cl", "ltd", "eq"];
  const ITEM = {rev: "매출", op: "영업이익", ni: "순이익", cogs: "매출원가", gp: "매출총이익", sga: "판매비와관리비", ga: "일반관리비",
    sm: "판매·마케팅비", rnd: "연구개발비", da: "감가상각비", tax: "법인세비용", cfo: "영업활동 현금흐름", capex: "유형자산 취득",
    assets: "자산총계", ca: "유동자산", cash: "현금및현금성자산", ar: "매출채권", inv: "재고자산", ppe: "유형자산", liab: "부채총계",
    cl: "유동부채", ltd: "장기차입금", eq: "자본총계"};

  /* 지표 목록. unit: pct 비율(%) · x 배 · days 일 · pp 퍼센트포인트 */
  const META = [
    {k: "g_rev", name: "매출 증가율 (1년 전 대비)", unit: "pct", group: "성장", uses: ["rev"]},
    {k: "gm", name: "매출총이익률", unit: "pct", group: "수익 구조", uses: ["rev", "cogs"]},
    {k: "cogs_r", name: "매출원가 ÷ 매출", unit: "pct", group: "수익 구조", uses: ["rev", "cogs"]},
    {k: "sga_r", name: "판매비와관리비 ÷ 매출", unit: "pct", group: "수익 구조", uses: ["rev", "sga"]},
    {k: "rnd_r", name: "연구개발비 ÷ 매출", unit: "pct", group: "수익 구조", uses: ["rev", "rnd"]},
    {k: "opm", name: "영업이익률", unit: "pct", group: "수익 구조", uses: ["rev", "op"]},
    {k: "npm", name: "순이익률", unit: "pct", group: "수익 구조", uses: ["rev", "ni"]},
    {k: "roe", name: "자기자본이익률", unit: "pct", group: "수익률", uses: ["ni", "eq"]},
    {k: "roa", name: "총자산이익률", unit: "pct", group: "수익률", uses: ["ni", "assets"]},
    {k: "at", name: "자산 회전 (매출 ÷ 자산)", unit: "x", group: "수익률", uses: ["rev", "assets"]},
    {k: "lev", name: "레버리지 (자산 ÷ 자본)", unit: "x", group: "수익률", uses: ["assets", "eq"]},
    {k: "dso", name: "매출채권 회수 일수", unit: "days", group: "운전자본", uses: ["ar", "rev"]},
    {k: "dio", name: "재고 일수", unit: "days", group: "운전자본", uses: ["inv", "cogs"]},
    {k: "cfo_ni", name: "영업 현금흐름 ÷ 순이익", unit: "x", group: "이익과 현금", uses: ["cfo", "ni"]},
    {k: "accr", name: "발생액 ÷ 자산 ((순이익 − 영업 현금흐름) ÷ 자산)", unit: "pct", group: "이익과 현금", uses: ["ni", "cfo", "assets"]},
    {k: "fcf_r", name: "(영업 현금흐름 − 설비투자) ÷ 매출", unit: "pct", group: "이익과 현금", uses: ["cfo", "capex", "rev"]},
    {k: "capex_r", name: "설비투자 ÷ 매출", unit: "pct", group: "이익과 현금", uses: ["capex", "rev"]},
    {k: "ar_gap", name: "매출채권 증가율 − 매출 증가율", unit: "pp", group: "숫자 점검", uses: ["ar", "rev"]},
    {k: "inv_gap", name: "재고 증가율 − 매출 증가율", unit: "pp", group: "숫자 점검", uses: ["inv", "rev"]},
    {k: "vol", name: "영업이익 변동성 ÷ 영업 현금흐름 변동성 (5년)", unit: "x", group: "숫자 점검", uses: ["op", "cfo"]},
    {k: "cur", name: "유동비율 (유동자산 ÷ 유동부채)", unit: "x", group: "재무 건전성", uses: ["ca", "cl"]},
    {k: "liab_a", name: "부채 ÷ 자산", unit: "pct", group: "재무 건전성", uses: ["liab", "assets"]},
    {k: "debt_ebitda", name: "장기차입금 ÷ (영업이익 + 감가상각비)", unit: "x", group: "재무 건전성", uses: ["ltd", "op", "da"]},
  ];
  const MK = Object.fromEntries(META.map((m) => [m.k, m]));

  const num = (v) => typeof v === "number" && isFinite(v);
  const div = (a, b) => (num(a) && num(b) && b !== 0 ? a / b : null);
  const sub = (a, b) => (num(a) && num(b) ? a - b : null);
  const add = (a, b) => (num(a) && num(b) ? a + b : null);
  const nextLabel = (l) => { const y = +l.slice(0, 4), q = +l[5]; return q === 4 ? (y + 1) + "Q1" : y + "Q" + (q + 1); };

  /* 두 파일을 회사별 분기 표로 합쳐요. {종목: {cur, labels[], q: {분기: {항목: 값}}}} */
  function load(quarterly, fundamentals) {
    const out = {}, C = (fundamentals && fundamentals.cols) || [];
    const co = (quarterly && quarterly.co) || {};
    for (const t in co) {
      const q = {};
      for (const r of co[t].q) q[r[0]] = {rev: r[1], op: r[2], ni: r[3]};
      out[t] = {cur: co[t].cur || "", name: co[t].name || t, q};
    }
    const fo = (fundamentals && fundamentals.co) || {};
    for (const t in fo) {
      const s = out[t] || (out[t] = {cur: fo[t].cur || "", name: t, q: {}});
      for (const r of fo[t].q) { const row = s.q[r[0]] || (s.q[r[0]] = {}); C.forEach((k, i) => { row[k] = r[1 + i]; }); }
    }
    for (const t in out) out[t].labels = Object.keys(out[t].q).sort();
    return out;
  }

  /* i번째 분기까지 이어진 네 분기의 합. 중간에 빠진 분기나 빈 값이 있으면 null */
  function ttm(S, key, i) {
    if (i < 3) return null;
    let sum = 0;
    for (let j = i - 3; j <= i; j++) {
      if (j > i - 3 && S.labels[j] !== nextLabel(S.labels[j - 1])) return null;
      const v = S.q[S.labels[j]][key];
      if (!num(v)) return null;
      sum += v;
    }
    return sum;
  }
  const at = (S, key, i) => { if (i < 0) return null; const v = S.q[S.labels[i]][key]; return num(v) ? v : null; };
  /* 1년 전 분기의 위치. 분기 이름으로 찾아요 (중간에 빠진 분기가 있어도 맞게) */
  function yearAgo(S, i) { const l = S.labels[i], want = (+l.slice(0, 4) - 1) + l.slice(4); const j = S.labels.indexOf(want); return j; }

  /* 한 회사의 i번째 분기 기준 재료(최근 네 분기 합과 분기 말 잔액) */
  function base(S, i) {
    const b = {};
    for (const k of FLOW) b[k] = ttm(S, k, i);
    for (const k of STOCK) b[k] = at(S, k, i);
    if (!num(b.gp)) b.gp = sub(b.rev, b.cogs);                 // 매출총이익을 따로 안 적으면 매출 − 원가
    if (!num(b.cogs) && num(b.gp)) b.cogs = sub(b.rev, b.gp);
    if (!num(b.sga)) b.sga = add(b.ga, b.sm);                  // 판관비를 둘로 나눠 적는 회사
    if (!num(b.liab)) b.liab = sub(b.assets, b.eq);            // 부채총계를 안 적으면 자산 − 자본
    return b;
  }
  const cv = (xs) => { const n = xs.length, m = xs.reduce((a, x) => a + x, 0) / n; if (!(m > 0)) return null; return Math.sqrt(xs.reduce((a, x) => a + (x - m) * (x - m), 0) / n) / m; };

  /* 지표 계산. i를 안 주면 가장 최근 분기 */
  function snapshot(S, i) {
    if (i == null) i = S.labels.length - 1;
    if (i < 0) return null;
    const j = yearAgo(S, i), b = base(S, i), p = j >= 0 ? base(S, j) : {};
    const avg = (k) => (num(b[k]) && num(p[k]) ? (b[k] + p[k]) / 2 : num(b[k]) ? b[k] : null);
    const A = avg("assets"), EQ = avg("eq");
    const m = {};
    m.g_rev = num(p.rev) && p.rev > 0 ? div(b.rev, p.rev) - 1 : null;
    const pos = num(b.rev) && b.rev > 0;
    m.gm = pos ? div(b.gp, b.rev) : null;
    m.cogs_r = pos ? div(b.cogs, b.rev) : null;
    m.sga_r = pos ? div(b.sga, b.rev) : null;
    m.rnd_r = pos ? div(b.rnd, b.rev) : null;
    m.opm = pos ? div(b.op, b.rev) : null;
    m.npm = pos ? div(b.ni, b.rev) : null;
    m.roe = num(EQ) && EQ > 0 ? div(b.ni, EQ) : null;
    m.roa = div(b.ni, A);
    m.at = div(b.rev, A);
    m.lev = num(EQ) && EQ > 0 ? div(A, EQ) : null;
    m.dso = pos && num(b.ar) ? b.ar / b.rev * 365 : null;
    m.dio = num(b.inv) && num(b.cogs) && b.cogs > 0 ? b.inv / b.cogs * 365 : null;
    m.cfo_ni = num(b.ni) && pos && b.ni / b.rev >= 0.02 ? div(b.cfo, b.ni) : null;   // 순이익이 매출의 2%도 안 되면 배수가 뜻 없이 커져서 계산하지 않아요
    m.accr = num(b.ni) && num(b.cfo) ? div(b.ni - b.cfo, A) : null;
    m.fcf_r = pos && num(b.cfo) && num(b.capex) ? (b.cfo - b.capex) / b.rev : null;
    m.capex_r = pos ? div(b.capex, b.rev) : null;
    const g = (k) => (num(b[k]) && num(p[k]) && p[k] > 0 ? b[k] / p[k] - 1 : null);
    m.ar_gap = sub(g("ar"), m.g_rev);
    m.inv_gap = sub(g("inv"), m.g_rev);
    const last = (k, n) => { const xs = []; for (let x = i; x >= 0 && xs.length < n; x--) { const v = at(S, k, x); if (num(v)) xs.push(v); } return xs; };
    const ops = last("op", 20), cfs = last("cfo", 20);
    m.vol = ops.length >= 12 && cfs.length >= 12 ? div(cv(ops), cv(cfs)) : null;
    m.cur = div(b.ca, b.cl);
    m.liab_a = div(b.liab, b.assets);
    const ebitda = add(b.op, b.da);
    m.debt_ebitda = num(ebitda) && ebitda > 0 ? div(b.ltd, ebitda) : null;
    return {label: S.labels[i], prev: j >= 0 ? S.labels[j] : null, base: b, prevBase: p, m};
  }

  /* 수익률 쪼개기: 자기자본이익률 = 순이익률 × 자산 회전 × 레버리지 */
  function dupont(snap) {
    const {npm, at: turn, lev, roe} = snap.m;
    if (![npm, turn, lev, roe].every(num)) return null;
    return {roe, npm, at: turn, lev, check: npm * turn * lev};
  }

  /* 피오트로스키 점수 (재무가 튼튼해지는 방향의 신호 수). 논문은 9개인데, 신주 발행 여부는 자료에 없어 8개만 봐요 */
  function piotroski(S, i) {
    if (i == null) i = S.labels.length - 1;
    const j = yearAgo(S, i);
    if (j < 0) return null;
    const a = snapshot(S, i), p = snapshot(S, j), A = a.base, P = p.base;
    const gt = (x, y) => (num(x) && num(y) ? x > y : null);
    const ltdA = div(A.ltd, A.assets), ltdP = div(P.ltd, P.assets);
    const sig = [
      ["총자산이익률이 0보다 큼", num(a.m.roa) ? a.m.roa > 0 : null],
      ["영업 현금흐름이 0보다 큼", num(A.cfo) ? A.cfo > 0 : null],
      ["총자산이익률이 1년 전보다 높음", gt(a.m.roa, p.m.roa)],
      ["영업 현금흐름이 순이익보다 큼", gt(A.cfo, A.ni)],
      ["장기차입금 ÷ 자산이 1년 전보다 낮음", gt(ltdP, ltdA)],
      ["유동비율이 1년 전보다 높음", gt(a.m.cur, p.m.cur)],
      ["매출총이익률이 1년 전보다 높음", gt(a.m.gm, p.m.gm)],
      ["자산 회전이 1년 전보다 높음", gt(a.m.at, p.m.at)],
    ];
    const known = sig.filter((s) => s[1] !== null);
    if (known.length < 6) return null;
    return {score: known.filter((s) => s[1]).length, of: known.length, signals: sig.map((s) => ({name: s[0], ok: s[1]})),
      note: "Piotroski(2000)의 아홉 신호 가운데 신주 발행 여부를 뺀 여덟 개. 값이 없는 신호는 세지 않아요."};
  }

  /* 베니시 점수. 논문의 여덟 비율과 계수를 그대로 써요. 재료가 하나라도 없으면 계산하지 않아요 */
  function beneish(S, i) {
    if (i == null) i = S.labels.length - 1;
    const j = yearAgo(S, i);
    if (j < 0) return null;
    const A = base(S, i), P = base(S, j);
    const need = ["rev", "ar", "gp", "ca", "ppe", "assets", "da", "sga", "cl", "ltd", "ni", "cfo"];
    const miss = need.filter((k) => !num(A[k]) || !num(P[k]));
    if (miss.length) return {m: null, missing: miss.map((k) => ITEM[k])};
    const r = {
      DSRI: div(A.ar / A.rev, P.ar / P.rev),
      GMI: div(P.gp / P.rev, A.gp / A.rev),
      AQI: div(1 - (A.ca + A.ppe) / A.assets, 1 - (P.ca + P.ppe) / P.assets),
      SGI: div(A.rev, P.rev),
      DEPI: div(P.da / (P.ppe + P.da), A.da / (A.ppe + A.da)),
      SGAI: div(A.sga / A.rev, P.sga / P.rev),
      LVGI: div((A.cl + A.ltd) / A.assets, (P.cl + P.ltd) / P.assets),
      TATA: div(A.ni - A.cfo, A.assets),
    };
    if (!Object.values(r).every(num)) return {m: null, missing: ["계산할 수 없는 비율이 있음"]};
    const m = -4.84 + 0.92 * r.DSRI + 0.528 * r.GMI + 0.404 * r.AQI + 0.892 * r.SGI + 0.115 * r.DEPI - 0.172 * r.SGAI + 4.679 * r.TATA - 0.327 * r.LVGI;
    return {m, ratios: r, line: -1.78,
      note: "Beneish(1999). 논문과 달리 회계연도가 아니라 최근 네 분기 합으로 계산했어요. 유가증권 항목이 없어 자산의 질 비율은 유동자산과 유형자산만으로 구했어요. 미국 제조·서비스 회사로 만든 기준이라 금융회사에는 맞지 않아요."};
  }

  /* 같은 묶음 안에서의 위치 */
  function median(xs) { const s = xs.slice().sort((a, b) => a - b), n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; }
  function quantile(xs, p) { const s = xs.slice().sort((a, b) => a - b), x = (s.length - 1) * p, lo = Math.floor(x), hi = Math.ceil(x); return s[lo] + (s[hi] - s[lo]) * (x - lo); }
  function position(value, values) {
    const xs = values.filter(num);
    if (!num(value) || xs.length < 4) return null;
    const med = median(xs), iqr = quantile(xs, 0.75) - quantile(xs, 0.25);
    return {n: xs.length, rank: xs.filter((x) => x > value).length + 1, median: med, q1: quantile(xs, 0.25), q3: quantile(xs, 0.75),
      dev: iqr > 0 ? (value - med) / (iqr / 1.349) : null};   // 중간값에서 얼마나 떨어졌나 (묶음의 흩어진 정도로 나눔)
  }

  /* 영업이익률 차이를 비용 줄별로 나눠요. 묶음의 중간값과 견줘요.
   * 평균은 적자가 큰 작은 회사 한두 곳에 크게 흔들려서 쓰지 않아요.
   * 중간값끼리는 더해도 딱 맞지 않아서, 줄별 차이로 설명되지 않는 부분을 "나머지"로 따로 적어요. */
  function marginGap(target, peers) {
    const lines = ["cogs_r", "sga_r", "rnd_r"].filter((k) => num(target.m[k]));
    if (!num(target.m.opm) || !lines.length) return null;
    const ok = peers.filter((p) => num(p.m.opm) && lines.every((k) => num(p.m[k])));
    if (ok.length < 3) return null;
    const med = (k) => median(ok.map((p) => p.m[k]));
    const parts = lines.map((k) => ({k, name: MK[k].name, self: target.m[k], peer: med(k), effect: med(k) - target.m[k]}));
    const gap = target.m.opm - med("opm");
    parts.push({k: "other", name: "나머지 (그 밖의 비용, 중간값끼리 안 맞는 부분)", self: null, peer: null, effect: gap - parts.reduce((x, y) => x + y.effect, 0)});
    return {self: target.m.opm, peer: med("opm"), gap, n: ok.length, parts};
  }

  const fmt = (v, unit) => {
    if (!num(v)) return "—";
    const neg = v < 0 ? "−" : "", a = Math.abs(v);
    if (unit === "pct") return neg + (a * 100).toFixed(1) + "%";
    if (unit === "chg") return (v >= 0 ? "+" : "−") + (a * 100).toFixed(1) + "%";      // 늘거나 준 비율
    if (unit === "pp") return (v >= 0 ? "+" : "−") + (a * 100).toFixed(1) + "%p";      // 두 비율의 차이
    if (unit === "days") return neg + Math.round(a) + "일";
    return neg + a.toFixed(2) + "배";
  };

  /* 눈에 띄는 것 고르기: 묶음에서 많이 벗어난 것, 1년 사이 크게 바뀐 것, 숫자 점검에 걸리는 것 */
  function findings(S, snap, pos) {
    const out = [], m = snap.m;
    for (const k in pos) {
      const p = pos[k];
      if (!p || !num(p.dev) || Math.abs(p.dev) < 1 || k === "ar_gap" || k === "inv_gap") continue;   // 두 증가율 차이는 아래 "숫자 점검"에서 말해요
      const M = MK[k];
      out.push({kind: "묶음 대비", k, group: M.group, weight: Math.abs(p.dev),
        text: `${M.name} ${fmt(m[k], M.unit)} · 같은 묶음 ${p.n}곳 가운데 높은 순으로 ${p.rank}번째예요 (중간값 ${fmt(p.median, M.unit)}).`});
    }
    const i = S.labels.indexOf(snap.label), j = yearAgo(S, i);
    if (j >= 0) {
      const prev = snapshot(S, j).m, hist = {};
      for (let x = i; x >= 4 && x > i - 20; x--) {           // 지난 5년 동안의 1년 전 대비 변화들
        const y = yearAgo(S, x); if (y < 0) continue;
        const a = snapshot(S, x).m, b = snapshot(S, y).m;
        for (const k of ["gm", "opm", "sga_r", "rnd_r", "dso", "dio", "capex_r"]) if (num(a[k]) && num(b[k])) (hist[k] = hist[k] || []).push(a[k] - b[k]);
      }
      for (const k in hist) {
        if (!num(m[k]) || !num(prev[k]) || hist[k].length < 8) continue;
        const d = m[k] - prev[k], xs = hist[k], mu = xs.reduce((a, x) => a + x, 0) / xs.length;
        const sd = Math.sqrt(xs.reduce((a, x) => a + (x - mu) * (x - mu), 0) / xs.length);
        if (!(sd > 0) || Math.abs(d - mu) / sd < 1.5) continue;
        const M = MK[k];
        out.push({kind: "1년 사이 변화", k, weight: Math.abs(d - mu) / sd,
          text: `${M.name} 1년 전 ${fmt(prev[k], M.unit)} → 지금 ${fmt(m[k], M.unit)}. 이 회사의 지난 5년 변화 폭에 견줘 큰 변화예요.`});
      }
    }
    const b = snap.base, p0 = snap.prevBase;
    const gr = (k) => (num(b[k]) && num(p0[k]) && p0[k] > 0 ? b[k] / p0[k] - 1 : null);
    if (num(m.ar_gap) && Math.abs(m.ar_gap) >= 0.1)
      out.push({kind: "숫자 점검", k: "ar_gap", weight: 1 + Math.abs(m.ar_gap) * 5,
        text: `1년 전과 견줘 매출채권 ${fmt(gr("ar"), "chg")}, 매출 ${fmt(m.g_rev, "chg")}.`});
    if (num(m.inv_gap) && Math.abs(m.inv_gap) >= 0.1)
      out.push({kind: "숫자 점검", k: "inv_gap", weight: 1 + Math.abs(m.inv_gap) * 5,
        text: `1년 전과 견줘 재고 ${fmt(gr("inv"), "chg")}, 매출 ${fmt(m.g_rev, "chg")}.`});
    if (num(b.ni) && num(b.cfo) && b.ni > 0 && b.cfo < b.ni * 0.7)
      out.push({kind: "숫자 점검", k: "cfo_ni", weight: 1.5 + (1 - b.cfo / b.ni),
        text: `최근 네 분기 영업 현금흐름 ÷ 순이익 ${fmt(b.cfo / b.ni, "x")}.`});
    out.sort((a, c) => c.weight - a.weight);
    const seen = new Set();   // 같은 갈래의 "묶음 대비"는 가장 크게 벗어난 것 하나만 (서로 따라 움직이는 지표가 많아서)
    return out.filter((x) => { if (x.kind !== "묶음 대비") return true; if (seen.has(x.group)) return false; seen.add(x.group); return true; });
  }

  /* 한 회사 보고서. opts.peers = 견줄 회사들(자기 자신은 빼고 줘도, 넣어도 돼요) */
  function report(data, t, opts) {
    opts = opts || {};
    const S = data[t];
    if (!S || !S.labels.length) return null;
    const snap = snapshot(S), peers = [];
    for (const u of opts.peers || []) {
      if (u === t || !data[u] || !data[u].labels.length) continue;
      const s = snapshot(data[u]);
      peers.push({t: u, label: s.label, m: s.m});
    }
    const pos = {};
    for (const M of META) pos[M.k] = position(snap.m[M.k], [snap.m[M.k]].concat(peers.map((p) => p.m[M.k])));
    return {
      t, name: S.name, cur: S.cur, label: snap.label, prev: snap.prev, quarters: S.labels.length,
      peers: peers.map((p) => ({t: p.t, label: p.label})),
      metrics: META.map((M) => ({k: M.k, name: M.name, group: M.group, unit: M.unit, value: snap.m[M.k], text: fmt(snap.m[M.k], M.unit),
        basis: "계산값", uses: M.uses.map((k) => ITEM[k]), pos: pos[M.k]})),
      dupont: dupont(snap), gap: marginGap(snap, peers), piotroski: piotroski(S), beneish: beneish(S),
      findings: findings(S, snap, pos),
      base: snap.base,
    };
  }

  return {load, snapshot, report, dupont, piotroski, beneish, position, marginGap, findings, ttm, fmt, META, ITEM, nextLabel};
});
