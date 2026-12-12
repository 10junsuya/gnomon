/**
 * Wafer: a round silicon wafer on a chuck, ruled into dies. The die under
 * the pointer rises out of the wafer and its four neighbours follow a
 * little, staggered by distance. At rest one die near the middle stands
 * slightly proud and carries the one bright edge. The slider is how far a
 * die rises, in world units.
 *
 * The pattern: discrete items on one plane. Tweens, a stagger by distance,
 * and a hit test on each die's REST outline.
 */
const {
  Cam, facing, fit, hull, proj, prism, ringAt, rings, seg,
  tdone, tset, tval, tween, disposer, mk, pointer, put, reflect, register, solid,
} = HL;

const RAD = 50, CX = 50, CY = 50, PITCH = 14, ZC = 7, ZW = 9, ZT = 12.5, B = 1.1;
const REST_F = 0.28, NEAR_F = 0.3, STEP = 55;

/** Whether screen point p is inside the closed polygon pts. */
function inside(p, pts) {
  let c = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const a = pts[i], b = pts[j];
    if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < ((b[0] - a[0]) * (p[1] - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}

/** The dies: grid cells whose four corners all sit inside the wafer's edge margin. */
function cells() {
  const out = [], lim = (RAD - 4) * (RAD - 4);
  for (let j = -3; j < 3; j++) for (let i = -3; i < 3; i++) {
    const x0 = CX + i * PITCH, y0 = CY + j * PITCH, x1 = x0 + PITCH, y1 = y0 + PITCH;
    if ([[x0, y0], [x1, y0], [x0, y1], [x1, y1]].every(([x, y]) => (x - CX) ** 2 + (y - CY) ** 2 <= lim)) out.push({ i, j, x0, y0, x1, y1 });
  }
  return out;
}

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let out = value;

  const C = Cam(45, 0.5, 2.5);
  fit(C, [[0, 0, 0], [100, 0, 0], [0, 100, 0], [100, 100, 0], [0, 0, ZT + 22], [100, 0, ZT + 22], [0, 100, ZT + 22], [100, 100, ZT + 22]], 200, 168);
  const P = proj(C), front = facing(C);

  const g = mk("g", {}, svg);
  // Chuck: a smaller disc under the wafer.
  const [cr, ci] = rings(CX - 34, CY - 34, CX + 34, CY + 34, 34, B);
  reflect(svg, g, P, front, cr, 0, 14);
  put(solid(g), prism(P, front, cr, ci, 0, ZC));
  // Wafer: a thin disc.
  const [wr, wi] = rings(CX - RAD, CY - RAD, CX + RAD, CY + RAD, RAD, B);
  put(solid(g), prism(P, front, wr, wi, ZW, ZT));

  // Scribe lines across the wafer's top, each clipped to the circle.
  const rr = RAD - 3;
  for (let k = -3; k <= 3; k++) {
    const d = k * PITCH, h = Math.sqrt(rr * rr - d * d);
    mk("path", { class: "nf lo", d: seg(P(CX + d, CY - h, ZT), P(CX + d, CY + h, ZT)) }, g);
    mk("path", { class: "nf lo", d: seg(P(CX - h, CY + d, ZT), P(CX + h, CY + d, ZT)) }, g);
  }

  // Dies, far ones first so a risen near die covers the ones behind it.
  const list = cells().sort((a, b) => (a.j - b.j) || (a.i - b.i));
  const REST_I = list.findIndex((c) => c.i === 0 && c.j === -1);
  const items = list.map((c, n) => {
    const s = solid(g);
    const [r0] = rings(c.x0 + 0.8, c.y0 + 0.8, c.x1 - 0.8, c.y1 - 0.8, 1.6, 0.8);
    return { c, s, h: tween(n === REST_I ? REST_F : 0), last: null, zone: hull(ringAt(P, r0, ZT)) };
  });

  function draw(n, f) {
    const it = items[n], d = Math.round(f * out * 100) / 100;
    if (it.last === d) return;
    it.last = d;
    if (d < 0.3) it.s.g.setAttribute("visibility", "hidden"); else it.s.g.removeAttribute("visibility");
    if (d < 0.3) return;
    const { x0, y0, x1, y1 } = it.c;
    const [ring, inner] = rings(x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8, 1.6, 0.8);
    put(it.s, prism(P, front, ring, inner, ZT + d, ZT + d + 3));
  }

  const L = register(stage, (_dt, now) => {
    let moving = false;
    items.forEach((it, n) => { draw(n, tval(it.h, now)); if (!tdone(it.h, now)) moving = true; });
    return moving;
  });
  bag.add(L.unregister);

  let act = -2;
  /** Lifts die a (-1 puts the wafer back to rest). The stagger spreads out from the die lifted, or the one let go. */
  function setActive(a) {
    if (a === act) return;
    const now = performance.now(), from = a >= 0 ? a : act >= 0 ? act : REST_I;
    act = a;
    const lit = a >= 0 ? a : REST_I, fc = items[from].c, ac = a >= 0 ? items[a].c : null;
    items.forEach((it, n) => {
      const near = ac && Math.abs(it.c.i - ac.i) + Math.abs(it.c.j - ac.j) === 1;
      const f = a < 0 ? (n === REST_I ? REST_F : 0) : n === a ? 1 : near ? NEAR_F : 0;
      tset(it.h, f, now, (Math.abs(it.c.i - fc.i) + Math.abs(it.c.j - fc.j)) * STEP);
      it.s.sil.classList.toggle("hi", n === lit);
    });
    read.textContent = a < 0 ? "rest" : String(a + 1).padStart(2, "0");
    L.wake();
  }

  /** The die whose REST outline holds the point; -1 outside. */
  function hit(p) {
    for (let n = items.length - 1; n >= 0; n--) if (inside(p, items[n].zone)) return n;
    return -1;
  }

  setActive(-1);
  bag.add(pointer(stage, { move: (p) => setActive(hit(p)), leave: () => setActive(-1) }));
  bag.add(() => svg.replaceChildren());

  return {
    set: (v) => { out = v; items.forEach((it) => { it.last = null; }); L.wake(); },
    destroy: bag.dispose,
  };
}

hairline({
  name: "wafer",
  means: "A silicon wafer ruled into dies: the die under the pointer rises out, and its neighbours follow a little.",
  rules: [1, 2, 5, 8],
  range: [6, 12, 18],
  tour: [[200, 150], [240, 170], [160, 170], null],
  mount,
});
