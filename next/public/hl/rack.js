/**
 * Rack: seven servers stacked on a plinth. The one under the pointer slides
 * out towards the viewer; its two neighbours follow a little, staggered by
 * distance on the 700ms lift curve. At rest the fourth server stands slightly
 * proud and carries the one bright edge. The slider is how far a server
 * slides, in world units.
 *
 * The pattern: discrete items at different heights. Tweens, a stagger by
 * distance, and a hit test on each server's REST outline, top one first, so a
 * server sliding out from under the pointer cannot flip the choice.
 */
const {
  Cam, facing, fit, hull, poly, proj, prism, ringAt, rings, seg,
  tdone, tset, tval, tween, disposer, mk, place, pointer, put, reflect, register, solid,
} = HL;

const N = 7, X0 = 0, X1 = 64, Y0 = 0, Y1 = 78, R = 5, B = 1.4;
const TH = 11, GAP = 3.2, Z0 = 9, REST_I = 3, REST_F = 0.3, NEAR_F = 0.22, STEP = 45;
const zOf = (i) => Z0 + i * (TH + GAP);
const TOP = zOf(N - 1) + TH;

/** Whether screen point p is inside the closed polygon pts. */
function inside(p, pts) {
  let c = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const a = pts[i], b = pts[j];
    if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < ((b[0] - a[0]) * (p[1] - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let out = value;

  // Fitted to the stack with a server fully out at the far end of the slider, so nothing leaves the frame.
  const C = Cam(45, 0.5, 1.82);
  fit(C, [[X0 - 4, Y0 - 4, 0], [X1 + 4, Y0 - 4, 0], [X0 - 4, Y1 + 40, 0], [X1 + 4, Y1 + 40, 0], [X0, Y0, TOP], [X1, Y0, TOP], [X0, Y1 + 40, TOP]], 200, 164);
  const P = proj(C), front = facing(C);

  const g = mk("g", {}, svg);
  const [pr, pi] = rings(X0 - 4, Y0 - 4, X1 + 4, Y1 + 4, R + 2, B);
  reflect(svg, g, P, front, pr, 0, 14);
  put(solid(g), prism(P, front, pr, pi, 0, 5.5));

  // Servers, bottom first: an upper one covers the top of the one below it.
  const items = [];
  for (let i = 0; i < N; i++) {
    const s = solid(g);
    const rail = mk("path", { class: "nf lo" }, s.g), pull = mk("path", { class: "nf" }, s.g);
    const leds = [0, 1, 2].map((k) => mk("circle", { r: 1.1, class: "dot " + (k === i % 3 ? "m" : "off") }, s.g));
    const [r0] = rings(X0, Y0, X1, Y1, R, B);
    const rest = i === REST_I ? REST_F : 0;
    items.push({ s, rail, pull, leds, y: tween(rest), last: null, zone: hull(ringAt(P, r0, zOf(i)).concat(ringAt(P, r0, zOf(i) + TH))) });
  }

  function draw(i, f) {
    const it = items[i], d = Math.round(f * out * 100) / 100;
    if (it.last === d) return;
    it.last = d;
    const z = zOf(i), [ring, inner] = rings(X0, Y0 + d, X1, Y1 + d, R, B);
    put(it.s, prism(P, front, ring, inner, z, z + TH));
    const yf = Y1 + d, zm = z + TH / 2;
    it.rail.setAttribute("d", seg(P(X0 + 9, yf, z + 2.4), P(X1 - 9, yf, z + 2.4)));
    it.pull.setAttribute("d", seg(P(X1 - 30, yf, zm), P(X1 - 11, yf, zm)));
    it.leds.forEach((el, k) => place(el, P(X0 + 11 + k * 5, yf, zm)));
  }

  const L = register(stage, (_dt, now) => {
    let moving = false;
    items.forEach((it, i) => { draw(i, tval(it.y, now)); if (!tdone(it.y, now)) moving = true; });
    return moving;
  });
  bag.add(L.unregister);

  let act = -2;
  /** Pulls server a (-1 puts the stack back to rest). The stagger spreads out from the one pulled, or the one let go. */
  function setActive(a) {
    if (a === act) return;
    const now = performance.now(), from = a >= 0 ? a : act >= 0 ? act : REST_I;
    act = a;
    const lit = a >= 0 ? a : REST_I;
    items.forEach((it, i) => {
      const f = a < 0 ? (i === REST_I ? REST_F : 0) : i === a ? 1 : Math.abs(i - a) === 1 ? NEAR_F : 0;
      tset(it.y, f, now, Math.abs(i - from) * STEP);
      it.s.sil.classList.toggle("hi", i === lit);
      it.pull.classList.toggle("hi", i === lit);
    });
    read.textContent = a < 0 ? "rest" : String(a + 1).padStart(2, "0");
    L.wake();
  }

  /** The server whose REST outline holds the point, the top one first; -1 outside. */
  function hit(p) {
    for (let i = N - 1; i >= 0; i--) if (inside(p, items[i].zone)) return i;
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
  name: "rack",
  means: "Seven servers on a plinth: the one under the pointer slides out, and its neighbours follow a little.",
  rules: [1, 2, 5, 8],
  range: [14, 26, 38],
  tour: [[214, 96], [205, 150], [196, 204], null],
  mount,
});
