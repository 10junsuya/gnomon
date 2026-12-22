/**
 * Campus: a data-centre campus of eight long halls in two rows on a ground
 * slab, with a substation block at one end. The hall under the pointer rises
 * and its neighbours follow a little, staggered by distance. At rest one
 * hall stands slightly proud and carries the one bright edge. The slider is
 * how far a hall rises, in world units.
 *
 * The pattern: discrete items on one plane, after the wafer figure.
 */
const {
  Cam, facing, fit, hull, proj, prism, ringAt, rings, seg,
  tdone, tset, tval, tween, disposer, mk, pointer, put, reflect, register, solid,
} = HL;

const W = 132, D = 84, HW = 24, HD = 30, GX = 6, GY = 10, X0 = 8, Y0 = 8, ZG = 4, HH = 12, B = 1.1;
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

/** The halls: four across, two deep. */
function cells() {
  const out = [];
  for (let j = 0; j < 2; j++) for (let i = 0; i < 4; i++) {
    const x0 = X0 + i * (HW + GX), y0 = Y0 + j * (HD + GY);
    out.push({ i, j, x0, y0, x1: x0 + HW, y1: y0 + HD });
  }
  return out;
}

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let out = value;

  const C = Cam(45, 0.5, 2.1);
  fit(C, [[0, 0, 0], [W, 0, 0], [0, D, 0], [W, D, 0], [0, 0, ZG + HH + 26], [W, 0, ZG + HH + 26], [0, D, ZG + HH + 26], [W, D, ZG + HH + 26]], 200, 172);
  const P = proj(C), front = facing(C);

  const g = mk("g", {}, svg);
  // Ground slab.
  const [gr, gi] = rings(0, 0, W, D, 5, B);
  reflect(svg, g, P, front, gr, 0, 14);
  put(solid(g), prism(P, front, gr, gi, 0, ZG));
  // Substation: a low block at the far end of the slab.
  const [sr, si] = rings(X0 + 4 * (HW + GX) + 2, Y0 + 6, W - 6, Y0 + 30, 2, B);
  put(solid(g), prism(P, front, sr, si, ZG, ZG + 6));

  // Halls, far ones first so a near hall covers the ones behind it.
  const list = cells().sort((a, b) => (a.j - b.j) || (a.i - b.i));
  const REST_I = list.findIndex((c) => c.i === 1 && c.j === 1);
  const items = list.map((c, n) => {
    const s = solid(g);
    const [r0] = rings(c.x0, c.y0, c.x1, c.y1, 2.5, B);
    return { c, s, h: tween(n === REST_I ? REST_F : 0), last: null, zone: hull(ringAt(P, r0, ZG).concat(ringAt(P, r0, ZG + HH))) };
  });

  function draw(n, f) {
    const it = items[n], d = Math.round(f * out * 100) / 100;
    if (it.last === d) return;
    it.last = d;
    const { x0, y0, x1, y1 } = it.c;
    const [ring, inner] = rings(x0, y0, x1, y1, 2.5, B);
    put(it.s, prism(P, front, ring, inner, ZG + d, ZG + d + HH));
  }

  const L = register(stage, (_dt, now) => {
    let moving = false;
    items.forEach((it, n) => { draw(n, tval(it.h, now)); if (!tdone(it.h, now)) moving = true; });
    return moving;
  });
  bag.add(L.unregister);

  let act = -2;
  /** Lifts hall a (-1 puts the campus back to rest). The stagger spreads out from the hall lifted, or the one let go. */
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

  /** The hall whose REST outline holds the point, nearest first; -1 outside. */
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
  name: "campus",
  means: "A data-centre campus of eight halls: the hall under the pointer rises, and its neighbours follow a little.",
  rules: [1, 2, 5, 8],
  range: [6, 12, 18],
  tour: [[170, 150], [220, 160], [190, 200], null],
  mount,
});
