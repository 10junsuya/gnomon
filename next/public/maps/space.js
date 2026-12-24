/* tools/maps.py 가 만든 파일 */
window.GMAP={css:"/* Hallmark · genre: modern-minimal · theme: Cobalt (Gnomon) · scope: app */\n:host{--ink-l:oklch(21% .028 262);--soft-l:oklch(42% .025 258);--act-l:oklch(45% .19 260);--kr-l:oklch(43% .12 48);--rule-l:oklch(74% .03 250);\n--ink-d:oklch(96% .008 250);--soft-d:oklch(77% .02 254);--act-d:oklch(80% .12 250);--kr-d:oklch(82% .11 70);--rule-d:oklch(42% .03 260);\n--e-d:oklch(86% .02 252);--m-d:oklch(68% .025 254);--w-d:oklch(46% .03 258);--e-l:oklch(38% .03 260);--m-l:oklch(54% .03 256);--w-l:oklch(72% .03 250);--mid:oklch(48% .09 250);\n--space:oklch(17% .028 264);--space-2:oklch(23% .05 260);--sky:oklch(84% .055 240);--air:oklch(95% .018 240);--land:oklch(98.6% .005 250)}\n*{box-sizing:border-box;margin:0}:host,.mb{overflow-x:clip}.mb{font:400 14px/1.5 \"IBM Plex Sans KR\",system-ui,sans-serif;word-break:keep-all;background:var(--land);-webkit-font-smoothing:antialiased}h1,h2{text-wrap:balance}\n.d{--ink:var(--ink-d);--soft:var(--soft-d);--act:var(--act-d);--kr:var(--kr-d);--rule:var(--rule-d);--plate:var(--space);--hairline-edge:var(--e-d);--hairline-mid:var(--m-d);--hairline-lo:var(--w-d)}\n.l{--ink:var(--ink-l);--soft:var(--soft-l);--act:var(--act-l);--kr:var(--kr-l);--rule:var(--rule-l);--plate:var(--air);--hairline-edge:var(--e-l);--hairline-mid:var(--m-l);--hairline-lo:var(--w-l)}\n.d,.l{color:var(--ink);--hairline-plate:var(--plate);--hairline-hi:var(--act);--hairline-stroke:1.05}\n.two{stroke-width:2.2px!important}[hidden]{display:none!important}\nsection.z{position:relative;padding:96px 56px 120px 312px;min-height:100vh}\n#moon{background:var(--space);padding-top:72px}#geo{background:var(--space)}#leo{background:linear-gradient(var(--space) 78%,var(--space-2));padding-bottom:300px}#edge{height:460px;background:linear-gradient(var(--space-2),var(--mid) 42%,var(--sky));position:relative}#sky{background:linear-gradient(var(--sky),var(--air) 55%);}#ground{background:linear-gradient(var(--air),var(--land) 40%);padding-bottom:72px}\n.g{max-width:1080px;margin:0 auto;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:88px 40px;align-items:start}\n.o{grid-column:span 3}.o svg{display:block;width:100%;height:auto;overflow:visible;margin-bottom:20px}\n.o h2{font-size:18px;font-weight:600;padding-bottom:8px;border-bottom:1px solid var(--rule)}.nt{color:var(--soft);font-size:14px;margin-top:8px}\n#leo .o:nth-child(n+3){grid-column:span 2}#ground .o{grid-column:span 2}\n#leo .o:nth-child(3){grid-column:1/-1;display:grid;grid-template-columns:400px minmax(0,1fr);gap:0 56px;align-items:center}#leo .o:nth-child(3) svg{margin:0}#leo .o:nth-child(n+4){grid-column:span 3}\n\n.li{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 20px;padding-top:16px;align-items:start}#leo .o:nth-child(3) .li{grid-template-columns:repeat(3,minmax(0,1fr))}\nbutton{font:inherit;color:inherit;background:none;border:0;padding:0;text-align:left;cursor:pointer;border-radius:3px}button:focus-visible{outline:2px solid var(--act);outline-offset:4px}\n.b b{display:block;font-size:15px;font-weight:600;line-height:1.35}.b.L b{font-size:20px;letter-spacing:-.01em}.b.X b{font-size:26px;font-weight:700;letter-spacing:-.02em;line-height:1.2}.b i{display:block;font-style:normal;color:var(--soft);font-size:14px;line-height:1.4}.b i+i{color:var(--ink)}.k b{color:var(--kr)}\n@media(hover:hover){.b:hover b{color:var(--act)}}.b:active b{color:var(--act)}\n.sel .b:not(.me):not(.up):not(.dn){opacity:.5}.sel .me b,.sel .up b{color:var(--act)}.sel .dn b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;color:var(--ink)}\n/* 왼쪽 눈금 */\n#rail{position:fixed;z-index:5;left:0;top:0;bottom:0;width:264px;padding:32px 24px 28px 56px;display:flex;flex-direction:column;pointer-events:none;color:var(--ink);transition:color 420ms}#rail>*{pointer-events:auto}\n#rail h1{font-size:26px;font-weight:700;letter-spacing:-.02em;line-height:1.25}#rail .s.d,#rail .s.l{color:var(--soft);font-size:14px;margin-top:4px;transition:color 420ms}\n#rail ol{list-style:none;padding:0;margin:28px 0 24px;flex:1;max-height:440px;display:flex;flex-direction:column;justify-content:space-between;position:relative;border-left:1px solid var(--m-l)}\n#rail .d,#rail .l{transition:color 260ms}#rail li button{padding:0 0 0 18px;position:relative;color:var(--soft);line-height:1.35}#rail li b{display:block;font-weight:500;font-size:15px}#rail li span{font-size:14px;font-variant-numeric:tabular-nums}#rail li button:before{content:\"\";position:absolute;left:0;top:10px;width:10px;border-top:1px solid var(--m-l)}\n#rail li.on button{color:var(--ink)}#rail li.on b{font-weight:700}\n#mk{position:absolute;left:-5px;top:0;width:9px;height:9px;border-radius:50%;background:var(--act)}\n#info.d,#info.l{font-size:14px;color:var(--soft);line-height:1.55}#info b{color:var(--ink);font-weight:600;display:block}#info b+span{display:block;margin-bottom:8px}\n#ground .o svg{height:300px;width:100%!important}#ground .o{position:relative}#ground .o [data-hairline]{border-bottom:1px solid var(--hairline-edge);margin-bottom:20px}#ground .g{column-gap:0}#ground .o>div:last-child{padding-right:36px}.path{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;overflow:visible}.path line{stroke:var(--hairline-mid)}\n.bg{position:absolute;left:264px;bottom:0;width:calc(100% - 264px);pointer-events:none;overflow:visible}.bg path,.bg ellipse,.bg circle{fill:none;stroke:var(--hairline-lo);vector-effect:non-scaling-stroke}.bg .e{stroke:var(--hairline-edge)}\n#edge p{position:absolute;left:312px;right:56px;top:74px;color:var(--ink-d);border-top:1px solid var(--e-d);padding-top:8px;font-size:14px}\n.fn{max-width:1080px;margin:64px auto 0;color:var(--soft);font-size:14px}\n@media(max-width:1100px){section.z{padding:72px 20px 96px;min-height:0}#rail{position:static;width:auto;padding:24px 20px;background:var(--space);height:auto}#rail ol{max-height:none;flex-direction:row;flex-wrap:wrap;border:0;gap:8px 20px;margin:16px 0}#rail li button{padding:0}#rail li button:before,#mk{display:none}#edge p{left:20px;right:20px}.g{gap:64px 24px}#leo .o:nth-child(3){grid-template-columns:1fr;gap:20px}}\n@media(max-width:700px){.o,#leo .o:nth-child(n),#ground .o{grid-column:1/-1;margin-top:0!important}#leo .o:nth-child(3) .li{grid-template-columns:repeat(2,minmax(0,1fr))}.o svg{max-width:320px;margin-inline:auto}}\n@media(max-width:1100px){.bg{left:0;width:100%}}\n\n[data-hairline] .dash,.dash{stroke-dasharray:none!important}\nsection.z{padding:72px 56px 72px 312px;min-height:0}#leo{padding-bottom:72px}.g{gap:72px 40px}#edge{height:360px}#edge p{top:40px}\n#leo .o:nth-child(n+4){margin-top:0}.o{display:grid;grid-template-rows:subgrid;grid-row:span 2}.o>[data-hairline],.o>svg{align-self:end}#leo .o:nth-child(3){grid-row:span 1;grid-template-rows:none}\n.en{max-width:1080px;margin:88px auto 0;border-top:1px solid var(--hairline-edge);padding-top:22px}.en h2.big{font-size:28px;font-weight:700;letter-spacing:-.02em;line-height:1.3}.en p{color:var(--soft);font-size:15px;margin-top:6px}.en ul{list-style:none;padding:0;margin:26px 0 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px 32px}.en li{font-size:14px;color:var(--soft);line-height:1.5}.en li b{display:block;color:var(--ink);font-size:24px;font-weight:700;letter-spacing:-.02em;line-height:1.35}\n.no{font-size:14px;color:var(--soft);margin-top:18px}#sky{padding-top:40px}#ground{padding-bottom:56px}.fn{margin-top:48px}\n@media(max-width:1100px){section.z{padding:56px 20px}.en ul{grid-template-columns:1fr 1fr}}@media(max-width:700px){.o{display:block}.en h2.big{font-size:24px}}\n.path{display:none!important}.g{row-gap:0}.g .o{margin-bottom:64px}.g .o:nth-last-child(-n+1){margin-bottom:0}.en{margin-top:64px}#leo .o:nth-child(3){row-gap:0}#ground .o{margin-bottom:0}#sky .en{margin-bottom:24px}\n",html:"\n<aside id=\"rail\" class=\"l\"><h1>우주</h1><p class=\"s\">위로 스크롤하면 땅에서 달까지 올라가요</p><ol></ol><div id=\"info\">회사를 누르면 매입처와 고객이 남아요.</div></aside><div class=\"mm\"></div>\n",cls:"",run:function(document,addEventListener){/* hairline kernel sha256:346b48bdef2cdfafd5343eba01494255cf75f9c078e6fcd1aafc62bab62980a1 */
/*
 * HL: everything a figure may call. Read this index; the code under it is the
 * package's src/core, unchanged, and a figure should not need to read it.
 *
 * Every figure is drawn in a 400 × 320 viewBox. World space is x/y on the
 * ground and z up. Plates are filled with the ground colour and painted back
 * to front, so a nearer one covers a farther one: append in that order. At
 * the default camera, Cam(45, 0.5, S), +x runs down to the right and +y down
 * to the left, so the corner with the largest x and y is nearest the viewer:
 * append by ascending x + y, from the far corner (smallest x and y) to it.
 *
 * Camera
 *   Cam(azDeg, k, S)                       a camera: azimuth in degrees, k = sin(elevation) (0.5 is the 2:1 view), S = scale
 *   fit(C, points, cx, cy)                 centres the box of [x, y, z] points on (cx, cy); call it once, before proj
 *                                          it only centres, it never scales: choose S by trying values, with the most extreme pose in points.
 *                                          The six figures use S 1.42 to 2.12; the boxes they fit come out 230 to 310 wide and 180 to 245 tall
 *   proj(C)                                returns P(x, y, z), which gives [sx, sy]
 *   unproj(C, sx, sy, z)                   the world [x, y] under a screen point, on the plane at height z
 *   facing(C)                              returns front(sample): whether a ring sample faces the camera
 * Rounded solids
 *   rrect(u0, v0, u1, v1, r, n)            a rounded rectangle, as a ring of samples {u, v, nu, nv}
 *   circ(R, n)                             a circle, as a ring
 *   rings(x0, y0, x1, y1, r, b)            [ring, inner]: a rounded footprint and its crease ring, inset by b
 *                                          r, the corner radius, is cut to half the shorter side. b, the crease's inset in world units
 *                                          (0.6 to 2.2 in the figures), must stay under half the shorter side or the crease turns inside out
 *   prism(P, front, ring, inner, z0, z1)   {sil, crease}: a solid standing from z0 to z1, as two path strings
 *   ringAt(P, ring, z)                     the ring's points, projected at height z
 *   run(ring, keep)                        the one cyclic run of samples that pass keep
 *   hull(points)                           the convex hull of screen points
 *   extremes(P, ring)                      [left, right, nearest] samples: where dashed drops fall from
 *   fillet(points, radii, n)               rounds every vertex of a closed polygon; returns the new points
 *                                          radii is an array, one radius per vertex, each cut to half its shorter edge; a single number gives NaN.
 *                                          n is the steps round each corner, default 4: each vertex becomes n + 1 points
 *   ghost(P, front, ring, z0, depth)       a reflection's path {d, y0, y1}; reflect() draws it for you
 * Paths and numbers
 *   poly(points)                           a closed path string
 *   open(points)                           an open polyline string
 *   seg(a, b)                              one segment between two screen points [sx, sy], as its own subpath; project world points with P first
 *   clamp(v, a, b)
 *   lerp(a, b, t)
 *   rad(deg)
 *   r2(n)                                  two decimals
 * The continuous clock: one spring per moving number
 *   spring(x, opts)                        at rest on x; write .t to retarget; opts {k, c, m, eps}, default k 100, c 18, m 1
 *   stepS(sp, dt)                          advances by dt seconds; returns whether it is still moving
 * The discrete clock: a 700ms tween on (.32, .72, 0, 1)
 *   tween(v, dur)                          at rest on v; dur defaults to 700 (ms)
 *   tset(tw, to, now, delay)               retargets from where it is, after delay ms: the stagger
 *                                          the same target again does nothing, so calling it on every pointer move is safe
 *   tval(tw, now)                          its value at now
 *   tdone(tw, now)                         whether it has landed
 *   bezier(x1, y1, x2, y2)                 a CSS cubic-bezier, as a function of progress
 *   EASE_LIFT                              the lift curve itself
 *   reducedMotion()                        true when the reader asked for less motion; springs and tweens already land at once
 *   setReducedMotion(on)                   the loop's business, not a figure's
 * Drawing
 *   mk(tag, attrs, parent)                 one svg element: the only way a figure makes a node
 *   solid(parent)                          {g, sil, cr}: a group holding a silhouette path and a crease path
 *   put(solid, paths)                      writes prism()'s {sil, crease} into solid()'s {sil, cr}: sil into sil, crease into cr
 *   flatDot(parent, C, r, cls)             a dot lying on the ground plane; cls is "dot", "dot m" or "dot off"
 *   place(el, point)                       moves a dot or a circle to [sx, sy]
 *   reflect(svg, parent, P, front, ring, z0, depth)   a fading mirror under a solid
 *   fade(svg, y0, y1, a0)                  a vertical fade, as a mask; returns the value for a mask attribute
 * Life
 *   register(stage, tick)                  joins the one frame loop; tick(dt in seconds, now in ms) returns true to ask for another frame; gives {wake, unregister}
 *   pointer(stage, handlers)               {move(point), down(point), leave()}, points in viewBox units; returns its disposer
 *   disposer()                             {add, on, dispose}: collects tear-down, so destroy is bag.dispose
 * The bench's business, not a figure's
 *   css(lightDark)
 *   inject(root)
 *   tour(stage, stops, onStop)             an unseen pointer that walks the stops, [x, y] in viewBox units or null to leave, and gives way to a real one; onStop(i) on each arrival; returns {stop}
 *   LAP                                    the default stops: a diamond around the centre, then a leave
 *
 * Classes, on path, polygon, ellipse and line. They are the whole palette; a
 * figure sets no colour, width or fill of its own.
 *     (none)   filled with the ground colour, medium stroke
 *     sil      the silhouette's stroke        hi    the bright stroke: the only highlight
 *     lo       the dim stroke                 nf    no fill        fo   fill only, no stroke
 *     dash     a dashed guide
 *     dot      a bright dot                   dot m   a medium dot     dot off   a dim dot
 */
var HL = (() => {
  var __defProp = Object.defineProperty;
  var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __hasOwnProp = Object.prototype.hasOwnProperty;
  var __export = (target, all) => {
    for (var name in all)
      __defProp(target, name, { get: all[name], enumerable: true });
  };
  var __copyProps = (to, from, except, desc) => {
    if (from && typeof from === "object" || typeof from === "function") {
      for (let key of __getOwnPropNames(from))
        if (!__hasOwnProp.call(to, key) && key !== except)
          __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
    }
    return to;
  };
  var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);

  // packages/hairline/src/core/kernel.ts
  var kernel_exports = {};
  __export(kernel_exports, {
    Cam: () => Cam,
    EASE_LIFT: () => EASE_LIFT,
    LAP: () => LAP,
    bezier: () => bezier,
    circ: () => circ,
    clamp: () => clamp,
    css: () => css,
    disposer: () => disposer,
    extremes: () => extremes,
    facing: () => facing,
    fade: () => fade,
    fillet: () => fillet,
    fit: () => fit,
    flatDot: () => flatDot,
    ghost: () => ghost,
    hull: () => hull,
    inject: () => inject,
    lerp: () => lerp,
    mk: () => mk,
    open: () => open,
    place: () => place,
    pointer: () => pointer,
    poly: () => poly,
    prism: () => prism,
    proj: () => proj,
    put: () => put,
    r2: () => r2,
    rad: () => rad,
    reducedMotion: () => reducedMotion,
    reflect: () => reflect,
    register: () => register,
    ringAt: () => ringAt,
    rings: () => rings,
    rrect: () => rrect,
    run: () => run,
    seg: () => seg,
    setReducedMotion: () => setReducedMotion,
    solid: () => solid,
    spring: () => spring,
    stepS: () => stepS,
    tdone: () => tdone,
    tour: () => tour,
    tset: () => tset,
    tval: () => tval,
    tween: () => tween,
    unproj: () => unproj
  });

  // packages/hairline/src/core/iso.ts
  var clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  var lerp = (a, b, t) => a + (b - a) * t;
  var rad = (d) => d * Math.PI / 180;
  var r2 = (n) => Math.round(n * 100) / 100;
  var poly = (pts) => "M" + pts.map((p) => r2(p[0]) + " " + r2(p[1])).join("L") + "Z";
  var seg = (a, b) => `M${r2(a[0])} ${r2(a[1])}L${r2(b[0])} ${r2(b[1])}`;
  var open = (pts) => pts.length < 2 ? "" : "M" + pts.map((p) => r2(p[0]) + " " + r2(p[1])).join("L");
  var Cam = (azDeg, k, S) => ({ az: rad(azDeg), k, S, ox: 0, oy: 0 });
  function proj(C) {
    const c = Math.cos(C.az), s = Math.sin(C.az), zf = Math.sqrt(1 - C.k * C.k);
    return (x, y, z) => {
      const X = x * c - y * s, Y = x * s + y * c;
      return [C.ox + C.S * X, C.oy + C.S * (Y * C.k - z * zf)];
    };
  }
  function unproj(C, sx, sy, z) {
    const c = Math.cos(C.az), s = Math.sin(C.az), zf = Math.sqrt(1 - C.k * C.k);
    const X = (sx - C.ox) / C.S, Y = ((sy - C.oy) / C.S + z * zf) / C.k;
    return [X * c + Y * s, -X * s + Y * c];
  }
  function fit(C, pts, cx, cy) {
    C.ox = 0;
    C.oy = 0;
    const P = proj(C);
    let a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (const p of pts) {
      const q = P(p[0], p[1], p[2]);
      a = Math.min(a, q[0]);
      b = Math.max(b, q[0]);
      c = Math.min(c, q[1]);
      d = Math.max(d, q[1]);
    }
    C.ox = cx - (a + b) / 2;
    C.oy = cy - (c + d) / 2;
  }
  function rrect(u0, v0, u1, v1, r, n = 4) {
    r = Math.max(0, Math.min(r, (u1 - u0) / 2, (v1 - v0) / 2));
    const out = [];
    for (const [cu, cv, a0] of [[u1 - r, v1 - r, 0], [u0 + r, v1 - r, 90], [u0 + r, v0 + r, 180], [u1 - r, v0 + r, 270]])
      for (let k = 0; k <= n; k++) {
        const a = rad(a0 + 90 * k / n), ca = Math.cos(a), sa = Math.sin(a);
        out.push({ u: cu + r * ca, v: cv + r * sa, nu: ca, nv: sa });
      }
    return out;
  }
  function circ(R, n = 96) {
    const out = [];
    for (let k = 0; k < n; k++) {
      const a = k / n * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      out.push({ u: R * ca, v: R * sa, nu: ca, nv: sa });
    }
    return out;
  }
  function hull(input) {
    const pts = input.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const p of pts) {
      while (lo.length > 1 && x(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop();
      lo.push(p);
    }
    for (let i = pts.length - 1; i >= 0; i--) {
      const p = pts[i];
      while (up.length > 1 && x(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop();
      up.push(p);
    }
    lo.pop();
    up.pop();
    return lo.concat(up);
  }
  var ringAt = (P, ring, z) => ring.map((q) => P(q.u, q.v, z));
  var facing = (C) => {
    const s = Math.sin(C.az), c = Math.cos(C.az);
    return (q) => q.nu * s + q.nv * c >= -1e-6;
  };
  function run(ring, keep) {
    const n = ring.length;
    let s = -1;
    for (let i = 0; i < n; i++) if (keep(ring[i]) && !keep(ring[(i + n - 1) % n])) {
      s = i;
      break;
    }
    if (s < 0) return keep(ring[0]) ? ring.slice() : [];
    const out = [];
    for (let k = 0; k < n && keep(ring[(s + k) % n]); k++) out.push(ring[(s + k) % n]);
    return out;
  }
  function prism(P, front, ring, inner, z0, z1) {
    return {
      sil: poly(hull(ringAt(P, ring, z1).concat(ringAt(P, ring, z0)))),
      crease: inner ? open(ringAt(P, run(inner, front), z1)) : ""
    };
  }
  var rings = (x0, y0, x1, y1, r, b) => [
    rrect(x0, y0, x1, y1, r),
    rrect(x0 + b, y0 + b, x1 - b, y1 - b, Math.max(0.3, r - b))
  ];
  function extremes(P, ring) {
    const pr = ring.map((q) => P(q.u, q.v, 0));
    let a = 0, b = 0, c = 0;
    pr.forEach((p, k) => {
      if (p[0] < pr[a][0]) a = k;
      if (p[0] > pr[b][0]) b = k;
      if (p[1] > pr[c][1]) c = k;
    });
    return [ring[a], ring[b], ring[c]];
  }
  function fillet(pts, rs, n = 4) {
    const m = pts.length, out = [];
    for (let i = 0; i < m; i++) {
      const a = pts[(i + m - 1) % m], p = pts[i], b = pts[(i + 1) % m];
      const la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]);
      const t = Math.min(rs[i], la / 2, lb / 2);
      const p1 = [p[0] + (a[0] - p[0]) / la * t, p[1] + (a[1] - p[1]) / la * t];
      const p2 = [p[0] + (b[0] - p[0]) / lb * t, p[1] + (b[1] - p[1]) / lb * t];
      for (let k = 0; k <= n; k++) {
        const s = k / n, w = 1 - s;
        out.push([w * w * p1[0] + 2 * w * s * p[0] + s * s * p2[0], w * w * p1[1] + 2 * w * s * p[1] + s * s * p2[1]]);
      }
    }
    return out;
  }
  function ghost(P, front, ring, z0, depth) {
    const f = run(ring, front), lowP = ringAt(P, f, z0 - depth);
    return {
      d: open(lowP) + [f[0], f[f.length - 1]].map((q) => seg(P(q.u, q.v, z0), P(q.u, q.v, z0 - depth))).join(""),
      y0: Math.min(...ringAt(P, f, z0).map((p) => p[1])),
      y1: Math.max(...lowP.map((p) => p[1])) + 2
    };
  }

  // packages/hairline/src/core/motion.ts
  var reduced = false;
  var setReducedMotion = (on) => {
    reduced = on;
  };
  var reducedMotion = () => reduced;
  function spring(x, o = {}) {
    return { x, v: 0, t: x, k: o.k ?? 100, c: o.c ?? 18, m: o.m ?? 1, eps: o.eps ?? 0.01 };
  }
  function stepS(sp, dt) {
    if (reduced) {
      sp.x = sp.t;
      sp.v = 0;
      return false;
    }
    const n = Math.max(1, Math.ceil(dt * 240)), h = dt / n;
    for (let i = 0; i < n; i++) {
      const a = (-sp.k * (sp.x - sp.t) - sp.c * sp.v) / sp.m;
      sp.v += a * h;
      sp.x += sp.v * h;
    }
    if (Math.abs(sp.x - sp.t) < sp.eps && Math.abs(sp.v) < sp.eps * 10) {
      sp.x = sp.t;
      sp.v = 0;
      return false;
    }
    return true;
  }
  function bezier(x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const X = (u) => ((ax * u + bx) * u + cx) * u;
    const Y = (u) => ((ay * u + by) * u + cy) * u;
    const dX = (u) => (3 * ax * u + 2 * bx) * u + cx;
    return (t) => {
      if (t <= 0) return 0;
      if (t >= 1) return 1;
      let u = t;
      for (let i = 0; i < 8; i++) {
        const e = X(u) - t;
        if (Math.abs(e) < 1e-5) break;
        const d = dX(u);
        if (Math.abs(d) < 1e-6) break;
        u -= e / d;
      }
      if (!(u >= 0 && u <= 1) || Math.abs(X(u) - t) > 1e-4) {
        let lo = 0, hi = 1;
        u = t;
        for (let i = 0; i < 24; i++) {
          if (X(u) < t) lo = u;
          else hi = u;
          u = (lo + hi) / 2;
        }
      }
      return Y(u);
    };
  }
  var EASE_LIFT = bezier(0.32, 0.72, 0, 1);
  var tween = (v, dur = 700) => ({ from: v, to: v, t0: -1e9, dur });
  var tval = (tw, now) => {
    const p = clamp((now - tw.t0) / tw.dur, 0, 1);
    return tw.from + (tw.to - tw.from) * (reduced ? 1 : EASE_LIFT(p));
  };
  var tset = (tw, to, now, delay) => {
    if (tw.to === to) return;
    tw.from = tval(tw, now);
    tw.to = to;
    tw.t0 = now + delay;
  };
  var tdone = (tw, now) => reduced || now >= tw.t0 + tw.dur;

  // packages/hairline/src/core/stage.ts
  var NS = "http://www.w3.org/2000/svg";
  function mk(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    if (attrs) for (const k in attrs) e.setAttribute(k, String(attrs[k]));
    if (parent) parent.appendChild(e);
    return e;
  }
  function solid(parent) {
    const g = mk("g", {}, parent);
    return { g, sil: mk("path", { class: "sil" }, g), cr: mk("path", { class: "nf lo" }, g) };
  }
  var put = (el, s) => {
    el.sil.setAttribute("d", s.sil);
    el.cr.setAttribute("d", s.crease);
  };
  var flatDot = (parent, C, r, cls) => mk("ellipse", { rx: r2(r * C.S), ry: r2(r * C.S * C.k), class: cls }, parent);
  var place = (el, q) => {
    el.setAttribute("cx", String(r2(q[0])));
    el.setAttribute("cy", String(r2(q[1])));
  };
  var fid = 0;
  function fade(svg, y0, y1, a0 = 0.7) {
    const id = "hl-fd" + ++fid, defs = mk("defs", {}, svg);
    const lg = mk("linearGradient", { id: id + "g", gradientUnits: "userSpaceOnUse", x1: 0, y1: r2(y0), x2: 0, y2: r2(y1) }, defs);
    mk("stop", { offset: 0, "stop-color": "#fff", "stop-opacity": a0 }, lg);
    mk("stop", { offset: 1, "stop-color": "#fff", "stop-opacity": 0 }, lg);
    const m = mk("mask", { id, maskUnits: "userSpaceOnUse", x: 0, y: 0, width: 400, height: 320 }, defs);
    mk("rect", { x: 0, y: 0, width: 400, height: 320, fill: `url(#${id}g)` }, m);
    return `url(#${id})`;
  }
  function reflect(svg, parent, P, front, ring, z0, depth) {
    const r = ghost(P, front, ring, z0, depth);
    const gh = mk("g", { class: "ghost", mask: fade(svg, r.y0, r.y1) }, parent);
    mk("path", { d: r.d }, gh);
  }
  var boards = [];
  var byStage = /* @__PURE__ */ new Map();
  var raf = 0;
  var last = 0;
  var io = null;
  var rm = null;
  function frame() {
    const now = performance.now();
    const dt = Math.min(0.05, Math.max(0, (now - last) / 1e3));
    last = now;
    let any = false;
    for (const b of boards.slice()) if (b.vis && b.awake) {
      try {
        b.awake = !!b.tick(dt, now);
      } catch (err) {
        b.awake = false;
        setTimeout(() => {
          throw err;
        });
      }
      any = any || b.awake;
    }
    raf = any ? requestAnimationFrame(frame) : 0;
  }
  function wake(b) {
    b.awake = true;
    if (!raf) {
      last = performance.now();
      raf = requestAnimationFrame(frame);
    }
  }
  var onMotion = () => {
    setReducedMotion(!!rm?.matches);
    boards.forEach(wake);
  };
  function start() {
    if (io) return;
    io = new IntersectionObserver((es) => {
      for (const e of es) {
        const set = byStage.get(e.target);
        if (!set) continue;
        for (const b of set) {
          b.vis = e.isIntersecting;
          if (b.vis) wake(b);
        }
      }
    }, { rootMargin: "80px" });
    rm = matchMedia("(prefers-reduced-motion: reduce)");
    setReducedMotion(rm.matches);
    rm.addEventListener("change", onMotion);
  }
  function stop() {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    io?.disconnect();
    io = null;
    rm?.removeEventListener("change", onMotion);
    rm = null;
  }
  function register(stage, tick) {
    start();
    const b = { stage, tick, vis: false, awake: true };
    boards.push(b);
    const peers = byStage.get(stage);
    if (peers) {
      for (const p of peers) b.vis = p.vis;
      peers.add(b);
      if (b.vis) wake(b);
    } else {
      byStage.set(stage, /* @__PURE__ */ new Set([b]));
      io.observe(stage);
    }
    tick(0, performance.now());
    let gone = false;
    return {
      wake: () => {
        if (!gone) wake(b);
      },
      unregister: () => {
        if (gone) return;
        gone = true;
        boards = boards.filter((x) => x !== b);
        const set = byStage.get(stage);
        if (set) {
          set.delete(b);
          if (!set.size) {
            byStage.delete(stage);
            io?.unobserve(stage);
          }
        }
        if (!boards.length) stop();
      }
    };
  }
  var handlers = /* @__PURE__ */ new WeakMap();
  var touring = /* @__PURE__ */ new WeakMap();
  function pointer(stage, on) {
    handlers.set(stage, on);
    let tm = 0;
    const pt = (e) => {
      const r = stage.getBoundingClientRect();
      return [(e.clientX - r.left) / r.width * 400, (e.clientY - r.top) / r.height * 320];
    };
    const move = (e) => {
      clearTimeout(tm);
      touring.get(stage)?.hold();
      on.move(pt(e), e);
    };
    const down = (e) => {
      clearTimeout(tm);
      touring.get(stage)?.hold();
      if (e.pointerType !== "mouse") stage.releasePointerCapture?.(e.pointerId);
      if (on.down) on.down(pt(e), e);
      else on.move(pt(e), e);
    };
    const leave = (e) => {
      clearTimeout(tm);
      tm = window.setTimeout(() => {
        on.leave(e);
        touring.get(stage)?.release();
      }, e.pointerType === "mouse" ? 0 : 1400);
    };
    stage.addEventListener("pointermove", move);
    stage.addEventListener("pointerdown", down);
    stage.addEventListener("pointerleave", leave);
    return () => {
      clearTimeout(tm);
      if (handlers.get(stage) === on) handlers.delete(stage);
      stage.removeEventListener("pointermove", move);
      stage.removeEventListener("pointerdown", down);
      stage.removeEventListener("pointerleave", leave);
    };
  }
  var LAP = [[128, 150], [200, 118], [272, 150], [200, 206], null];
  var TRAVEL = 900;
  var DWELL = 1200;
  var REST = 1800;
  var RESUME = 1200;
  var STAGGER = 450;
  var GHOST = { pointerType: "ghost" };
  var started = 0;
  function entry([x, y]) {
    const dx = x - 200, dy = y - 160;
    if (!dx && !dy) return [200, 320];
    const k = Math.min(dx ? (dx > 0 ? 200 : -200) / dx : Infinity, dy ? (dy > 0 ? 160 : -160) / dy : Infinity);
    return [200 + dx * k, 160 + dy * k];
  }
  function tour(stage, stops, onStop) {
    let i = 0;
    let wait = RESUME + STAGGER * (started++ % 4);
    let t = -1;
    let at = null;
    let origin = [200, 320];
    let hand = false, keys = stage.contains(stage.ownerDocument.activeElement);
    let gone = false;
    const leave = () => {
      at = null;
      t = -1;
      handlers.get(stage)?.leave(GHOST);
    };
    const tick = (dt) => {
      if (hand || keys || !stops.length) return false;
      if (reducedMotion()) {
        if (at) leave();
        return false;
      }
      if (wait > 0) {
        wait -= dt * 1e3;
        return true;
      }
      const stop2 = stops[i];
      if (stop2 === null) {
        if (at) leave();
        onStop?.(i);
        i = (i + 1) % stops.length;
        wait = REST;
        return true;
      }
      const h = handlers.get(stage);
      if (!h) return true;
      if (t < 0) {
        origin = at ?? entry(stop2);
        t = 0;
      }
      t = Math.min(TRAVEL, t + dt * 1e3);
      const k = EASE_LIFT(t / TRAVEL);
      at = [origin[0] + (stop2[0] - origin[0]) * k, origin[1] + (stop2[1] - origin[1]) * k];
      h.move(at, GHOST);
      if (t < TRAVEL) return true;
      onStop?.(i);
      i = (i + 1) % stops.length;
      t = -1;
      wait = DWELL;
      return true;
    };
    const take = () => {
      at = null;
      t = -1;
    };
    const give = () => {
      if (hand || keys) return;
      i = 0;
      t = -1;
      wait = RESUME;
      board.wake();
    };
    const me = {
      hold: () => {
        hand = true;
        take();
      },
      release: () => {
        if (!hand) return;
        hand = false;
        give();
      }
    };
    const focusIn = () => {
      keys = true;
      take();
    };
    const focusOut = (e) => {
      if (keys && !stage.contains(e.relatedTarget)) {
        keys = false;
        give();
      }
    };
    stage.addEventListener("focusin", focusIn);
    stage.addEventListener("focusout", focusOut);
    touring.set(stage, me);
    const board = register(stage, tick);
    return {
      stop: () => {
        if (gone) return;
        gone = true;
        board.unregister();
        stage.removeEventListener("focusin", focusIn);
        stage.removeEventListener("focusout", focusOut);
        if (touring.get(stage) === me) touring.delete(stage);
        if (at) leave();
      }
    };
  }
  function disposer() {
    let fns = [];
    return {
      add: (fn) => {
        fns.push(fn);
      },
      on: (target, type, fn, opts) => {
        const h = fn;
        target.addEventListener(type, h, opts);
        fns.push(() => target.removeEventListener(type, h, opts));
      },
      dispose: () => {
        const run2 = fns;
        fns = [];
        for (let i = run2.length - 1; i >= 0; i--) run2[i]();
      }
    };
  }

  // packages/hairline/src/core/styles.ts
  var LIGHT = { plate: "#ffffff", hi: "#232327", edge: "#a4a4ac", mid: "#c3c3c9", lo: "#e0e0e4" };
  var DARK = { plate: "#08090a", hi: "#d0d6e0", edge: "#5b5d64", mid: "#3e3e44", lo: "#29292d" };
  var KEYS = ["plate", "hi", "edge", "mid", "lo"];
  var vars = (p) => KEYS.map((k) => `--hl-${k}:var(--hairline-${k},${p[k]});`).join("");
  var EASE = "cubic-bezier(0.5,0,0.1,1)";
  var SVG = ":where([data-hairline]>svg)";
  function css(lightDark) {
    const both = Object.fromEntries(KEYS.map((k) => [k, `light-dark(${LIGHT[k]},${DARK[k]})`]));
    return [
      // the box, and the palette: light unless something below says otherwise
      `:where([data-hairline]){display:block;position:relative;aspect-ratio:5/4;touch-action:pan-y;user-select:none;-webkit-user-select:none;--hl-sw:var(--hairline-stroke,0.9);${vars(LIGHT)}}`,
      // the page's color-scheme
      lightDark ? `:where([data-hairline]){${vars(both)}}` : "",
      // an ancestor that says dark
      `:where(.dark,[data-theme="dark"]) :where([data-hairline]){${vars(DARK)}}`,
      // the figure's own theme option
      `:where([data-hairline][data-hairline-theme="light"]){${vars(LIGHT)}}`,
      `:where([data-hairline][data-hairline-theme="dark"]){${vars(DARK)}}`,
      `:where([data-hairline]:focus-visible){outline:1.5px solid var(--hl-hi);outline-offset:2px}`,
      `${SVG}{position:absolute;inset:0;width:100%;height:100%;display:block}`,
      // Riffle's live region: read, not seen
      `:where([data-hairline]>[data-hairline-live]){position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap}`,
      // the drawing: plates are filled with the plate colour and painted back to front
      `${SVG} :where(path,polygon,ellipse,line){fill:var(--hl-plate);stroke:var(--hl-mid);stroke-width:var(--hl-sw);vector-effect:non-scaling-stroke;stroke-linejoin:round;stroke-linecap:round;transition:stroke 260ms ${EASE}}`,
      `${SVG} :where(.nf){fill:none}`,
      `${SVG} :where(.fo){stroke:none}`,
      `${SVG} :where(.sil){stroke:var(--hl-edge)}`,
      `${SVG} :where(.hi){stroke:var(--hl-hi)}`,
      `${SVG} :where(.lo){stroke:var(--hl-lo)}`,
      `${SVG} :where(.dash){stroke-dasharray:1 3}`,
      `${SVG} :where(.dot){stroke:none;fill:var(--hl-hi);transition:fill 260ms ${EASE}}`,
      `${SVG} :where(.dot.m){fill:var(--hl-edge)}`,
      `${SVG} :where(.dot.off){fill:var(--hl-lo)}`,
      `${SVG} :where(.ghost path){fill:none;stroke:var(--hl-mid)}`
    ].join("");
  }
  var done = /* @__PURE__ */ new WeakSet();
  function inject(root) {
    if (done.has(root)) return;
    done.add(root);
    const doc = root.nodeType === 9 ? root : root.ownerDocument;
    const win = doc.defaultView;
    const text = css(!!win?.CSS?.supports?.("color", "light-dark(#000,#fff)"));
    if (win && "adoptedStyleSheets" in root) {
      try {
        const sheet = new win.CSSStyleSheet();
        sheet.replaceSync(text);
        root.adoptedStyleSheets = [...root.adoptedStyleSheets, sheet];
        return;
      } catch {
      }
    }
    const style = doc.createElement("style");
    style.setAttribute("data-hairline-style", "");
    style.textContent = text;
    (root.nodeType === 9 ? doc.head ?? doc.documentElement : root).appendChild(style);
  }
  return __toCommonJS(kernel_exports);
})();
/* /hairline kernel */
;
/* 노몬 산업 지도 그림. 엔진은 hairline(kernel.js) 그대로, 도형은 새로 그림 */
(()=>{
const {Cam,facing,fit,proj,prism,rings,ringAt,circ,seg,poly,open,mk,solid,put,extremes,hull,rrect,run}=HL;
const ctx=(g,S,pts,cx,cy,az=45,k=.5)=>{const C=Cam(az,k,S);fit(C,pts,cx,cy);const P=proj(C),F=facing(C);
 const box=(x0,y0,x1,y1,z0,z1,r=2,b=1.1,c)=>{const s=solid(g),[a,i]=rings(x0,y0,x1,y1,r,b);put(s,prism(P,F,a,i,z0,z1));if(c)s.sil.classList.add(...c.split(' '));return s};
 const cyl=(x,y,R,z0,z1,b=1.2,c)=>{const s=solid(g),m=(q)=>circ(q,56).map(e=>({...e,u:e.u+x,v:e.v+y}));put(s,prism(P,F,m(R),m(Math.max(R-b,.1)),z0,z1));if(c)s.sil.classList.add(...c.split(' '));return s};
 const ring=(x,y,R,z,c='nf lo')=>mk('path',{class:c,d:poly(ringAt(P,circ(R,56).map(e=>({...e,u:e.u+x,v:e.v+y})),z))},g);
 const face=(x0,y0,x1,y1,z,r=1,c='nf lo')=>mk('path',{class:c,d:poly(ringAt(P,rings(x0,y0,x1,y1,r,.3)[0],z))},g);
 const ln=(L,c='nf lo')=>mk('path',{class:c,d:L.map(l=>open(l.map(p=>P(...p)))).join('')},g);
 const dots=(L,r=1,c='dot off')=>mk('path',{class:c,d:L.map(p=>{const[q,w]=P(...p);const t=r*k*1;return`M${(q-r).toFixed(1)} ${w.toFixed(1)}a${r} ${t} 0 1 0 ${2*r} 0a${r} ${t} 0 1 0 ${-2*r} 0Z`}).join('')},g);
 return{P,F,box,cyl,ring,face,ln,dots,g}};
window.HX=()=>({ctx,rng,grp});
const rng=(a,b,s)=>{const o=[];for(let i=a;i<=b+1e-6;i+=s)o.push(i);return o};
const grp=(svg,n)=>mk('g',{class:'part','data-part':n},svg);
const near=(P,x0,y0,x1,y1,z0,z1,g)=>mk('path',{class:'nf dash',d:[[x0,y1],[x1,y0],[x1,y1]].map(([x,y])=>seg(P(x,y,z0),P(x,y,z1))).join('')},g);

/* ── AI 칩을 층층이 뗀 그림 ── */
window.drawChip=(svg)=>{
 const S=2.02,pts=[[-100,-100,0],[100,100,0],[-100,100,0],[100,-100,0],[-24,-44,360],[24,44,360]];
 const A={};let c;const cx=280,cy=424;
 const on=n=>c=ctx(grp(svg,n),S,pts,cx,cy);
 const ZB=0,ZS=100,ZI=196,ZH=246,ZD=344;
 /* 보드 */
 on('board');
 c.box(-100,-100,100,100,-5,0,5,1.4);
 c.ln([[[-100,60,-2.5],[-100,60,-2.5]]]);
 for(const [x,y] of [[-90,-90],[90,-90],[-90,90],[90,90]]){c.ring(x,y,4,0);c.ring(x,y,2.3,0)}
 c.face(-52,-52,52,52,0,3);c.dots(rng(-46,46,6.57).flatMap(x=>rng(-46,46,6.57).map(y=>[x,y,0])),1.15);
 /* 배선 */
 c.ln(rng(-40,40,5).map(v=>[[v,-52,0],[v,-60,0],[v*1.35,-68,0],[v*1.35,-74,0]]).concat(rng(-40,40,5).map(v=>[[-52,v,0],[-60,v,0],[-68,v*1.35,0],[-74,v*1.35,0]])));
 /* 통신 칩과 커넥터 (먼 쪽) */
 for(const x of [-62,-22,18,58])c.box(x-14,-92,x+12,-78,0,7,1.5,.9);
 for(const y of [-56,-20,16,52])c.box(-92,y-13,-78,y+13,0,7,1.5,.9);
 /* 전력 부품: 앞쪽 두 변, 코일과 스위치 칩 */
 const pw=[];for(const v of rng(-66,66,16.5)){pw.push([v-6,60,v+6,72,8]);pw.push([v-5,76,v+5,85,2.6]);pw.push([60,v-6,72,v+6,8]);pw.push([76,v-5,85,v+5,2.6])}
 pw.sort((a,b)=>(a[0]+a[1])-(b[0]+b[1])).forEach(q=>{c.box(q[0],q[1],q[2],q[3],0,q[4],1.6,.9);if(q[4]>5)c.ring((q[0]+q[2])/2,(q[1]+q[3])/2,3.2,q[4])});
 A.board=c.P(79,20,2);A.comm=c.P(-85,-20,7);A.boardL=c.P(-20,80,2);
 /* 기판 */
 on('sub');near(c.P,-52,-52,52,52,ZB,ZS-6,c.g);
 c.box(-68,-68,68,68,ZS-6,ZS,4,1.2);
 c.ln([[ [-66,68,ZS-2.2],[66,68,ZS-2.2] ],[[68,66,ZS-2.2],[68,-66,ZS-2.2]],[[-66,68,ZS-4],[66,68,ZS-4]],[[68,66,ZS-4],[68,-66,ZS-4]]]);
 c.face(-46,-46,46,46,ZS,2);c.dots(rng(-41,41,5.86).flatMap(x=>rng(-41,41,5.86).map(y=>[x,y,ZS])),.95);
 const cp=[];for(const v of rng(-54,54,9)){cp.push([v-2.4,-60,v+2.4,-54]);cp.push([-60,v-2.4,-54,v+2.4]);cp.push([v-2.4,54,v+2.4,60]);cp.push([54,v-2.4,60,v+2.4])}
 cp.sort((a,b)=>(a[0]+a[1])-(b[0]+b[1])).forEach(q=>c.box(...q,ZS,ZS+2.4,.8,.5));
 A.sub=c.P(68,10,ZS-3);A.subL=c.P(10,68,ZS-3);
 /* 중간판 */
 on('inter');near(c.P,-44,-44,44,44,ZS,ZI-2.6,c.g);
 c.box(-46,-46,46,46,ZI-2.6,ZI,2,1);
 c.face(-20,-42,20,42,ZI,1);c.dots(rng(-17,17,3.4).flatMap(x=>rng(-39,39,3.4).map(y=>[x,y,ZI])),.62);
 for(const s of [-1,1])for(let i=0;i<4;i++){const y=-42+i*21.3,x=s<0?-43:24;c.face(x,y,x+19,y+20,ZI,1);c.dots(rng(x+3,x+16,3.25).flatMap(a=>rng(y+3,y+17,3.5).map(b=>[a,b,ZI])),.5)}
 A.inter=c.P(46,0,ZI-1);A.interL=c.P(-45,45,ZI-1);
 /* 메모리 8개. 가운데 칩 자리를 비운 채 떠 있음 */
 on('hbm');
 const hs=[];for(const s of [-1,1])for(let i=0;i<4;i++)hs.push([s<0?-43:24,-42+i*21.3]);
 hs.sort((a,b)=>(a[0]+a[1])-(b[0]+b[1])).forEach(([x,y])=>{
  mk('path',{class:'nf dash',d:seg(c.P(x+19,y+20,ZI),c.P(x+19,y+20,ZH))+seg(c.P(x,y+20,ZI),c.P(x,y+20,ZH))+seg(c.P(x+19,y,ZI),c.P(x+19,y,ZH))},c.g);
  c.box(x-.6,y-.6,x+19.6,y+20.6,ZH,ZH+2.2,1.2,.7);
  for(let k=0;k<8;k++)c.box(x,y,x+19,y+20,ZH+2.8+k*2.5,ZH+4.7+k*2.5,1.2,.7);
 });
 A.hbm=c.P(43,-20,ZH+12);A.hbmL=c.P(-30,42,ZH+12);
 /* 두뇌 칩 */
 on('die');
 mk('path',{class:'nf dash',d:[[-20,42],[20,42],[20,-42]].map(([x,y])=>seg(c.P(x,y,ZH+26),c.P(x,y,ZD))).join('')},c.g);
 c.box(-22,-44,22,44,ZD,ZD+3.4,1.4,.9);const z=ZD+3.4;
 for(const s of [-1,1]){for(let i=0;i<8;i++){const y=-41+i*10.35;for(let j=0;j<3;j++){const x=s<0?-20+j*5.6:3.2+j*5.6;c.face(x,y,x+5,y+9.4,z,.5);c.ln([[[x+1.2,y+3.1,z],[x+3.8,y+3.1,z]],[[x+1.2,y+6.2,z],[x+3.8,y+6.2,z]]])}}}
 c.ln([[[-1.6,-41,z],[-1.6,41,z]],[[1.6,-41,z],[1.6,41,z]]].concat(rng(-38,38,4).map(y=>[[-1.6,y,z],[1.6,y,z]])));
 A.die=c.P(22,-20,ZD+2);A.dieL=c.P(-8,44,ZD+2);A.dieT=c.P(-22,10,ZD+3);
 return A};

/* ── 설계 도구: 회로를 층마다 나눠 그린 도면 ── */
window.drawEda=svg=>{const c=ctx(grp(svg,'eda'),1.36,[[-36,-36,0],[36,36,0],[-36,36,0],[36,-36,0],[0,0,74]],110,100);
 const L=[0,24,48,72];L.forEach((z,i)=>{if(i)mk('path',{class:'nf dash',d:[[-34,34],[34,-34],[34,34]].map(([x,y])=>seg(c.P(x,y,L[i-1]+1.2),c.P(x,y,z))).join('')},c.g);
  c.box(-35,-35,35,35,z,z+1.2,1.4,.8);const t=z+1.2;
  if(i==0)for(const x of [-28,-9,10])for(const y of [-28,-9,10])c.face(x,y,x+17,y+17,t,1);
  if(i==1)c.ln(rng(-28,28,5.6).map((x,k)=>[[x,k%2?-28:-12,t],[x,k%3?28:8,t]]),'nf lo');
  if(i==2)c.ln(rng(-28,28,5.6).map((y,k)=>[[k%2?-28:-6,y,t],[k%3?28:12,y,t]]),'nf lo');
  if(i==3){c.face(-29,-29,-3,4,t,.8,'nf');c.face(1,-29,29,-10,t,.8,'nf');c.face(1,-6,29,29,t,.8,'nf');c.face(-29,8,-3,29,t,.8,'nf');
   c.ln([[[-29,-18,t],[-3,-18,t]],[[-29,-7,t],[-3,-7,t]],[[-16,-29,t],[-16,4,t]],[[15,-6,t],[15,29,t]],[[1,12,t],[29,12,t]],[[-20,8,t],[-20,29,t]],[[-11,8,t],[-11,29,t]]])}})};

/* ── 휴대폰을 뗀 그림 ── */
window.drawPhone=svg=>{let c;const pts=[[-24,-46,0],[24,46,0],[-24,46,0],[24,-46,0],[-24,-46,54],[24,46,54]];
 const on=()=>c=ctx(grp(svg,'phone'),1.6,pts,100,84);on();
 c.box(-24,-46,24,46,0,5,7,1.2);c.face(-20,6,20,41,5,2);c.ln([[[-14,12,5],[14,12,5]]]);
 c.box(-19,-40,-3,-24,5,10,3,1);c.ring(-11,-32,4.6,10);
 for(const q of [[2,-41,18,-26,5,7],[2,-22,11,-13,5,7],[13,-22,20,-10,5,6.6],[-18,-19,-3,-6,5,7]])c.box(q[0],q[1],q[2],q[3],q[4],q[5],1,.7);
 c.ln([[[-24,46,6],[-24,46,40]],[[24,46,6],[24,46,40]],[[24,-46,6],[24,-46,40]]],'nf dash');
 c.box(-24,-46,24,46,42,45,7,1.2);c.face(-21.5,-43.5,21.5,43.5,45,5);};

/* ── 여러 방이 붙은 공정 장비 ── */
window.drawTool=svg=>{const c=ctx(grp(svg,'tool'),1.36,[[-62,-62,0],[62,62,0],[-62,62,0],[62,-62,0],[0,0,40]],112,94);
 const oct=(R,z0,z1)=>c.cyl(0,0,R,z0,z1,1.4);
 const L=[];const ch=(a,r=17)=>{const t=a*Math.PI/180;return[Math.cos(t)*43,Math.sin(t)*43,r]};
 const all=[180,235,290,125].map(a=>ch(a));const back=all.concat([ch(345)]);
 back.sort((a,b)=>(a[0]+a[1])-(b[0]+b[1]));
 const chamber=([x,y,r])=>{c.cyl(x,y,r,0,9,1.2);c.cyl(x,y,r-2,9,24,1.2);c.cyl(x,y,r-7,24,30,1);c.cyl(x,y,2.4,30,37,.6)};
 back.filter(p=>p[0]+p[1]<0).forEach(chamber);
 oct(27,0,17);c.ring(0,0,21,17);
 c.ln([[[0,0,17.2],[-9,3,17.2],[-15,-8,17.2]]],'nf');c.ring(0,0,3,17.2,'');c.ring(-15,-8,6.5,17.2,'nf');
 back.filter(p=>p[0]+p[1]>=0).forEach(chamber);
 /* 앞쪽 웨이퍼 넣는 곳 */
 c.box(16,20,62,38,0,24,2,1.1);
 for(const x of [17,33,49]){c.box(x,40,x+13,54,0,9,1.5,.9);c.box(x+1,41,x+12,53,9,20,2,1);c.ln([12,14.5,17].map(z=>[[x+2.5,53,z],[x+10.5,53,z]]))}};

/* ── 장비 속 부품: 샤워헤드, 링, 웨이퍼 받침 ── */
window.drawInside=svg=>{const c=ctx(grp(svg,'inside'),1.36,[[-34,-34,0],[34,34,0],[-34,34,0],[34,-34,0],[0,0,100]],110,100);
 c.cyl(0,0,7,-6,10,1);c.cyl(0,0,33,10,15,1.2);c.cyl(0,0,26,15,20,1.2);
 for(const r of [6,12,18])c.ring(0,0,r,20);c.dots([[0,0,20]].concat(rng(0,330,30).map(a=>[22*Math.cos(a*Math.PI/180),22*Math.sin(a*Math.PI/180),20])),1);
 c.ln([[[0,33,16],[0,33,44]],[[33,0,16],[33,0,44]]],'nf dash');
 c.cyl(0,0,33,44,48,1);c.ring(0,0,25,48,'');c.ring(0,0,23.6,48);
 c.ln([[[0,33,49],[0,33,74]],[[33,0,49],[33,0,74]]],'nf dash');
 c.cyl(0,0,33,74,80,1.2);const d=[];for(let r=5;r<=29;r+=4.8){const n=Math.round(r*1.35);for(let i=0;i<n;i++){const a=i/n*6.2832;d.push([r*Math.cos(a),r*Math.sin(a),80])}}c.dots(d,.75);
 c.cyl(0,0,5,80,92,1);};

/* ── 소재와 마스크 ── */
window.drawMat=svg=>{const c=ctx(grp(svg,'mat'),1.36,[[-56,-50,0],[58,54,0],[-56,54,0],[58,-50,0],[-30,-30,58]],110,96);
 /* 가스 통 */
 for(const [x,y] of [[-46,-30],[-28,-44]]){c.cyl(x,y,9,0,40,1.2);c.cyl(x,y,5.4,40,45,1);c.cyl(x,y,2.2,45,51,.6);c.box(x-4,y-1.2,x+4,y+1.2,51,53,.6,.4)}
 /* 약품 통 */
 c.cyl(6,-32,13,0,26,1.4);c.ring(6,-32,13,9,'nf lo');c.cyl(2,-32,2.6,26,29,.7);
 /* 웨이퍼 */
 c.cyl(-24,24,25,0,1.6,1);const g=[];for(let x=-20;x<=20;x+=5){const h=Math.sqrt(23*23-x*x);g.push([[-24+x,24-h,1.6],[-24+x,24+h,1.6]]);g.push([[-24-h,24+x,1.6],[-24+h,24+x,1.6]])}c.ln(g);
 /* 마스크 */
 c.box(14,-4,56,38,0,4,1,.8);c.face(19,1,51,33,4,.6);
 const m=[];for(let i=0;i<7;i++)m.push([[22,4+i*4.2,4],[31,4+i*4.2,4],[31,6+i*4.2,4],[i%2?40:47,6+i*4.2,4]]);c.ln(m);};

/* ── 바늘로 짚어 보는 시험 ── */
window.drawTest=svg=>{const c=ctx(grp(svg,'test'),1.36,[[-40,-40,0],[40,40,0],[-40,40,0],[40,-40,0],[0,0,78]],110,96);
 c.cyl(0,0,40,-7,0,1.3);c.cyl(0,0,33,1,2.6,1);const g=[];for(let x=-27;x<=27;x+=6){const h=Math.sqrt(31*31-x*x);g.push([[x,-h,2.6],[x,h,2.6]]);g.push([[-h,x,2.6],[h,x,2.6]])}c.ln(g);
 c.face(-9,-9,9,9,2.6,.5,'nf');
 const n=[];for(const a of rng(-8,8,4)){n.push([[a*.9,8,3],[a*1.5,14,46]]);n.push([[8,a*.9,3],[14,a*1.5,46]])}c.ln(n,'nf');
 c.cyl(0,0,38,46,51,1.2);c.box(-15,-15,15,15,51,57,1.5,1);c.ring(0,0,33,51);
 c.dots(rng(0,345,15).map(a=>[35.5*Math.cos(a*Math.PI/180),35.5*Math.sin(a*Math.PI/180),51]),.8);
 c.face(-10,-10,10,10,57,1);};
})();
/* ── 메모리 확대: 층을 벌린 HBM 과 SSD ── */
window.drawHbm=svg=>{const {ctx,rng,grp}=HX(),{seg,mk}=HL,c=ctx(grp(svg,'z'),2.15,[[-46,-46,0],[46,46,0],[-46,46,0],[46,-46,0],[0,0,196]],170,262),A={};
 c.box(-46,-46,46,46,-5,0,3,1.2);c.dots(rng(-40,40,5.7).flatMap(x=>rng(-40,40,5.7).map(y=>[x,y,0])),1);
 const lay=(z,h,a)=>{mk('path',{class:'nf dash',d:[[-a,a],[a,-a],[a,a]].map(([x,y])=>seg(c.P(x,y,z-18),c.P(x,y,z))).join('')},c.g);c.box(-a,-a,a,a,z,z+h,2,1);
  c.dots(rng(-8,8,4).flatMap(x=>rng(-26,26,4).map(y=>[x,y,z+h])),1.05);for(const s of [-1,1])for(const y of [-29,-9,11]){const x=s<0?-31:12;c.face(x,y,x+19,y+18,z+h,1);c.ln([[[x+3,y+6,z+h],[x+16,y+6,z+h]],[[x+3,y+12,z+h],[x+16,y+12,z+h]]])}};
 lay(20,5,37);A.base=c.P(37,-20,22);const Z=rng(0,7,1).map(i=>44+i*20.5);Z.forEach((z,i)=>lay(z,2.6,34));A.dram=c.P(34,-20,Z[6]+1);A.tsv=c.P(0,26,Z[7]+2.6);
 return A};
window.drawSsd=svg=>{const {ctx,rng,grp}=HX(),c=ctx(grp(svg,'z'),1.9,[[-76,-14,0],[76,14,0],[-76,14,0],[76,-14,0],[0,0,8]],170,90);
 c.box(-76,-14,76,14,0,2.4,1.6,.7);c.box(-72,-11,-54,11,2.4,5.4,1,.6);c.box(-50,-10,-34,10,2.4,6.4,1,.6);for(const x of [-28,6])c.box(x,-12,x+30,12,2.4,6.8,1.2,.7);c.ln(rng(-12,12,1.7).filter(y=>y<4||y>7).map(y=>[[70,y,2.5],[75.4,y,2.5]]));for(const y of [-9,-5,-1,3,7])c.box(41,y,44.5,y+2.4,2.4,4,.4,.3);c.box(48,-9,62,5,2.4,5,.8,.5);};
;
/* 방산 그림. 겉모양만, 실제 기종을 베끼지 않은 일반 모양 */
(()=>{
const {hull,poly,open,mk,seg,circ,ringAt,fillet}=HL,{ctx,rng,grp}=HX();
/* 여러 조각을 한 덩어리로: 선을 먼저, 바탕색을 그 위에 */
const kit=(svg,name,S,pts,cx,cy,az=45,k=.5)=>{const g=mk('g',{},svg.tagName=='g'?svg:grp(svg,name)),c=ctx(g,S,pts,cx,cy,az,k),P=c.P;
 c.uni=(ps)=>{const a=mk('path',{class:'nf sil two',d:ps.map(poly).join('')},g);mk('path',{class:'fo',d:ps.map(poly).join('')},g);return a};
 c.h3=(p)=>hull(p.map(q=>P(...q)));
 c.oval=(x,y,z,a,b,ax='x',n=28)=>rng(0,n-1,1).map(i=>{const t=i/n*6.28319,u=Math.cos(t)*a,v=Math.sin(t)*b;return ax=='x'?[x,y+u,z+v]:ax=='y'?[x+u,y,z+v]:[x+u,y+v,z]});
 c.loft=(L,ax='x')=>L.slice(1).map((s,i)=>hull(c.oval(...L[i],ax).concat(c.oval(...s,ax)).map(q=>P(...q))));
 c.slab=(p,z0,z1)=>c.h3(p.flatMap(([x,y])=>[[x,y,z0],[x,y,z1]]));
 c.path=(p,cl='nf lo',close)=>mk('path',{class:cl,d:(close?poly:open)(p.map(q=>P(...q)))},g);
 c.o=(x,y,z,a,b,ax,cl='nf lo')=>c.path(c.oval(x,y,z,a,b,ax),cl,1);
 c.sub=()=>c;return c};

const fighter=(svg,S,cx,cy)=>{const c=kit(svg,'air',S,[[50,0,0],[-54,0,0],[-24,42,0],[-24,-42,0],[-46,0,30]],cx,cy,38,.52);
 const w=s=>{c.uni([c.slab([[16,6*s],[-12,39*s],[-22,39*s],[-24,6*s]],10,11.2)]);c.path([[-10,37*s,11.2],[-19,37*s,11.2],[-20.5,8*s,11.2]]);c.path([[-20.8,20*s,11.2],[-24,20*s,11.2]])},t=s=>c.uni([c.slab([[-32,4*s],[-45,21*s],[-52,21*s],[-50,4*s]],9.6,10.6)]);
 const fin=s=>{c.uni([c.h3([[-24,4.5*s,13],[-40,9*s,31],[-48,9*s,31],[-47,4.5*s,13],[-24,5.4*s,13],[-40,9.8*s,31]])]);c.path([[-42,8*s,28],[-46.5,8.1*s,28],[-45.5,5*s,14.5]])};
 w(-1);t(-1);
 c.uni(c.loft([[50,0,10,.2,.2],[42,0,10.4,1.8,1.6],[30,0,11,4,3.8],[14,0,11,7.4,4.6],[-18,0,11,8,4.6],[-38,0,11,7,4],[-48,0,11,5.6,3.4]]));
 fin(-1);
 c.uni(c.loft([[33,0,13.4,.6,.5],[26,0,14.6,2.4,2.6],[16,0,15,2.7,2.9],[4,0,14.4,1.2,1]]));c.path(rng(0,3.2,.4).map(t=>[24,2.5*Math.cos(t),14.8+2.7*Math.sin(t)]));
 c.uni([c.h3([[20,7,7.4],[20,10,8.4],[20,7,14],[20,10,13],[2,7,7.4],[2,9,8.4],[2,7,14],[2,9,13]])]);c.path([[20,7,7.4],[20,10,8.4],[20,10,13],[20,7,14]],'nf',1);
 w(1);t(1);fin(1);
 c.path([[42,0,12],[34,0,14]]);c.path([[2,0,15.4],[-40,0,15]]);return c};

const drone=(svg,S,cx,cy)=>{const c=kit(svg,'uav',S,[[32,0,0],[-34,0,0],[0,52,0],[0,-52,0]],cx,cy,32,.52);
 const w=s=>{c.uni([c.slab([[5,2*s],[1,54*s],[-4,54*s],[-7,2*s]],11,11.8)]);c.path([[-1.5,50*s,11.8],[-4,6*s,11.8]])};
 const t=s=>c.uni([c.h3([[-24,1*s,11],[-32,13*s,20],[-37,13*s,20],[-33,1*s,11],[-24,1.6*s,11]])]);
 w(-1);t(-1);
 c.uni(c.loft([[31,0,11.6,.6,.6],[28,0,11.8,2.8,3],[20,0,11.8,3.7,3.8],[8,0,10.8,3,2.9],[-28,0,10.6,2,2],[-34,0,10.6,1.2,1.2]]));
 c.uni(c.loft([[24,0,6.4,1.8,1.8],[21,0,6.4,1.8,1.8]]));c.o(24,0,6.4,.9,.9);
 c.o(-35,0,10.6,6,6,'x','nf lo');c.path([[-35,0,4.8],[-35,0,16.4]],'nf');
 w(1);t(1);return c};

const satl=(svg,S,cx,cy)=>{const c=kit(svg,'space',S,[[-14,-74,0],[14,74,0],[14,-74,0],[-14,74,0],[0,0,40]],cx,cy,45,.5);
 const wing=(a,b)=>{c.box(-13,a,13,b,14,15,1,.6);c.ln(rng(a+8,b-4,7.6).map(y=>[[-12,y,15],[12,y,15]]).concat([[[-4.3,a+1,15],[-4.3,b-1,15]],[[4.3,a+1,15],[4.3,b-1,15]]]))};
 wing(-72,-22);c.path([[0,-22,14.6],[0,-11,14.6]],'nf');
 c.box(-11,-11,11,11,0,28,2,1.1);c.ln([[[11,-8,9],[11,8,9]],[[11,-8,19],[11,8,19]],[[-8,11,19],[8,11,19]]]);
 c.path([[0,11,14.6],[0,22,14.6]],'nf');
 c.cyl(-3,-3,1.6,28,33,.5);c.uni(c.loft([[-3,-3,33,2,2],[-3,-3,35,7,7],[-3,-3,38,10.5,10.5]],'z'));c.o(-3,-3,38,10.5,10.5,'z','');c.o(-3,-3,37,6,6,'z');c.path([[-3,-3,36],[-3,-3,44]],'nf');
 c.cyl(7,6,1.8,28,32,.5);wing(22,72);return c};

const rocket=(svg,S,cx,cy)=>{const c=kit(svg,'space',S,[[-12,-12,0],[12,12,0],[0,0,128]],cx,cy,45,.4);
 for(const [x,y] of [[-3.6,-3.6],[3.6,-3.6],[-3.6,3.6],[3.6,3.6]])c.uni(c.loft([[x,y,-7,2.8,2.8],[x,y,0,1.5,1.5]],'z'));
 c.cyl(0,0,8,0,70,.01);c.ln([]);for(const z of [8,34,66])c.path(rng(-.78,2.36,.15).map(t=>[8*Math.cos(t),8*Math.sin(t),z]));
 c.uni(c.loft([[0,0,70,8,8],[0,0,74,7,7],[0,0,94,7,7]],'z'));c.path(rng(-.78,2.36,.15).map(t=>[7*Math.cos(t),7*Math.sin(t),76]),'nf');
 c.uni(c.loft([[0,0,94,7,7],[0,0,97,8.6,8.6],[0,0,112,8.6,8.6],[0,0,120,6.4,6.4],[0,0,126,3,3],[0,0,128,.4,.4]],'z'));c.path([[6.1,6.1,97],[6.1,6.1,112],[4.5,4.5,120],[0,0,128]]);c.path(rng(-.78,2.36,.15).map(t=>[8.6*Math.cos(t),8.6*Math.sin(t),97]));
 return c};

const wheel=(c,x,y,z,r)=>{c.uni([c.oval(x,y-3,z,r,r,'y'),c.oval(x,y,z,r,r,'y')].map(q=>q).reduce((a,b)=>[HL.hull(a.concat(b).map(p=>c.P(...p)))]));c.o(x,y,z,r*.5,r*.5,'y')};

const tank=(svg,S,cx,cy)=>{const c=kit(svg,'land',S,[[56,0,0],[-38,0,0],[0,20,0],[0,-20,0],[0,0,28]],cx,cy,40,.48);
 c.uni([c.h3([[36,-19,8],[30,-19,2],[-30,-19,2],[-37,-19,8],[-34,-19,13],[33,-19,13],[36,-11,8],[-37,-11,8],[-34,-11,13],[33,-11,13]])]);
 c.uni([c.h3([[36,-12,9],[28,-12,15],[-35,-12,15],[-36,-12,5],[36,12,9],[28,12,15],[-35,12,15],[-36,12,5],[30,12,4]])]);
 for(const x of rng(-29,29,9.6))wheel(c,x,19,5,4.4);
 c.uni([c.h3([[37,12,10],[37,19.5,10],[30,19.5,14],[30,12,14],[-36,12,14],[-36,19.5,14],[-37,19.5,7.4],[34,19.5,7.4]])]);c.path([[34,19.5,7.4],[37,19.5,10],[30,19.5,14],[-36,19.5,14]]);for(const x of [-22,-8,6,20])c.path([[x,19.5,7.4],[x,19.5,14]]);
 c.path([[28,-11,15],[28,12,15]]);c.ln(rng(-33,-24,3).map(x=>[[x,-9,15],[x,9,15]]));
 c.uni(c.loft([[8,0,20,1.7,1.7],[30,0,20.4,1.5,1.5]]));c.uni(c.loft([[30,0,20.4,2.1,2.1],[37,0,20.6,2.1,2.1]]));c.uni(c.loft([[37,0,20.6,1.3,1.3],[56,0,21,1.2,1.2]]));c.o(56,0,21,1.2,1.2,'x','');
 c.uni([c.h3([[14,-5,16],[2,-14,16],[-20,-12,16],[-22,12,16],[2,14,16],[14,5,16],[9,-5,24],[0,-11,24],[-20,-9,24],[-20,9,24],[0,11,24],[9,5,24]])]);c.path([[9,-5,24],[0,-11,24],[-20,-9,24],[-20,9,24],[0,11,24],[9,5,24]],'nf lo',1);c.path([[14,5,16],[9,5,24]]);
 c.cyl(-8,4,4,24,26.4,.8);c.cyl(-7,-5,3,24,27,.8);c.box(1,-8,5,-5,24,26.6,.6,.4);c.path([[-19,-8,24],[-19,-8,42]],'nf');return c};

const launcher=(svg,S,cx,cy)=>{const c=kit(svg,'mis',S,[[44,0,0],[-44,0,0],[0,14,0],[0,-14,0],[-30,0,54]],cx,cy,40,.48);
 for(const x of [-32,-21,8,30])wheel(c,x,-8,4.6,4.6);
 c.box(-40,-10,42,10,7,11,1.4,.8);for(const x of [-32,-21,8,30])wheel(c,x,11,4.6,4.6);
 c.uni([c.h3([[26,-10,11],[26,10,11],[43,-10,11],[43,10,11],[26,-10,25],[26,10,25],[36,-10,25],[36,10,25],[43,-10,17],[43,10,17]])]);c.path([[36,-9,24.4],[42.4,-9,17.4],[42.4,9,17.4],[36,9,24.4]],'nf lo',1);c.path([[29,10,17],[29,10,23],[35.6,10,23],[39.4,10,17]],'nf lo',1);
 c.box(12,-9,23,9,11,20,1,.7);
 /* 비스듬히 세운 발사관 네 개 */
 const A=[-34,13],d=[.62,.785],L=48,n=[-.785,.62];const tube=(y,h)=>{const o=[A[0]+n[0]*h,A[1]+n[1]*h],q=(s,e,f)=>[o[0]+d[0]*s+n[0]*f,y+e,o[1]+d[1]*s+n[1]*f];const R=(s,r)=>rng(0,23,1).map(i=>{const t=i/24*6.283;return q(s,Math.cos(t)*r,Math.sin(t)*r)});
  c.uni([HL.hull(R(0,4).concat(R(L,4)).map(p=>c.P(...p)))]);for(const s of [6,L-5])c.path(rng(0,23,1).map(i=>{const t=i/24*6.283;return q(s,Math.cos(t)*4,Math.sin(t)*4)}).filter((p,i)=>i<=9||i>=21).sort((a,b)=>0).slice(0,10));c.path(R(L,4),'',1);c.path(R(L,2.6),'nf lo',1)};
 c.uni([c.h3([[-6,-7,11],[-6,7,11],[-2,-7,11],[-2,7,11],[-12,-7,30],[-12,7,30],[-9,-7,30],[-9,7,30]])]);
 tube(-5,0);tube(-5,9);tube(5,0);tube(5,9);c.P0=c.P(2,5,62);return c};

const missile=(svg,S,cx,cy)=>{const c=kit(svg,'mis',S,[[0,0,0],[0,0,60]],cx,cy,40,.48),d=[.62,.785],q=s=>[d[0]*s,0,d[1]*s];const R=(s,r)=>rng(0,17,1).map(i=>{const t=i/18*6.283;return[d[0]*s-d[1]*Math.sin(t)*r,Math.cos(t)*r,d[1]*s+d[0]*Math.sin(t)*r]});const LL=[[0,1.8],[8,2.5],[44,2.5],[52,1.8],[58,.2]];
 const fin=(s,l,h,e)=>c.uni([c.h3([[...q(s)].map((v,i)=>i==1?2*e:v),[...q(s+l)].map((v,i)=>i==1?2*e:v),[...q(s+l*.4)].map((v,i)=>i==1?h*e:v),[...q(s)].map((v,i)=>i==1?h*e:v)])]);
 fin(1,10,9,-1);fin(30,9,7,-1);c.uni(LL.slice(1).map((s,i)=>HL.hull(R(...LL[i]).concat(R(...s)).map(p=>c.P(...p)))));fin(1,10,9,1);fin(30,9,7,1);return c};

const radar=(svg,S,cx,cy)=>{const c=kit(svg,'rad',S,[[-26,0,0],[26,0,0],[0,16,0],[0,-16,0],[0,0,56]],cx,cy,50,.48);
 for(const y of [-14,14])for(const x of [-24,24])c.box(x-2.4,y-2.4,x+2.4,y+2.4,0,1.4,.6,.4);
 for(const x of [-14,-4])wheel(c,x,-9,4,4);c.box(-26,-11,26,11,6,10,1.4,.8);for(const x of [-14,-4])wheel(c,x,11,4,4);
 c.box(-24,-8,-10,8,10,20,1,.7);c.cyl(6,-1,6,10,15,.9);
 const y=(z)=>4-(z-16)*.3,F=(x,z)=>[x,y(z),z];c.uni([c.h3([[-14,y(16),16],[26,y(16),16],[-14,y(54),54],[26,y(54),54],[-14,y(16)-5,16],[26,y(16)-5,16],[-14,y(54)-5,54],[26,y(54)-5,54]])]);
 c.path([F(-14,16),F(26,16),F(26,54),F(-14,54)],'nf',1);c.path([F(-11.5,18.5),F(23.5,18.5),F(23.5,51.5),F(-11.5,51.5)],'nf lo',1);
 c.dots(rng(-9.6,21.8,3.14).flatMap(x=>rng(20.4,50,2.96).map(z=>F(x,z))),.8);return c};

const ship=(svg,S,cx,cy)=>{const c=kit(svg,'sea',S,[[76,0,0],[-70,0,0],[0,12,0],[0,-12,0],[0,0,46]],cx,cy,34,.42);
 const dk=[[78,0],[58,6],[30,10.5],[-40,11],[-68,9]],wl=[[68,0],[50,4],[26,8],[-40,9.4],[-66,7.6]];const m=a=>a.concat(a.slice().reverse().map(([x,y])=>[x,-y]));
 for(const [a,b,y] of [[-74,-10,17],[14,62,13],[-60,-30,22],[-10,24,20]])c.path([[a,y,0],[b,y,0]]);
 c.uni([c.h3(m(wl).map(([x,y])=>[x,y,0]).concat(m(dk).map(([x,y])=>[x,y,11])))]);c.path(m(dk).map(([x,y])=>[x*.975,y*.92,11]),'nf lo',1);c.path(wl.map(([x,y])=>[x,y*1.05,3]));
 c.cyl(52,0,3.6,11,14.6,.7);c.uni(c.loft([[54,0,13.6,.7,.7],[63,0,15.4,.5,.5]]));
 const cells=[];for(const x of rng(34,44,3.4))for(const y of [-3.4,0,3.4])cells.push([x,y]);cells.forEach(([x,y])=>c.face(x-1.4,y-1.4,x+1.4,y+1.4,11,.3));
 const blk=(x0,x1,y,z0,z1,t)=>{c.uni([c.h3([[x0,-y,z0],[x1,-y,z0],[x0,y,z0],[x1,y,z0],[x0+t,-y+t,z1],[x1-t,-y+t,z1],[x0+t,y-t,z1],[x1-t,y-t,z1]])]);c.path([[x0+t,y-t,z1],[x1-t,y-t,z1],[x1-t,-y+t,z1]]);c.path([[x1,y,z0],[x1-t,y-t,z1]])};
 c.o(-55,0,11,7,7,'z');c.path([[-58,-2,11],[-58,2,11]]);c.path([[-52,-2,11],[-52,2,11]]);c.path([[-58,0,11],[-52,0,11]]);
 blk(-42,-20,9,11,22,1.4);c.path([[-42,-6,12],[-42,-6,20],[-42,6,20],[-42,6,12]]);blk(-34,-24,4,22,30,1);c.o(-29,0,30,2.2,1.6,'z');
 blk(-16,-6,5,11,26,1);
 blk(-6,28,9.6,11,23,1.6);blk(4,24,7,23,32,2.4);c.path([[21.6,-3.4,30],[22.6,-3.8,27.4],[22.6,3.8,27.4],[21.6,3.4,30]],'nf lo',1);c.path([[11,5.4,31],[12,6.2,26],[17,6.2,26],[17,5.4,31]],'nf lo',1);
 c.uni([c.h3([[9,-2.4,32],[15,-2.4,32],[9,2.4,32],[15,2.4,32],[11,-.8,46],[13,-.8,46],[11,.8,46],[13,.8,46]])]);c.path([[12,-6,41],[12,6,41]],'nf');c.path([[12,0,46],[12,0,52]],'nf');c.uni(c.loft([[18,-4,32,1.8,1.8],[18,-4,34.4,1.8,1.8],[18,-4,35.6,.6,.6]],'z'));return c};

const sub=(svg,S,cx,cy)=>{const c=kit(svg,'sea',S,[[66,0,0],[-70,0,0],[0,9,0],[0,-9,0],[0,0,26]],cx,cy,34,.42);
 c.uni([c.slab([[-54,-2],[-60,-16],[-66,-16],[-64,-2]],8.4,9.4)]);
 c.uni(c.loft([[-70,0,9,1,1],[-58,0,9,4.4,4.4],[-40,0,9,8.4,8.4],[40,0,9,8.4,8.4],[54,0,9,7.2,7.2],[62,0,9,4.4,4.4],[66,0,9,.8,.8]]));
 c.uni([c.h3([[-54,0,12],[-62,0,24],[-68,0,24],[-66,0,11],[-56,1,12],[-62,1,24]])]);
 c.uni([c.slab([[-54,2],[-60,16],[-66,16],[-64,2]],8.4,9.4)]);c.o(-71,0,9,6,6,'x','nf lo');
 for(const x of [-34,44])c.path(rng(-.9,1.9,.2).map(t=>[x,8.4*Math.cos(t),9+8.4*Math.sin(t)]));c.path([[-30,0,17.4],[8,0,17.4]]);for(const x of rng(-26,-2,6))c.o(x,1.6,17.3,1.8,1.6,'z');
 c.uni([c.slab([[34,2],[26,16],[20,16],[20,2]],11,12)]);
 c.uni([c.h3([[30,0,16],[26,3,16],[12,2.4,16],[10,0,16],[12,-2.4,16],[26,-3,16],[28,0,27],[25,2.4,27],[13,2,27],[11,0,27],[13,-2,27],[25,-2.4,27]])]);c.path([[28,0,27],[25,2.4,27],[13,2,27],[11,0,27],[13,-2,27],[25,-2.4,27]],'nf lo',1);c.path([[22,0,27],[22,0,35]],'nf');c.path([[18,0,27],[18,0,32]],'nf');return c};

window.KIT={kit,satl,rocket,wheel};
window.drawDef=svg=>{const A={},L=(y)=>mk('path',{class:'nf lo',d:`M0 ${y}H560`},svg);
 let c=satl(svg,1.7,140,118);A.space=c.P(-13,-60,15);A.spaceL=c.P(13,60,14.5);
 rocket(svg,1.5,318,128);
 c=fighter(svg,2.9,215,350);A.air=c.P(-17,-39,10);A.airL=c.P(-20,39,10.6);
 c=drone(svg,2.3,452,215);A.uav=c.P(-1,-54,11.4);
 c=launcher(svg,2.1,130,625);A.misL=c.P(-40,0,12);A.mis=c.P(42,0,20);
 c=radar(svg,2.1,440,640);A.rad=c.P(26,-6,40);
 c=missile(svg,2,410,440);A.misT=c.P(36,0,45.5);
 c=tank(svg,2.7,265,812);A.land=c.P(36,-8,10);A.landL=c.P(-37,15,8);
 c=ship(svg,2.55,280,1002);A.sea=c.P(70,-3,8);A.seaL=c.P(-68,8,6);
 sub(svg,2.3,300,1140);return A};
window.drawEngine=svg=>{const c=kit(svg,'eng',1.75,[[34,0,0],[-44,0,0],[0,22,0],[0,-22,0],[0,0,24],[0,0,-24]],110,96,36,.42);
 c.uni(c.loft([[-44,0,0,.6,.6],[-28,0,0,6,6]]));c.uni(c.loft([[-30,0,0,9,9],[-12,0,0,13,13],[4,0,0,14,14]]));for(const x of [-26,-20,-14])c.path(rng(-.6,1.9,.15).map(t=>{const r=x<-20?10:x<-15?11.4:12.6;return[x,r*Math.cos(t),r*Math.sin(t)]}));
 c.uni(c.loft([[-6,0,0,19,19],[8,0,0,23,23],[26,0,0,23,23],[32,0,0,21,21]]));c.path(rng(-.6,1.9,.12).map(t=>[4,22*Math.cos(t),22*Math.sin(t)]));
 c.o(32,0,0,21,21,'x','');c.o(31,0,0,18.6,18.6,'x','nf');
 for(let i=0;i<22;i++){const t=i/22*6.283;c.path([[30,5*Math.cos(t),5*Math.sin(t)],[30,12*Math.cos(t+.16),12*Math.sin(t+.16)],[30,18.4*Math.cos(t+.2),18.4*Math.sin(t+.2)]])}
 c.uni(c.loft([[29,0,0,5,5],[33,0,0,3.4,3.4],[36,0,0,.6,.6]]));return c};
window.drawRepair=svg=>{const c=kit(svg,'fix',1.45,[[-40,-34,0],[44,38,0],[-40,38,0],[44,-34,0],[0,0,46]],110,98);
 c.box(-40,-34,2,-6,0,20,1.4,.9);c.ln([[[-38,-6,7],[0,-6,7]],[[-38,-6,13],[0,-6,13]],[[2,-32,7],[2,-8,7]],[[2,-32,13],[2,-8,13]]]);c.box(-36,-31,-14,-9,20,36,1.4,.9);c.ln([[[-34,-9,28],[-16,-9,28]],[[-14,-29,28],[-14,-11,28]]]);
 for(const y of [6,30]){c.uni([HL.hull(c.oval(16,y-9,18,18,18,'y').concat(c.oval(16,y,18,18,18,'y')).map(p=>c.P(...p)))]);c.o(16,y,18,18,18,'y','');c.o(16,y,18,10,10,'y','nf');c.o(16,y,18,3,3,'y','nf');for(let i=0;i<8;i++){const t=i*.7854;c.o(16+6.6*Math.cos(t),y,18+6.6*Math.sin(t),1.3,1.3,'y')}if(y==6)c.uni(c.loft([[16,6,18,3,3],[16,21,18,3,3]],'y'))}return c};
window.drawBase=svg=>{const c=kit(svg,'base',1.4,[[-44,-34,0],[44,34,0],[-44,34,0],[44,-34,0],[0,0,56]],110,102);
 c.box(-42,-34,18,-14,0,20,1,.8);c.ln(rng(-38,14,4).map(x=>[[x,-14,2],[x,-14,18]]).concat([[[18,-24,2],[18,-24,18]]]));
 c.cyl(32,-26,2,0,54,.4);c.path([[32,-26,54],[32,-26,64]],'nf');c.box(26,-32,38,-20,0,3,1,.6);for(const z of [36,46])c.box(28,-24,36,-22,z,z+7,.5,.3);
 c.box(-42,2,-6,26,0,18,1,.8);c.ln([[[-36,26,2],[-36,26,15],[-28,26,15],[-28,26,2]],[[-22,26,8],[-22,26,14],[-12,26,14],[-12,26,8],[-22,26,8]]]);
 for(const x of [6,16,26]){c.box(x,8,x+8,26,0,26,.8,.6);c.ln(rng(4,23,3.8).map(z=>[[x+1.4,26,z],[x+6.6,26,z]]))}return c};
})();
;
/* 우주 그림. 모두 겉모양만 그린 일반적인 모습 */
(()=>{
const {hull,poly,open,mk,seg,rrect}=HL,{rng}=HX(),{kit}=KIT,F=window.SPACE={};
const wing=(c,x0,x1,a,b,z,n=6)=>{c.box(x0,a,x1,b,z,z+1,1,.5);const m=(x0+x1)/2,s=(b-a)/n;c.ln(rng(a+s,b-s+.01,s).map(y=>[[x0+1,y,z+1],[x1-1,y,z+1]]).concat([[[m,a+1,z+1],[m,b-1,z+1]]]))};
const cylx=(c,x0,x1,y,z,r,r2=r)=>{c.uni(c.loft([[x0,y,z,r,r],[x1,y,z,r2,r2]]));c.o(x1,y,z,r2,r2,'x','')};
/* 발사장: 로켓과 탑 */
F.pad=s=>{const c=kit(s,'p',1.9,[[-46,-40,0],[46,44,0],[-46,44,0],[46,-40,0],[0,0,150]],190,182,45,.42);
 c.box(-46,-40,46,44,-4,0,3,1.2);c.ln([[[-46,20,0],[-14,14,0]],[[-46,32,0],[-14,26,0]]]);
 /* 탑: 기둥 넷과 엇갈린 살 */
 const X0=-34,X1=-20,Y0=-20,Y1=-6;for(const [x,y] of [[X0,Y0],[X1,Y0],[X0,Y1]])c.path([[x,y,0],[x,y,140]],'nf');const lv=rng(0,130,10);c.ln(lv.flatMap(z=>[[[X0,Y1,z],[X1,Y1,z+10]],[[X1,Y1,z],[X0,Y1,z+10]],[[X1,Y0,z],[X1,Y1,z+10]],[[X1,Y1,z],[X1,Y0,z+10]]]));for(const z of rng(0,140,20))c.path([[X0,Y1,z],[X1,Y1,z],[X1,Y0,z]],'nf');c.path([[X1,Y1,0],[X1,Y1,140]],'nf');c.path([[X0,Y0,140],[X1,Y0,140],[X1,Y1,140],[X0,Y1,140]],'',1);c.path([[-27,-13,140],[-27,-13,166]],'nf');
 c.box(-6,-4,22,24,0,9,3,1.2);
 const a=[8,10];for(const z of [48,92,118]){c.uni([c.h3([[X1,-10,z],[X1,-7,z],[2,4,z],[4,2,z],[X1,-10,z+3],[X1,-7,z+3],[2,4,z+3],[4,2,z+3]])])}
 const R=(z0,z1,r0,r1=r0)=>c.uni(c.loft([[a[0],a[1],z0,r0,r0],[a[0],a[1],z1,r1,r1]],'z'));
 for(const [x,y] of [[-3.4,-3.4],[3.4,-3.4],[-3.4,3.4],[3.4,3.4]])c.uni(c.loft([[a[0]+x,a[1]+y,9,2.6,2.6],[a[0]+x,a[1]+y,14,1.4,1.4]],'z'));
 R(14,84,7.4);const band=(z,r)=>c.path(rng(-.78,2.36,.15).map(t=>[a[0]+r*Math.cos(t),a[1]+r*Math.sin(t),z]));band(22,7.4);band(50,7.4);band(80,7.4);R(84,87,7.4,6.6);R(87,108,6.6);band(90,6.6);
 c.uni(c.loft([[...a,108,6.6,6.6],[...a,111,8.4,8.4],[...a,127,8.4,8.4],[...a,136,6,6],[...a,142,2.4,2.4],[...a,144,.3,.3]],'z'));band(111,8.4);
 for(const [x,y] of [[34,-26],[34,-8]]){c.cyl(x,y,7,0,15,1);c.o(x,y,15,3,3,'z')}
 return c};
/* 지상 안테나 */
F.dish=s=>{const c=kit(s,'p',1.9,[[-44,-30,0],[44,34,0],[-44,34,0],[44,-30,0],[0,0,86]],190,170,45,.45);
 c.box(-40,-34,-12,-10,0,16,1.4,.9);c.ln([[[-36,-10,3],[-36,-10,11],[-30,-10,11],[-30,-10,3]],[[-24,-10,7],[-24,-10,12],[-16,-10,12],[-16,-10,7],[-24,-10,7]]]);
 c.cyl(8,8,15,0,5,1.3);c.uni(c.loft([[8,8,5,10,10],[8,8,30,6,6]],'z'));
 /* 기울어진 접시: 축 d */
 const O=[8,8,44],d=[.5,.5,.707],u=[-.707,.707,0],v=[-.5,-.5,.707],pt=(r,t,h)=>O.map((o,i)=>o+d[i]*h+(u[i]*Math.cos(t)+v[i]*Math.sin(t))*r),ring=(r,h,n=40)=>rng(0,n-1,1).map(i=>pt(r,i/n*6.2832,h));
 const H=r=>r*r/62;c.uni([hull(ring(5,-9).concat(ring(8,-1)).map(p=>c.P(...p)))]);
 const L=[0,10,20,29,36].map(r=>[r,H(r)]);c.uni(L.slice(1).map((q,i)=>hull(ring(L[i][0]+.1,L[i][1]).concat(ring(q[0],q[1])).map(p=>c.P(...p)))));
 c.path(ring(36,H(36)),'',1);for(const r of [12,24])c.path(ring(r,H(r)),'nf lo',1);for(let i=0;i<12;i++){const t=i/12*6.283;c.path([2,10,18,27,36].map(r=>pt(r,t,H(r))))}
 for(const t of [.5,2.6,4.7])c.path([pt(27,t,H(27)),pt(1.5,t,36)],'nf');c.uni([hull(ring(3,34,16).concat(ring(3,40,16)).map(p=>c.P(...p)))]);
 c.box(30,-26,40,-16,0,9,1,.7);return c};
/* 위성 조립: 받침대 위의 위성 */
F.shop=s=>{const c=kit(s,'p',1.95,[[-46,-40,0],[46,40,0],[-46,40,0],[46,-40,0],[0,0,60]],190,168,45,.48);
 c.box(-46,-40,46,40,-3,0,3,1.2);c.ln(rng(-34,34,11.3).map(x=>[[x,-39,0],[x,39,0]]).concat(rng(-28,28,11.3).map(y=>[[-45,y,0],[45,y,0]])));
 c.box(-42,-36,-30,30,0,40,1.4,.9);c.ln(rng(-26,20,11).map(y=>[[-30,y,4],[-30,y,36]]).concat([[[-30,-34,20],[-30,28,20]]]));
 c.cyl(4,0,15,0,8,1.3);c.box(-8,-12,16,12,8,42,2,1.1);c.ln([[[16,-9,16],[16,9,16]],[[16,-9,34],[16,9,34]],[[-5,12,16],[13,12,16]],[[-5,12,34],[13,12,34]]]);c.path([[16,-6,20],[16,6,20],[16,6,30],[16,-6,30]],'nf lo',1);
 c.cyl(4,0,2,42,46,.5);c.uni(c.loft([[4,0,46,2,2],[4,0,48,8,8],[4,0,51,11,11]],'z'));c.o(4,0,51,11,11,'z','');c.o(4,0,50,6,6,'z');
 /* 접어 둔 태양전지판 */
 for(const y of [15,18,21])c.box(-6,y,14,y+1.6,10,40,.6,.4);
 c.box(28,18,40,32,0,12,1,.8);c.ln([[[28,32,6],[40,32,6]]]);c.path([[34,25,12],[34,25,18]],'nf');c.uni([c.h3([[29,24,17],[39,24,17],[29,25.6,17],[39,25.6,17],[29,21,25],[39,21,25],[29,22.6,25],[39,22.6,25]])]);return c};
/* 올라가는 로켓: 1단이 떨어지고 2단이 간다 */
F.stage=s=>{const c=kit(s,'p',2.05,[[-14,-14,-70],[14,14,-70],[0,0,120]],190,196,45,.36),b=(r,z,a=[0,0])=>c.path(rng(-.78,2.36,.15).map(t=>[a[0]+r*Math.cos(t),a[1]+r*Math.sin(t),z]));
 const A=[-9,9];for(const [x,y] of [[-3.4,-3.4],[3.4,-3.4],[-3.4,3.4],[3.4,3.4]])c.uni(c.loft([[A[0]+x,A[1]+y,-84,2.7,2.7],[A[0]+x,A[1]+y,-78,1.5,1.5]],'z'));
 for(const [x,y] of [[8,-8],[-8,8]])c.uni([c.h3([[A[0]+x*.9,A[1]+y*.9,-74],[A[0]+x*1.25,A[1]+y*1.25,-78],[A[0]+x*.9,A[1]+y*.9,-52]])]);
 c.uni(c.loft([[...A,-78,8,8],[...A,-8,8,8]],'z'));c.o(...A,-8,8,8,'z','');c.o(...A,-8,6,6,'z');b(8,-70,A);b(8,-42,A);b(8,-14,A);
 for(const t of [.1,1.47]){const x=A[0]+8*Math.cos(t),y=A[1]+8*Math.sin(t),q=[Math.cos(t)*6,Math.sin(t)*6];c.path([[x,y,-13],[x+q[0],y+q[1],-13],[x+q[0],y+q[1],-19],[x,y,-19]],'',1);c.path([[x+q[0]/2,y+q[1]/2,-13],[x+q[0]/2,y+q[1]/2,-19]]);c.path([[x,y,-16],[x+q[0],y+q[1],-16]])}
 c.path([[0,0,8],[0,0,22]],'nf dash');
 c.uni(c.loft([[0,0,24,5.4,5.4],[0,0,33,1.8,1.8]],'z'));c.path(rng(-.78,2.36,.15).map(t=>[5.4*Math.cos(t),5.4*Math.sin(t),24]),'nf');
 c.uni(c.loft([[0,0,33,8,8],[0,0,64,8,8]],'z'));b(8,38);b(8,60);
 c.uni(c.loft([[0,0,64,8,8],[0,0,67,10,10],[0,0,90,10,10],[0,0,101,7.4,7.4],[0,0,109,3,3],[0,0,111,.3,.3]],'z'));b(10,67);c.path([[7.1,7.1,67],[7.1,7.1,90],[5.2,5.2,101],[0,0,111]]);return c};
/* 비행기에서 놓는 우주선 */
F.plane=s=>{const c=kit(s,'p',2.5,[[46,0,0],[-40,0,0],[-20,30,0],[-20,-30,0],[0,0,26]],190,120,38,.5);
 const w=q=>{c.uni([c.slab([[2,4*q],[-26,25*q],[-34,25*q],[-32,4*q]],8,9)]);c.path([[-12,13*q,9],[-31,13*q,9]]);c.uni([c.h3([[-24,24*q,8.6],[-40,24*q,8.6],[-34,24.6*q,22],[-41,24.6*q,22],[-24,25.4*q,8.6],[-40,25.4*q,8.6]])])};
 w(-1);c.uni(c.loft([[44,0,9,.4,.4],[40,0,9.4,2.8,2.6],[32,0,10,5,4.8],[-22,0,10,5.4,5.2],[-34,0,10,3.6,3.4]]));c.o(-34,0,10,3.6,3.4,'x','nf lo');
 for(const x of rng(-14,24,6.3))c.o(x,5.1,11.5,1.5,1.5,'y');for(const y of [-1.6,1.8])c.path([[37,y-1.2,12.6],[37,y+1.2,12.6],[33.6,y+1.6,14.4],[33.6,y-1.4,14.4]],'nf lo',1);w(1);return c};
/* 우주정거장 */
F.station=s=>{const c=kit(s,'p',1.5,[[-62,-86,0],[62,86,0],[-62,86,0],[62,-86,0],[0,0,30]],190,140,45,.5);
 const W=(x,a,b)=>wing(c,x-9,x+9,a,b,12,7);for(const x of [-34,-12])W(x,-84,-26);c.uni([c.slab([[-46,-3.2],[2,-3.2],[2,3.2],[-46,3.2]],10,14)]);
 c.path([[-23,-26,12.6],[-23,26,12.6]],'nf');cylx(c,-58,-6,0,12,7);for(const x of [-44,-26])c.path(rng(-.7,1.9,.15).map(t=>[x,7*Math.cos(t),12+7*Math.sin(t)]));
 cylx(c,-6,2,0,12,4.4);cylx(c,2,46,0,12,9);for(const x of [12,30])c.path(rng(-.7,1.9,.15).map(t=>[x,9*Math.cos(t),12+9*Math.sin(t)]));c.o(46,0,12,5,5,'x');
 for(const x of rng(17,26,4.4))c.o(x,8.9,13.6,1.4,1.4,'y');
 for(const x of [-34,-12])W(x,26,84);
 /* 도킹한 우주선 */
 cylx(c,46,50,0,12,3.4);c.uni(c.loft([[50,0,12,3.4,3.4],[60,0,12,7.4,7.4]]));cylx(c,60,72,0,12,7.4);
 /* 로봇 팔 */
 c.path([[20,4,20],[22,18,34],[38,24,30],[44,20,24]],'nf sil');for(const p of [[22,18,34],[38,24,30]])c.o(...p,1.6,1.6,'z','');return c};
/* 납작한 통신 위성 */
F.flat=s=>{const c=kit(s,'p',2,[[-20,-34,0],[20,60,0],[20,-34,0],[-20,60,0],[0,0,14]],190,112,45,.5);
 c.box(-20,-34,20,-2,0,3,2,1);c.ln([[[-16,-30,3],[16,-30,3],[16,-6,3],[-16,-6,3],[-16,-30,3]]]);c.dots(rng(-13,13,3.25).flatMap(x=>rng(-27,-9,3).map(y=>[x,y,3])),.8);
 c.path([[0,-2,2],[0,6,2]],'nf');wing(c,-17,17,6,62,1.4,8);return c};
/* 전화와 바로 통하는 큰 안테나 판 */
F.array=s=>{const c=kit(s,'p',1.7,[[-44,-44,0],[44,44,0],[-44,44,0],[44,-44,0],[0,0,10]],190,120,45,.5);
 c.box(-44,-44,44,44,0,2,2,1);c.ln(rng(-33,33,11).flatMap(v=>[[[v,-43,2],[v,43,2]],[[-43,v,2],[43,v,2]]]));c.box(-9,-9,9,9,2,9,1.4,.9);c.dots(rng(-38.5,38.5,11).flatMap(x=>rng(-38.5,38.5,11).filter(y=>Math.abs(x)>9||Math.abs(y)>9).map(y=>[x,y,2])),1);return c};
/* 땅을 찍는 위성 */
F.cam=s=>{const c=kit(s,'p',1.95,[[-14,-58,0],[14,58,0],[0,0,50],[0,0,-34]],190,132,45,.5);
 c.path([[-12,-12,-30],[-34,-34,-62]],'nf dash');wing(c,-12,12,-58,-16,20,5);c.path([[0,-16,20.6],[0,-10,20.6]],'nf');
 for(const [r,z0,z1] of [[9,-10,6]]){c.path([[-6.4,6.4,-10],[-22,22,-46]],'nf dash');c.path([[6.4,-6.4,-10],[22,-22,-46]],'nf dash');c.cyl(0,0,r,z0,z1,1);c.path(rng(-.78,2.36,.15).map(t=>[r*Math.cos(t),r*Math.sin(t),-6]))}
 c.box(-11,-11,11,11,6,38,2,1);c.ln([[[11,-8,14],[11,8,14]],[[11,-8,30],[11,8,30]],[[-8,11,14],[8,11,14]],[[-8,11,30],[8,11,30]]]);c.cyl(-3,-3,3,38,42,.6);c.cyl(5,3,1.2,38,46,.3);
 c.path([[0,10,20.6],[0,16,20.6]],'nf');wing(c,-12,12,16,58,20,5);return c};
/* 궤도 수송선 */
F.tug=s=>{const c=kit(s,'p',2,[[-22,-46,0],[22,46,0],[0,0,40]],190,120,45,.5);wing(c,-10,10,-46,-18,14,3);
 c.box(-17,-17,17,17,4,22,2,1);c.ln([[[17,-14,13],[17,14,13]],[[-14,17,13],[14,17,13]]]);for(const [x,y] of [[-8,-8],[8,-8],[-8,8],[8,8]]){c.box(x-5,y-5,x+5,y+5,22,34,.8,.6);c.ln([[[x+5,y-3,28],[x+5,y+3,28]],[[x-3,y+5,28],[x+3,y+5,28]]])}wing(c,-10,10,18,46,14,3);return c};
/* 높은 궤도 통신 위성 */
F.geo=s=>{const c=kit(s,'p',1.6,[[-18,-104,0],[18,104,0],[18,-104,0],[-18,104,0],[0,0,54]],190,150,45,.5);
 wing(c,-14,14,-104,-26,20,9);c.path([[0,-26,20.6],[0,-13,20.6]],'nf');
 const refl=(x,y,z,q)=>{const n=30,o=(r,h)=>rng(0,n-1,1).map(i=>{const t=i/n*6.283;return[x+Math.cos(t)*r*.95+h*.3*q,y+Math.sin(t)*r,z+h+Math.cos(t)*r*.3*q]});c.uni([hull(o(6,-3).concat(o(14,0)).map(p=>c.P(...p)))]);c.path(o(14,0),'',1);c.path(o(8,-1.2),'nf lo',1)};
 refl(-30,0,34,1);c.path([[-14,0,30],[-24,0,32]],'nf');
 c.box(-14,-13,14,13,0,42,2,1.1);c.ln([[[14,-10,12],[14,10,12]],[[14,-10,30],[14,10,30]],[[-11,13,12],[11,13,12]],[[-11,13,30],[11,13,30]]]);
 for(const [x,y] of [[-6,-5],[6,-5],[0,6]])c.uni(c.loft([[x,y,42,1.6,1.6],[x,y,49,3.4,3.4]],'z')),c.o(x,y,49,3.4,3.4,'z','');
 refl(32,-2,32,-1);c.path([[14,-2,30],[22,-2,31]],'nf');c.path([[0,13,20.6],[0,26,20.6]],'nf');wing(c,-14,14,26,104,20,9);return c};
/* 길 찾기 위성 */
F.nav=s=>{const c=kit(s,'p',1.9,[[-12,-62,0],[12,62,0],[0,0,40]],190,116,45,.5);wing(c,-11,11,-62,-18,14,4);c.path([[0,-18,14.6],[0,-12,14.6]],'nf');c.box(-12,-12,12,12,0,26,2,1);for(const x of [-6,0,6])for(const y of [-6,0,6])c.uni(c.loft([[x,y,26,1.6,1.6],[x,y,34,1,1]],'z'));c.path([[0,12,14.6],[0,18,14.6]],'nf');wing(c,-11,11,18,62,14,4);return c};
/* 달 착륙선과 땅 */
F.lander=s=>{const c=kit(s,'p',2.1,[[-40,-40,0],[40,40,0],[-40,40,0],[40,-40,0],[0,0,80]],190,172,45,.45);
 for(const [x,y,r] of [[-46,18,9],[44,-30,7],[34,40,11],[-22,52,5]]){c.o(x,y,0,r,r,'z','nf');c.o(x+1,y+1,-1,r*.72,r*.72,'z')}
 const leg=(a)=>{const u=Math.cos(a),v=Math.sin(a);c.path([[u*13,v*13,24],[u*34,v*34,2]],'nf sil');c.path([[u*13,v*13,12],[u*34,v*34,2]],'nf');c.cyl(u*34,v*34,5,0,1.6,.6)};
 [-2.36,-.785,2.36].forEach(leg);c.uni(c.loft([[0,0,6,7,7],[0,0,13,3,3]],'z'));
 const hx=(r,z0,z1,cl)=>{const p=rng(0,5,1).map(i=>[r*Math.cos(i*1.0472+.26),r*Math.sin(i*1.0472+.26)]);c.uni([c.slab(p,z0,z1)]);c.path(p.map(q=>[...q,z1]),'nf lo',1);for(const i of [0,1,5,2]){c.path([[...p[i],z0],[...p[i],z1]])}};
 hx(17,13,38);c.path([[-5,15.4,18],[4,15.4,18],[4,15.4,32],[-5,15.4,32]],'nf lo',1);hx(12,38,66);c.path(rng(0,5,1).map(i=>[12*Math.cos(i*1.0472+.26),12*Math.sin(i*1.0472+.26),52]).filter((p,i)=>i<3||i>4));
 c.cyl(-3,0,2,66,72,.5);c.uni(c.loft([[-3,0,72,1.4,1.4],[-3,0,76,8,8]],'z'));c.o(-3,0,76,8,8,'z','');c.path([[7,-3,66],[7,-3,84]],'nf');leg(.785);return c};
/* 달로 가는 사람 태운 우주선 */
F.capsule=s=>{const c=kit(s,'p',1.9,[[-34,0,0],[44,0,0],[0,52,0],[0,-52,0],[0,0,30]],190,124,38,.48);
 const pn=(q,z)=>{const p=[[-18,9*q],[-26,54*q],[-14,54*q],[-8,9*q]];c.uni([c.slab(p,z,z+.8)]);c.ln([.25,.5,.75].map(t=>[[-18-8*t,(9+45*t)*q,z+.8],[-8-6*t,(9+45*t)*q,z+.8]]))};pn(-1,14);
 c.uni(c.loft([[-38,0,14,6,6],[-30,0,14,3,3]]));c.o(-38,0,14,6,6,'x','nf lo');cylx(c,-30,6,0,14,12);for(const x of [-24,0])c.path(rng(-.7,1.9,.15).map(t=>[x,12*Math.cos(t),14+12*Math.sin(t)]));
 c.uni(c.loft([[6,0,14,14,14],[9,0,14,14,14],[28,0,14,6,6],[32,0,14,5,5]]));c.o(32,0,14,5,5,'x','');c.o(32,0,14,3,3,'x');c.path([[16,9.5,17],[21,7.8,16.4],[21,7,20],[16,8.2,21.4]],'nf lo',1);pn(1,14);
 return c};
})();
;
window.DATA={"c":{"012450":{"n":"한화에어로스페이스","s":"L","k":1,"d":"","f":"30조 원, 11%","q":[["2024Q4",4825018000050,899669525703],["2025Q1",5484220608000,560746176000],["2025Q2",6310959074000,864517384000],["2025Q3",6486486380000,839599046000],["2025Q4",8421235187000,807627090000],["2026Q1",5751023496000,638892160000],["2026Q2",9292863597000,1365484214000],["2026Q3",6053904107000,452047260000]],"g":"자주포·로켓·항공 엔진","F":["30조 원","11%"]},"047810":{"n":"한국항공우주산업","s":"M","k":1,"d":"","f":"6%","q":[["2024Q4",1094801263563,42131202520],["2025Q1",699256592260,46812915045],["2025Q2",828336336027,85215939637],["2025Q3",702116311024,60191688727],["2025Q4",1466670112290,76969653251],["2026Q1",1092687418220,67143247058],["2026Q2",1167893855940,48441878616],["2026Q3",1064337443321,79415720633]],"g":"KF-21 · FA-50 · 수리온","F":["4.8조 원","6%"]},"079550":{"n":"LIG D&A","s":"M","k":1,"d":"","f":"8%","q":[["2024Q4",1167822559064,61709980413],["2025Q1",907622648219,113596925936],["2025Q2",945351323737,77579428413],["2025Q3",1049197515922,89588427614],["2025Q4",1404764639540,38677524827],["2026Q1",1167856701275,171095328645],["2026Q2",1110094315474,105657237903],["2026Q3",1071262909936,67590627821]],"g":"천궁-II · 유도무기 · 전자전","F":["4.8조 원","8%"]},"099320":{"n":"쎄트렉아이","s":"S","k":1,"d":"","f":"5%","q":[["2024Q4",48413138657,1204658568],["2025Q1",40040708142,1742403005],["2025Q2",44484212137,2026061507],["2025Q3",50438282568,2455306362],["2025Q4",71953593455,3955889770],["2026Q1",37185131934,-2004163801],["2026Q2",51141250848,1367100774],["2026Q3",56188488489,8238520849]],"g":"지구 관측 위성 · 지상국 · 위성 사진","F":["2,165억 원","5%"]},"189300":{"n":"인텔리안테크","s":"S","k":1,"d":"","f":"7%","q":[["2024Q4",77011249201,-5273043243],["2025Q1",43350439171,-12038860310],["2025Q2",74736003382,1763174467],["2025Q3",77226483698,2373046193],["2025Q4",124315424789,19856310876],["2026Q1",64723573305,593389685],["2026Q2",97246184449,7136001845],["2026Q3",76175182946,-2761822116]],"g":"선박 위성 안테나 · 저궤도 평판 안테나 · 게이트웨이","F":["3,625억 원","7%"]},"211270":{"n":"AP위성","s":"S","k":1,"d":"","f":"−16%","q":[["2024Q4",26688074601,1669220616],["2025Q1",10214584779,-779128423],["2025Q2",16366840771,-1879992584],["2025Q3",5359975587,-2380972661],["2025Q4",15870971920,738871525],["2026Q1",4067282220,-2555002810],["2026Q2",6760100199,-2317459813],["2026Q3",8693334784,-1475614927]],"g":"위성 탑재컴퓨터 · 위성 휴대전화 · 위성 시험","F":["354억 원","−16%"]},"272210":{"n":"한화시스템","s":"M","k":1,"d":"","f":"6%","q":[["2024Q4",932831627060,43244934840],["2025Q1",690100705524,58164352303],["2025Q2",768190548880,33451471776],["2025Q3",639196780272,61790142927],["2025Q4",1398122729199,5761906739],["2026Q1",807099186689,34284490078],["2026Q2",1117551657968,103651886040],["2026Q3",831598026498,99150279027]],"g":"레이다 · 함정 전투체계 · 위성 · 한화그룹 IT","F":["4.2조 원","6%"]},"274090":{"n":"켄코아에어로스페이스","s":"S","k":1,"d":"","f":"−1%","q":[["2024Q4",19186726605,-4173253298],["2025Q1",16883841495,105713082],["2025Q2",21589818643,-1800799441],["2025Q3",17762702927,-4307274841],["2025Q4",20157848803,-3228407783],["2026Q1",29224349014,217805860],["2026Q2",28473502330,1183958755],["2026Q3",26049768445,832908320]],"g":"항공기 부품 · 화물기 개조 · 우주항공 금속","F":["1,039억 원","−1%"]},"361390":{"n":"제노코","s":"S","k":1,"d":"","f":"−7%","q":[["2024Q4",13877246753,359132038],["2025Q1",10537198930,-871646610],["2025Q2",13980907549,-1397272134],["2025Q3",17916803345,378001295],["2025Q4",17196403565,-194844010],["2026Q1",11583588220,-1231949158],["2026Q2",10856051795,-695873467],["2026Q3",9836611630,-1108776456]],"g":"위성 통신장비 · 항공 전자 · 군 통신망 부품","F":["495억 원","−7%"]},"451760":{"n":"컨텍","s":"S","k":1,"d":"","f":"−14%","q":[["2024Q4",38088014956,-4872530661],["2025Q1",18783258624,-5169634327],["2025Q2",26575765698,-5313275563],["2025Q3",15195897907,-5022512072],["2025Q4",26343242805,-664640671],["2026Q1",18222537167,-2437859552],["2026Q2",17981050732,-7913424168],["2026Q3",16200174808,254848209]],"g":"위성 지상국 · 위성영상 · 위성 단말기와 부품","F":["787억 원","−14%"]},"462350":{"n":"이노스페이스","s":"S","k":1,"d":"","f":"손실","q":[["2024Q4",null,-15273633515],["2025Q1",240025160,-13872122904],["2025Q2",451795830,-16739786399],["2025Q3",1094718952,-18640705956],["2025Q4",959948748,-22993844248],["2026Q1",1397259745,-12374054950],["2026Q2",2471751395,-15819040028],["2026Q3",1352809940,-21479015369]],"g":"소형위성 발사체 · 준궤도 로켓 · 방산 시제품","F":["62억 원","손실"]},"474170":{"n":"루미르","s":"S","k":1,"d":"","f":"−26%","q":[["2024Q4",null,null],["2025Q1",1412679212,-810694353],["2025Q2",2011360355,308922594],["2025Q3",3426980664,-328224502],["2025Q4",3717497987,235606334],["2026Q1",1897647434,-250410838],["2026Q2",4235109547,-1056255099],["2026Q3",795512296,-1737115827]],"g":"선박 엔진 솔레노이드 · 위성 레이다 · 위성 전자장치","F":["106억 원","−26%"]},"478340":{"n":"나라스페이스","s":"S","k":1,"d":"","f":"손실","q":[["2025Q3",3840647110,-974745005],["2025Q4",1870630708,-1624790551],["2026Q1",413320760,-3030654488],["2026Q2",1947464107,-3666505156],["2026Q3",3447038114,-3217778442]],"g":"초소형 위성 제작 · 위성 운용 · 위성 사진 분석","F":["77억 원","손실"]},"ASTS":{"n":"AST스페이스모바일","s":"S","k":0,"d":"","f":"","q":[["2024Q4",1900000,null],["2025Q1",718000,null],["2025Q2",1156000,null],["2025Q3",14739000,null],["2025Q4",54305000,null],["2026Q1",14735000,null],["2026Q2",31520000,null],["2026Q3",42321000,null]],"g":"휴대폰 직결 위성통신","F":["1,916억 원","손실이 매출보다 커요"]},"BA":{"n":"보잉","s":"X","k":0,"d":"","f":"127조 원, 10%","q":[["2024Q4",15242000000,-3770000000],["2025Q1",19496000000,461000000],["2025Q2",22749000000,-176000000],["2025Q3",23270000000,-4781000000],["2025Q4",23948000000,8777000000],["2026Q1",22217000000,448000000],["2026Q2",24560000000,156000000],["2026Q3",24188000000,354000000]],"g":"737 MAX · 787 · 777X · 주문 잔고 7,454억 달러 · F-47 · F/A-XX · P-8 · MQ-28 · SLS","F":["127조 원","10%"]},"BAESY":{"n":"BAE 시스템즈","s":"M","k":0,"d":"","f":"","q":[],"g":"타이푼 · 드레드노트 잠수함 · 26형 호위함 · CV90 · F-35 부품 · 받아 둔 일 840억 파운드 · 반기 실적","F":["50조 원","11%"]},"BKSY":{"n":"블랙스카이","s":"S","k":0,"d":"","f":"−23%","q":[["2024Q4",30370000,-6084000],["2025Q1",29544000,-11979000],["2025Q2",22199000,-13940000],["2025Q3",19618000,-16826000],["2025Q4",35214000,-4156000],["2026Q1",20774000,-18537000],["2026Q2",33316000,-7799000],["2026Q3",42844000,405000]],"g":"지구 관측 위성","F":["1,772억 원","−23%"]},"CACI":{"n":"CACI","s":"L","k":0,"d":"","f":"13조 원, 10%","q":[["2024Q4",2099809000,181298000],["2025Q1",2166982000,196369000],["2025Q2",2304144000,206677000],["2025Q3",2287623000,212275000],["2025Q4",2220097000,206469000],["2026Q1",2351002000,228877000],["2026Q2",2709057000,272194000],["2026Q3",2474597000,247528000]],"g":"군 정보기관 기술 · 등에 메는 전파 장비 · 우주 카메라 아카 26억 달러에 인수 · 회계연도를 12월 끝으로 바꾸는 중","F":["13조 원","10%"]},"EADSY":{"n":"에어버스","s":"X","k":0,"d":"","f":"132조 원, 9%","q":[["2024Q4",24716000000,2614000000],["2025Q1",13542000000,473000000],["2025Q2",16068000000,1144000000],["2025Q3",17826000000,1748000000],["2025Q4",25984000000,2717000000],["2026Q1",12651000000,224000000],["2026Q2",20525000000,2521000000],["2026Q3",17469000000,1805000000]],"g":"A320 · A350 · 헬리콥터 · A400M · 위성 · 수주 잔량 9,310대","F":["132조 원","9%"]},"FLY":{"n":"파이어플라이","s":"S","k":0,"d":"","f":"손실","q":[["2024Q4",9034000,-77218000],["2025Q1",55855000,-58544000],["2025Q2",15549000,-54350000],["2025Q3",30778000,-62193000],["2025Q4",57673000,-85601000],["2026Q1",80879000,-95668000],["2026Q2",117683000,-95197000],["2026Q3",110682000,-101578000]],"g":"로켓·달 착륙선","F":["4,921억 원","손실"]},"GSAT":{"n":"글로벌스타","s":"S","k":0,"d":"","f":"4%","q":[["2024Q4",61177000,-4249000],["2025Q1",60032000,-8501000],["2025Q2",67148000,6146000],["2025Q3",73845000,10156000],["2025Q4",71961000,-371000],["2026Q1",70064000,8170000],["2026Q2",64772000,-4775000],["2026Q3",70903000,7611000]],"g":"위성 통신","F":["3,724억 원","4%"]},"IRDM":{"n":"이리듐","s":"M","k":0,"d":"","f":"19%","q":[["2024Q4",212991000,52115000],["2025Q1",214878000,60388000],["2025Q2",216906000,50258000],["2025Q3",226935000,70085000],["2025Q4",212940000,55249000],["2026Q1",219057000,50713000],["2026Q2",225237000,34008000],["2026Q3",245733000,31618000]],"g":"위성 통신망","F":["1.2조 원","19%"]},"KRMN":{"n":"카르만","s":"S","k":0,"d":"","f":"16%","q":[["2024Q4",91238000,14372000],["2025Q1",100124000,9963000],["2025Q2",115097000,20104000],["2025Q3",121787000,21812000],["2025Q4",134492000,21063000],["2026Q1",151210000,21452000],["2026Q2",182063000,34829000],["2026Q3",201623000,31753000]],"g":"미사일·우주 부품","F":["8,977억 원","16%"]},"KTOS":{"n":"크라토스","s":"M","k":0,"d":"","f":"0%","q":[["2024Q4",283100000,3000000],["2025Q1",302600000,6600000],["2025Q2",351500000,3700000],["2025Q3",347600000,7100000],["2025Q4",345100000,8200000],["2026Q1",371000000,4700000],["2026Q2",458800000,-1600000],["2026Q3",471800000,-4900000]],"g":"발키리 무인기 · 표적기 · 작은 제트엔진 · 로켓 모터 · 위성 지상국 · 수주 잔량 26억 5,000만 달러","F":["2.2조 원","0%"]},"LHX":{"n":"L3해리스","s":"L","k":0,"d":"","f":"31조 원, 11%","q":[["2024Q4",5523000000,569000000],["2025Q1",5132000000,525000000],["2025Q2",5426000000,571000000],["2025Q3",5659000000,621000000],["2025Q4",5648000000,393000000],["2026Q1",5744000000,652000000],["2026Q2",5881000000,654000000],["2026Q3",6060000000,786000000]],"g":"군용 무전기 · 야간투시경 · 미사일 로켓 모터 · 우주 감시 · 수주 잔량 532억 달러","F":["31조 원","11%"]},"LMT":{"n":"록히드마틴","s":"X","k":0,"d":"","f":"106조 원, 12%","q":[["2024Q4",18622000000,696000000],["2025Q1",17963000000,2372000000],["2025Q2",18155000000,748000000],["2025Q3",18609000000,2280000000],["2025Q4",20321000000,2331000000],["2026Q1",18021000000,2063000000],["2026Q2",20063000000,2479000000],["2026Q3",20711000000,2443000000]],"g":"전투기·미사일","F":["106조 원","12%"]},"LUNR":{"n":"인튜이티브머신스","s":"S","k":0,"d":"","f":"−22%","q":[["2024Q4",54662000,-13397000],["2025Q1",62524000,-10077000],["2025Q2",50313000,-28640000],["2025Q3",52437000,-15419000],["2025Q4",44785000,-33095000],["2026Q1",186730000,-39201000],["2026Q2",206168000,-47136000],["2026Q3",269348000,-34249000]],"g":"달 착륙선","F":["9,482억 원","−22%"]},"MDA":{"n":"MDA 스페이스","s":"M","k":0,"d":"","f":"","q":[],"g":"위성·우주 로봇","F":["1.8조 원","7%"]},"MNTS":{"n":"모멘터스","s":"S","k":0,"d":"","f":"손실","q":[["2024Q4",285000,-6799000],["2025Q1",322000,-6185000],["2025Q2",191000,-5944000],["2025Q3",234000,-6246000],["2025Q4",363000,-8880000],["2026Q1",3215000,-8692000],["2026Q2",25000,-8105000],["2026Q3",4816000,-9265000]],"g":"궤도 수송선 비고라이드 · 물로 내는 추진 · 나사와 국방부 일 · 현금 1억 866만 달러 · 1년 새 주식 11배","F":["113억 원","손실"]},"NOC":{"n":"노스롭그루먼","s":"L","k":0,"d":"","f":"58조 원, 11%","q":[["2024Q4",10686000000,1089000000],["2025Q1",9468000000,573000000],["2025Q2",10351000000,1425000000],["2025Q3",10423000000,1242000000],["2025Q4",11712000000,1271000000],["2026Q1",9881000000,989000000],["2026Q2",10876000000,1096000000],["2026Q3",11122000000,1269000000]],"g":"폭격기·우주·미사일","F":["58조 원","11%"]},"PKE":{"n":"파크 에어로스페이스","s":"S","k":0,"d":"","f":"21%","q":[["2024Q4",14408000,1846000],["2025Q1",16939000,2851000],["2025Q2",15400000,2419000],["2025Q3",16381000,2845000],["2025Q4",17333000,3644000],["2026Q1",24187000,4592000],["2026Q2",18312000,4015000],["2026Q3",20791000,4732000]],"g":"비행기용 탄소섬유 원단 · GE 에어로스페이스 엔진 부품 · 로켓 노즐 단열재 · 털사에 6,500만 달러 새 공장 · 2월 끝 회계연도","F":["1,081억 원","21%"]},"PL":{"n":"플래닛랩스","s":"S","k":0,"d":"","f":"−26%","q":[["2024Q4",61554000,-19366000],["2025Q1",66265000,-22771000],["2025Q2",73386000,-17960000],["2025Q3",81254000,-18340000],["2025Q4",86822000,-36002000],["2026Q1",94150000,-34888000],["2026Q2",116052000,-13509000],["2026Q3",107070000,-22121000]],"g":"지구 관측 위성","F":["5,419억 원","−26%"]},"RDW":{"n":"레드와이어","s":"S","k":0,"d":"","f":"−46%","q":[["2024Q4",69560000,-18981000],["2025Q1",61395000,-14317000],["2025Q2",61760000,-91891000],["2025Q3",103432000,-41852000],["2025Q4",108794000,-81617000],["2026Q1",96972000,-69701000],["2026Q2",117074000,-22090000],["2026Q3",109035000,-26269000]],"g":"우주 인프라 부품","F":["5,792억 원","−46%"]},"RKLB":{"n":"로켓랩","s":"M","k":0,"d":"","f":"−28%","q":[["2024Q4",132388000,-51549000],["2025Q1",122569000,-59188000],["2025Q2",144498000,-59639000],["2025Q3",155080000,-58969000],["2025Q4",179652000,-51042000],["2026Q1",200348000,-55969000],["2026Q2",234066000,-57514000],["2026Q3",267834000,-79189000]],"g":"로켓 발사·우주선","F":["1.2조 원","−28%"]},"SATL":{"n":"새틀로직","s":"S","k":0,"d":"","f":"−35%","q":[["2024Q4",3224000,-11435000],["2025Q1",3387000,-9515000],["2025Q2",4440000,-6285000],["2025Q3",3633000,-8082000],["2025Q4",6247000,-7137000],["2026Q1",6107000,-6361000],["2026Q2",15919000,266000],["2026Q3",16041000,-2284000]],"g":"지구 관측 위성","F":["594억 원","−35%"]},"SATS":{"n":"에코스타","s":"L","k":0,"d":"","f":"16조 원, 2%","q":[["2024Q4",3966938000,-62690000],["2025Q1",3869758000,-88132000],["2025Q2",3724959000,-213408000],["2025Q3",3614258000,-16641875000],["2025Q4",3796014000,-779731000],["2026Q1",3667489000,392847000],["2026Q2",3576164000,512938000],["2026Q3",1127611000,147750000]],"g":"위성방송·통신","F":["16조 원","2%"]},"SIDU":{"n":"사이더스 스페이스","s":"M","k":0,"d":"","f":"","q":[["2024Q4",null,null],["2025Q1",null,null],["2025Q2",null,null],["2025Q3",null,null],["2025Q4",null,null],["2026Q1",null,null],["2026Q2",null,null],["2026Q3",null,null]],"g":"3D 프린터 위성 리지샛 · 부품 제조 · 재무제표 다시 셈하는 중 · 분기 보고서 늦음 · 나스닥 통지","F":null},"SPCE":{"n":"버진 갤럭틱","s":"S","k":0,"d":"","f":"손실","q":[["2024Q4",429000,-81953000],["2025Q1",461000,-88448000],["2025Q2",406000,-69942000],["2025Q3",365000,-66166000],["2025Q4",312000,-60787000],["2026Q1",227000,-65592000],["2026Q2",134000,-64926000],["2026Q3",427000,-58994000]],"g":"새 우주선 아페이론 · 첫 상업 비행 2027년 2분기 초 예정 · 예약 700명 넘게 · 뉴멕시코 우주공항 · 계속기업 의문","F":["15억 원","손실"]},"SPCX":{"n":"스페이스X","s":"L","k":0,"d":"","f":"43조 원, −2%","q":[["2025Q1",4067000000,27000000],["2025Q2",4071000000,-970000000],["2025Q3",5576000000,-273000000],["2025Q4",4960000000,-1373000000],["2026Q1",4694000000,-1943000000],["2026Q2",7814000000,-143000000],["2026Q3",14575000000,2791000000]],"g":"팰컨 9 · 스타십 · 스타링크 1,360만 명 · xAI 합병 · 2026년 6월 상장","F":["43조 원","−2%"]},"SPIR":{"n":"스파이어 글로벌","s":"S","k":0,"d":"","f":"손실","q":[["2024Q4",21659000,-31216000],["2025Q1",23876000,-28288000],["2025Q2",19182000,-23527000],["2025Q3",12670000,-21051000],["2025Q4",15825000,-23115000],["2026Q1",15834000,-24575000],["2026Q2",18048000,-19893000],["2026Q3",17998000,-20165000]],"g":"위성 날씨 데이터","F":["908억 원","손실"]},"TSAT":{"n":"텔레샛","s":"S","k":0,"d":"","f":"손실","q":[["2024Q2",152433000,61665000],["2024Q3",138441000,59738000],["2024Q4",127995000,-227528000],["2025Q2",106106000,17866000],["2025Q3",101060000,5977000],["2025Q4",94041000,-358568000]],"g":"위성 통신","F":["3,162억 원","손실이 매출보다 커요"]},"VOYG":{"n":"보이저 테크놀로지스","s":"S","k":0,"d":"","f":"−86%","q":[["2024Q4",37712000,-11782000],["2025Q1",34507000,-26289000],["2025Q2",45674000,-24137000],["2025Q3",39587000,-24043000],["2025Q4",46651000,-34029000],["2026Q1",35246000,-44647000],["2026Q2",52746000,-51408000],["2026Q3",88715000,-61903000]],"g":"우주정거장·방산","F":["2,995억 원","−86%"]},"VSAT":{"n":"비아샛","s":"M","k":0,"d":"","f":"2%","q":[["2024Q4",1123767000,21248000],["2025Q1",1147082000,-153785000],["2025Q2",1171054000,46672000],["2025Q3",1140893000,35775000],["2025Q4",1157045000,26302000],["2026Q1",1171288000,-624000],["2026Q2",1156543000,47308000],["2026Q3",1179996000,7149000]],"g":"위성 인터넷","F":["6.3조 원","2%"]},"YSS":{"n":"요크 스페이스 시스템즈","s":"S","k":0,"d":"","f":"손실","q":[["2025Q1",106252000,-6631000],["2025Q2",83839000,-21232000],["2025Q3",90763000,-25664000],["2025Q4",105349000,-17137000],["2026Q1",116343000,-110466000],["2026Q2",92547000,-41313000],["2026Q3",84171000,-808453000]],"g":"위성 본체 제작","F":["5,343억 원","손실"]}},"z":[["moon","달","약 38만 km",[["lander","달 착륙선",[["LUNR","노바-C 착륙선, 월면차"],["FLY","블루 고스트 착륙선"],["VOYG","달로 가는 착륙선"]]],["capsule","사람을 태우는 우주선",[["LMT","오리온 우주선"]]]]],["geo","정지궤도","약 3만 6천 km",[["geo","방송과 인터넷 위성",[["SATS","위성 TV, 휴대폰 회사 부스트"],["VSAT","하늘과 바다의 인터넷"],["TSAT","방송과 통신"],["EADSY","통신 위성을 만들어요"],["079550","천리안위성 5호"]]],["nav","길 찾기 위성",[["LMT","GPS IIIF"]],"이 위성은 약 2만 km에 있어요"]]],["leo","저궤도","약 200~2,000 km",[["flat","인터넷과 통신 위성",[["SPCX","스타링크"],["GSAT","아이폰 구조 문자, 아마존이 사기로 함"],["IRDM","이어진 위성 66기, 12월 로켓랩 자회사"]]],["array","휴대폰과 바로 통하는 위성",[["ASTS","블루버드 위성"]]],["cam","땅을 찍는 위성",[["PL","위성 수백 기로 매일 촬영"],["BKSY","자주 찍고 알림"],["SATL","고해상도 사진"],["099320","땅 위 25cm 구별"],["272210","레이다 위성"],["478340","초소형 위성"],["047810","정찰위성"],["474170","제 레이다 위성 준비"]]],["station","우주정거장",[["VOYG","스타랩 준비"],["MDA","캐나다 로봇 팔"],["RDW","펼치는 태양전지판, 우주 실험실"]],"지금 있는 국제우주정거장은 약 400 km에 있어요"],["tug","날씨, 군, 수송 위성",[["SPIR","날씨와 전파 자료"],["YSS","미군 위성 몸체"],["NOC","군 위성, 시그너스 화물선"],["LHX","미사일 경보 위성"],["BAESY","경보 위성, 날씨 위성"],["MNTS","궤도 수송선 비고라이드"],["SIDU","3D 프린터 위성"]]]]],["sky","하늘","약 10~100 km",[["stage","위성을 올리는 로켓",[["SPCX","팰컨 9, 한 번에 7,400만 달러"],["RKLB","소형 로켓 일렉트론"],["FLY","소형 로켓"],["012450","누리호"],["462350","한빛, 아직 궤도에 못 감"]]],["plane","비행기에서 놓는 우주선",[["SPCE","손님을 태우는 우주선"]],"다음 손님 비행은 2027년 2분기 초로 잡혀 있어요"]]],["ground","땅","0 km",[["pad","로켓 부품",[["BA","달 로켓 SLS 몸통"],["NOC","고체 로켓 모터"],["LHX","로켓 엔진"],["KRMN","로켓 속 부품"],["274090","발사체 금속 부품"],["PKE","노즐 단열재"]]],["shop","위성을 만드는 공장",[["MDA","통신 위성을 찍어내는 공장"],["YSS","위성 몸체"],["RKLB","위성과 부품"],["LUNR","란테리스 위성 공장"],["211270","위성 속 컴퓨터"],["361390","영상을 보내는 송신기"],["CACI","우주 카메라"]]],["dish","위성과 이야기하는 안테나",[["451760","지상국을 짓고 빌려줌"],["KTOS","지상국 장비"],["189300","배와 땅의 안테나"],["211270","위성 휴대전화"]]]]]],"r":{"012450":[["GE","GE 에어로스페이스",0,"전투기 엔진 기술과 부품",1],["RTX","프랫앤드휘트니 (RTX)",0,"엔진 부품, GTF 손익을 나누는 상대",1],["롤스로이스","롤스로이스",0,"엔진 부품",1],["005490","포스코",0,"한화오션이 쓰는 후판",1],["329180","HD현대중공업",0,"한화오션 배에 넣는 엔진",1],["103140","풍산",0,"큰 포탄 2억 4,770만 달러 계약, 2029년 6월까지",1],["105560","KB금융",0,"국민은행 신용공여 1조 30억 원",1],["272210","한화시스템",0,"K21 장갑차와 K9 자주포 사격통제 장치",1],["274090","켄코아에어로스페이스",0,"수리온 조종장치",1],["361390","제노코",0,"보고서가 꼽은 국내 주 거래처",1],["448710","코츠테크놀로지",0,"무기 사업을 총괄하는 곳으로 보고서에 적힌 회사",1],["462350","이노스페이스",0,"재사용 시연체 부품, 4억 7,400만 원",1],["484870","엠앤씨솔루션",0,"K9, K21, 천무, L-SAM 부품과 정비",1],["010820","퍼스텍",0,"폭발물탐지제거로봇 구성품",1],["064350","현대로템",0,"30mm 대공포를 얹는 차량, 2,377억 원",1],["086790","하나금융지주",0,"신용공여 1조 5,299억 원",1],["폴란드 군비청","폴란드 군비청",1,"K9 자주포와 천무",1],["방위사업청","방위사업청",1,"2026년 1~9월 매출의 10.34%, 자주포부터 대공포까지",1],["047810","한국항공우주산업",1,"T-50 · KF-21 엔진과 부품",1],["079550","LIG D&A",1,"천궁-II 발사대와 발사관",1],["마란가스","마란가스",1,"한화오션이 만드는 LNG 운반선",1],["인드라","인드라",1,"스페인에 공급할 K9, 2026년 8월 계약",1]],"047810":[["012450","한화에어로",0,"T-50 · KF-21 엔진과 부품",0],["079550","LIG D&A",0,"KF-21 전자전 장비와 항공전자, 무전기",1],["272210","한화시스템",0,"항공전자 장비",1],["221840","하이즈항공",0,"787 구조물 조립, 1~9월 168억 원 (23.8%)",1],["274090","켄코아에어로스페이스",0,"수리온, KF-21, 여객기 엔진 부품",1],["448710","코츠테크놀로지",0,"무기 사업을 총괄하는 곳으로 보고서에 적힌 회사",1],["474170","루미르",0,"차세대중형위성 3호 탑재컴퓨터",1],["003570","SNT다이내믹스",0,"소형무장헬기 2차 양산, 422억 원 계약",1],["방위사업청 등","방위사업청 등",1,"1~9월 1조 5,803억 원, 48.3%",1],["폴란드 군비청","폴란드 군비청",1,"FA-50 계약 4조 2,081억 원",1],["말레이시아 국방부","말레이시아 국방부",1,"FA-50 계약 1조 1,952억 원",1],["필리핀 국방부","필리핀 국방부",1,"FA-50 추가분 9,753억 원",1],["EADSY","에어버스",1,"1~9월 3,643억 원, 11.1%",1],["BA","보잉",1,"1~9월 3,092억 원, 9.5%",1],["가와사키중공업","가와사키중공업",1,"787 날개 뒤쪽 구조물",1],["엠브라에르","엠브라에르",1,"전기 수직이착륙기와 여객기 날개 부품",1],["361390","제노코",0,"최대주주, 1~9월 매출 57억 1,600만 원, 17.7%",0]],"079550":[["012450","한화에어로",0,"천궁-II 발사대와 발사관",0],["047810","KAI",1,"KF-21 전자전 장비와 항공전자, 무전기",0],["272210","한화시스템",0,"천궁-II 다기능 레이다",1],["103140","풍산",0,"로켓 추진기관 합작사 LIG풍산프로테크",1],["헨솔트","헨솔트",0,"전자광학 합작사 엘엔지옵트로닉스",1],["211270","AP위성",0,"기상위성 컴퓨터 95억 원",1],["361390","제노코",0,"보고서가 꼽은 국내 주 거래처",1],["448710","코츠테크놀로지",0,"옛 LIG넥스원. 1~9월 277억 원 (48.4%), 1년 전 186억",1],["462350","이노스페이스",0,"모의발사체 등 3종, 112억 7,600만 원",1],["484870","엠앤씨솔루션",0,"예인윈치 시제품 두 건, 148억 원",1],["065450","빅텍",0,"2025년 전자전과 전원 쪽 주요 거래처",1],["010820","퍼스텍",0,"SA-MSAM 1차, 이라크 천궁",1],["방위사업청","방위사업청",1,"1~9월 1조 1,444억 원, 34.2%",1],["국방과학연구소","국방과학연구소",1,"5,129억 원, 새 무기 개발",1],["사우디 국방부","사우디 국방부",1,"천궁-II 4조 3,398억 원 계약",1],["이라크 국방부","이라크 국방부",1,"천궁-II 3조 7,135억 원 계약",1],["말레이시아 정부","말레이시아 정부",1,"해궁 1,404억 원",1],["003490","대한항공",1,"특수 헬기 생존장비 1,085억 원",1]],"099320":[["TXN","텍사스 인스트루먼트",0,"위성 재료 매입처",1],["소데른 (SODERN)","소데른 (SODERN)",0,"위성 재료 매입처",1],["TRB 라이트웨이트 스트럭처스","TRB 라이트웨이트 스트럭처스",0,"위성 재료 매입처",1],["테크아이 · 와이피테크","테크아이 · 와이피테크",0,"위성 재료 매입처",1],["SPCX","스페이스X",0,"스페이스아이-T를 팰컨 9로 발사",1],["한국항공우주연구원","한국항공우주연구원",1,"아리랑 위성과 지상국",1],["국방과학연구소 · 방위사업청","국방과학연구소 · 방위사업청",1,"군 정찰위성의 지상국",1],["국립환경과학원","국립환경과학원",1,"위성 지상국",1],["모하메드 빈 라시드 우주센터 (UAE)","모하메드 빈 라시드 우주센터 (UAE)",1,"두바이샛, 칼리파샛, 에티하드샛",1],["ATSB (말레이시아)","ATSB (말레이시아)",1,"라작샛",1],["데이모스 이미징 (스페인)","데이모스 이미징 (스페인)",1,"데이모스-2",1],["ST 일렉트로닉스 (싱가포르)","ST 일렉트로닉스 (싱가포르)",1,"텔레오스-1",1],["난양공대 · DSO (싱가포르)","난양공대 · DSO (싱가포르)",1,"엑스샛",1],["튀비탁 우자이 (튀르키예)","튀비탁 우자이 (튀르키예)",1,"라샛",1]],"189300":[["콤텍 (Comtech EF Data) 외","콤텍 (Comtech EF Data) 외",0,"전파를 키우는 증폭기, 1~9월 259억 8,300만 원",1],["닛신보 마이크로디바이스","닛신보 마이크로디바이스",0,"증폭기를 들여오는 곳",1],["동광에프알피산업 외","동광에프알피산업 외",0,"안테나를 덮는 돔, 61억 6,700만 원",1],["씨엔테크 외","씨엔테크 외",0,"깎아 만든 금속 부품, 44억 9,300만 원",1],["태영웨이브 외","태영웨이브 외",0,"그 밖의 재료, 1,106억 8,600만 원",1],["유텔샛 원웹","유텔샛 원웹",1,"평판 안테나 계약 828억 8,800만 원, 2025년 8월에 다 넘김",1],["SES","SES",1,"중궤도용 단말 계약 711억 1,200만 원, 2026년 8월까지",1],["ASTS","AST 스페이스모바일",1,"게이트웨이 안테나 2,026만 5,000달러, 2026년 12월까지 (보도)",1],["TSAT","텔레샛",1,"게이트웨이 안테나 2,113만 3,000달러",1],["파나소닉 아비오닉스","파나소닉 아비오닉스",1,"항공기 안테나 개발과 공급 2,949만 3,000달러",1],["네트워크 이노베이션스","네트워크 이노베이션스",1,"군용 위성 단말 3,060만 달러, 2032년까지",1],["VSAT","비아샛 (옛 인마샛)",1,"선박 위성 서비스에 맞춘 안테나",1],["IRDM","이리듐",1,"조난안전과 엘밴드 단말",1],["말링크","말링크",1,"선박 통신 회사, 여러 위성을 함께 쓰는 서비스",1]],"211270":[["079550","LIG D&A",1,"기상위성 컴퓨터 95억 원",0],["베스컴글로벌","베스컴글로벌",0,"부품 16억 372만 원 (1~9월)",1],["애브넷 (Avnet Asia)","애브넷 (Avnet Asia)",0,"부품 6억 2,811만 원",1],["애로우일렉트로닉스","애로우일렉트로닉스",0,"부품 6억 741만 원",1],["200710","에이디테크놀로지",0,"4억 5,459만 원",1],["엘림전자산업","엘림전자산업",0,"전화기 XT 조립, 한 대 1만 7,350원",1],["한국항공우주연구원","한국항공우주연구원",1,"위성 컴퓨터와 시험 장비, 진행 계약 11건",1],["한국전자통신연구원","한국전자통신연구원",1,"위성항법 송수신부",1],["투라야 (스페이스42)","투라야 (스페이스42)",1,"위성 휴대전화",1],["VSAT","인마샛",1,"새 위성 단말기 145억 5,697만 원",1],["콤텍 (Comtech)","콤텍 (Comtech)",1,"다목적 단말기 69억 2,787만 원",1],["272210","한화시스템",1,"작은 레이다 위성의 컴퓨터",1]],"272210":[["012450","한화에어로",1,"K21 장갑차와 K9 자주포 사격통제 장치",0],["047810","KAI",1,"항공전자 장비",0],["079550","LIG D&A",1,"천궁-II 다기능 레이다",0],["211270","AP위성",0,"작은 레이다 위성의 컴퓨터",0],["브로던","브로던",0,"레이다 등에 들어가는 전자 부품",1],["065450","빅텍",0,"전자 장비 부품",1],["쿼보","쿼보",0,"전파를 쏘고 받는 반도체 (미국)",1],["서울스탠다드 · 대흥사","서울스탠다드 · 대흥사",0,"기계 가공 부품",1],["361390","제노코",0,"공시한 큰 계약 11건 가운데 5건의 상대",1],["448710","코츠테크놀로지",0,"1~9월 119억 원 (20.8%), 1년 전 108억",1],["478340","나라스페이스테크놀로지",0,"온실가스 관측 위성, 매출의 28.6%",1],["005870","휴니드테크놀러지스",0,"군 통신망 정비 400억 원, 2029년 4월까지",1],["방위사업청","방위사업청",1,"2026년 1~9월 6,107억 원, 매출의 25.8%",1],["국방과학연구소","국방과학연구소",1,"새 무기 개발 2,473억 원, 매출의 10.5%",1],["064350","현대로템",1,"폴란드 K2 전차 조준경 2,031억 원",1],["HJ중공업","HJ중공업",1,"대형수송함 대공 레이다와 전투체계 1,135억 원",1],["한화생명","한화생명",1,"차세대 보험 전산",1],["274090","켄코아",0,"보고서가 군용기 정비 쪽 고객으로 적음",0]],"274090":[["012450","한화에어로",1,"수리온 조종장치",0],["047810","KAI",1,"수리온, KF-21, 여객기 엔진 부품",0],["비철금속 회사 (이름 안 밝힘)","비철금속 회사 (이름 안 밝힘)",0,"매입의 80% 넘게 수입, 국제 시세표에 맞춰 값을 정함",1],["동우켄코아","동우켄코아",0,"지분 20% 관계회사, 1~9월 매입 2억 8,000만 원",1],["켄코아에너텍","켄코아에너텍",0,"지분 12.3% 관계회사, 1~9월 매입 10억 6,000만 원",1],["277810","레인보우로보틱스",0,"항공기 부품에 구멍 뚫는 협동로봇",1],["엠브라에르","엠브라에르",1,"C-390 수송기 구조물 605억 원 계약",1],["ST엔지니어링","ST엔지니어링",1,"여객기를 화물기로 바꾸는 구조물 2,629억 원과 1,213억 원 계약",1],["003490","대한항공",1,"군용기 정비와 헬기 부품",1],["272210","한화시스템",1,"보고서가 군용기 정비 쪽 고객으로 적음",1],["튀르키예항공우주산업 (TA)","튀르키예항공우주산업 (TA)",1,"휴르제트 부품 34개 품목 (보도)",1],["BA","보잉 · 스피릿 에어로시스템스",1,"여객기 부품과 발사체 부품",1],["LMT","록히드마틴",1,"보고서가 방산 고객으로 적음",1],["RTX","프랫앤드휘트니",1,"엔진 부품 가공, 2018년부터",1],["SPCX","NASA · 스페이스X · 블루오리진",1,"보고서가 우주 쪽 매출처로 적은 곳",1]],"361390":[["012450","한화에어로",1,"보고서가 꼽은 국내 주 거래처",0],["079550","LIG D&A",1,"보고서가 꼽은 국내 주 거래처",0],["272210","한화시스템",1,"공시한 큰 계약 11건 가운데 5건의 상대",0],["소프트웨어공제조합","소프트웨어공제조합",0,"계약을 지키겠다는 보증 552억 5,100만 원",1],["047810","한국항공우주산업",1,"최대주주, 1~9월 매출 57억 1,600만 원, 17.7%",1],["STX엔진","STX엔진",1,"수상함 위성 단말 증폭장치 61억 4,600만 원",1],["005870","휴니드테크놀러지스",1,"보고서가 꼽은 국내 주 거래처",1],["한국항공우주연구원","한국항공우주연구원",1,"위성 영상 송신기를 받은 연구소",1]],"451760":[["TXSpace","TXSpace",0,"미국 텍사스 자회사, 안테나. 1~9월 본사 매입 45억 1,000만 원",1],["쎄스","쎄스",0,"지분 41.94% 관계회사, 바깥에 맡긴 용역 10억 6,000만 원",1],["KSAT · RBC 시그널스","KSAT · RBC 시그널스",0,"노르웨이와 미국 회사, 지상국을 서로 나눠 씀",1],["우주항공청 우주환경센터","우주항공청 우주환경센터",1,"태양관측위성 수신국, 72억 1,000만 원",1],["한국수자원공사","한국수자원공사",1,"수자원위성 운영시스템 63억 1,000만 원과 영상 처리",1],["한강 · 낙동강 · 영산강 홍수통제소","한강 · 낙동강 · 영산강 홍수통제소",1,"통신위성 안테나, 모두 129억 8,000만 원",1],["갈람","갈람",1,"카자흐스탄, 위성 카메라와 영상 처리 93억 6,000만 원",1],["한국항공우주연구원","한국항공우주연구원",1,"AP위성의 달 착륙선 컴퓨터 231억 5,000만 원 (보도)",1],["투라야 · 인마샛","투라야 · 인마샛",1,"AP위성의 위성전화 사업자 고객",1]],"462350":[["012450","한화에어로",1,"재사용 시연체 부품, 4억 7,400만 원",0],["079550","LIG D&A",1,"모의발사체 등 3종, 112억 7,600만 원",0],["브라질 공군 · 알라다","브라질 공군 · 알라다",0,"알칸타라 발사장. 알라다는 브라질 국영기업으로 세빛 발사 계약의 상대 (보도)",1],["대서양우주항컨소시엄 (ASC)","대서양우주항컨소시엄 (ASC)",0,"포르투갈 말부스카 발사장, 2025년 12월 계약",1],["아넘우주센터","아넘우주센터",0,"호주 발사장, 2023년 8월 사용 계약",1],["미디어브로드캐스트새틀라이트","미디어브로드캐스트새틀라이트",1,"위성 발사, 80억 3,100만 원",1],["자룩스","자룩스",1,"일본, 위성 발사, 4억 8,500만 원",1]],"474170":[["047810","KAI",1,"차세대중형위성 3호 탑재컴퓨터",0],["SPCX","스페이스X",0,"루미르엑스 3 · 4 · 5호 발사 (보도)",1],["한국전자통신연구원","한국전자통신연구원",0,"초분광 카메라 신호처리 기술 이전",1],["한국철도기술연구원","한국철도기술연구원",0,"위성 레이다로 철도 살피는 기술 이전",1],["ANT61 (호주)","ANT61 (호주)",0,"위성용 비콘 통신 모듈 협력",1],["한국항공우주연구원","한국항공우주연구원",1,"차세대중형위성 5호 레이다와 자료전송 장치",1],["329180","HD현대중공업",1,"보고서에 적힌 주요 매출처",1],["행정안전부 · 한국지질자원연구원","행정안전부 · 한국지질자원연구원",1,"드론 레이다로 비탈 살피기",1]],"478340":[["272210","한화시스템",1,"온실가스 관측 위성, 매출의 28.6%",0],["외국 부품 회사 (이름 비공개)","외국 부품 회사 (이름 비공개)",0,"자세제어 장치 18억 3,942만 원",1],["SPCX","스페이스X",0,"옵저버-1A 발사 (2023년 11월)",1],["한국항공우주연구원","한국항공우주연구원",1,"부품 검증 위성 등, 매출의 19.3%",1],["한국전자통신연구원","한국전자통신연구원",1,"우주 반도체 검증 위성 20억 5,441만 원",1],["국방과학연구소","국방과학연구소",1,"모의 위성과 관제 시스템 19억 7,540만 원",1],["국가보안기술연구소","국가보안기술연구소",1,"모의훈련용 위성 9억 4,580만 원",1],["경기도","경기도",1,"도 지역을 찍은 위성 사진",1],["UP42","UP42",1,"흐린 사진을 또렷하게 바꾸기",1]],"ASTS":[["189300","인텔리안테크",0,"게이트웨이 안테나 2,026만 5,000달러, 2026년 12월까지 (보도)",0],["SPCX","스페이스X",0,"팰컨 9으로 위성 발사. 휴대폰 직결에서는 겨루는 곳",1],["블루 오리진","블루 오리진",0,"뉴 글렌으로 위성 발사",1],["FLY","파이어플라이",0,"미란다 · 비라 엔진과 만들 권리, 현금 9억 달러와 주식",1],["리가도","리가도",0,"북미 위성용 주파수 최대 45MHz",1],["AT&T","AT&T",1,"미국 서비스 계약. 땅과 위성 사이 옮겨 타기 시험",1],["VZ","버라이즌",1,"미국 서비스 계약",1],["보다폰","보다폰",1,"유럽에 파는 합작사 새트코",1],["사우디텔레콤 (STC)","사우디텔레콤 (STC)",1,"10년 계약, 1억 7,500만 달러를 미리 냄",1],["라쿠텐","라쿠텐",1,"일본 위성망 합작사 (라쿠텐 51%)",1],["미국 우주군 · 우주개발청","미국 우주군 · 우주개발청",1,"감지와 통신 시험",1]],"BA":[["047810","KAI",0,"1~9월 3,092억 원, 9.5%",0],["274090","켄코아",0,"여객기 부품과 발사체 부품",0],["CFM 인터내셔널","CFM 인터내셔널",0,"737 MAX의 LEAP-1B 엔진",1],["GE","GE 에어로스페이스",0,"787 · 777X 엔진",1],["보잉 위치타 (옛 스피릿 에어로시스템즈)","보잉 위치타 (옛 스피릿 에어로시스템즈)",0,"737 동체 · 767 · 777 · 787 큰 구조물 · 2025년 12월 인수",1],["미국 연방항공청 (FAA)","미국 연방항공청 (FAA)",0,"737 생산 속도 승인 · 737-7 · 737-10 · 777-9 인증",1],["221840","하이즈항공",0,"부품, 115억 원 (16.3%). 본사만 센 표에는 7억 원이에요",1],["RDW","레드와이어",0,"국제우주정거장 태양전지판을 주문",1],["HONA","허니웰 에어로스페이스",0,"737 · 777에 넣는 장비, F-15와 F/A-18",1],["MOGA","무그",0,"여객기와 군용기, 우주 부품. 5억 5,921만 달러, 매출의 12%",1],["CW","커티스-라이트",0,"737 · 787 센서와 작동기",1],["ATI","ATI",0,"기체용 티타늄 장기 계약, 2025년 7월에 늘림",1],["DCO","두커먼",0,"737 맥스와 군용기 부품. 14.7%",1],["WWD","우드워드",0,"737 MAX, 777, 787에 들어가는 부품",1],["HXL","헥셀",0,"787 · 737 MAX 소재. 하청 회사까지 더해 2025년 매출의 13%",1],["TDG","트랜스다임",0,"787 조종판, 좌석 안전벨트, 737 · 757에 까는 화물칸 바닥",1],["003490","대한항공",0,"787 날개 끝, AH-64 와 CH-47 헬기 구조물",1],["HWM","하우멧 에어로스페이스",0,"기체를 조립하는 볼트와 티타늄 구조물",1],["사우스웨스트항공","사우스웨스트항공",1,"2026년 10월 737 MAX 9대 인도",1],["유나이티드항공","유나이티드항공",1,"2026년 10월 737 MAX 8대 · 787-9 2대 인도",1],["에미레이트 · 카타르항공","에미레이트 · 카타르항공",1,"777X 최대 고객",1],["아볼론 (리스사)","아볼론 (리스사)",1,"2026년 10월 737 MAX 140대 주문",1],["터키항공 · 에티오피아항공 · 루프트한자","터키항공 · 에티오피아항공 · 루프트한자",1,"2026년 3분기 주문",1],["미국 공군 · 해군 · 육군","미국 공군 · 해군 · 육군",1,"F-47 · F/A-XX · F-15EX · KC-46 · 아파치",1],["대한민국 해군","대한민국 해군",1,"P-8A 포세이돈 6대 운용 (2024년 인도)",1],["호주 공군","호주 공군",1,"MQ-28 고스트 배트 · P-8A 14대 · E-7",1],["제주항공","제주항공",1,"2026년 10월 737 MAX 1대 인도",1],["VSAT","비아샛",1,"비아샛-3 위성 몸체 제작",1],["FDX","페덱스",1,"777 화물기. 2026년 12월에 16대를 더 사기로 함",1],["AER","에어캡",1,"737 맥스와 787",1],["VOYG","보이저 테크놀로지스",0,"소형 위성의 자세 센서 (보잉 자회사)",0]],"BAESY":[["레오나르도","레오나르도",0,"타이푼 레이더를 만들고 미사일 회사 MBDA도 나눠 가짐",1],["EADSY","에어버스",0,"유로파이터를 함께 만들고 미사일 회사 MBDA도 나눠 가짐",1],["롤스로이스","롤스로이스",0,"영국 타이푼 엔진",1],["ESLT","엘빗 시스템즈",0,"CV90 장갑차에 다는 방호 장치 1억 5,000만 달러",1],["영국 국방부","영국 국방부",1,"잠수함, 호위함, 타이푼. 상반기에 판 금액의 26%가 영국 고객",1],["미국 정부","미국 정부",1,"전자 장비와 장갑차, 배 수리. 상반기 미국 고객 43%",1],["LMT","록히드마틴",1,"F-35 뒤쪽 몸통과 전자전 장비를 사 감",1],["사우디아라비아 정부","사우디아라비아 정부",1,"전투기와 기뢰 찾는 배 돌봄. 5년 계약이 2026년 말에 끝남",1],["튀르키예 공군","튀르키예 공군",1,"타이푼 20대가 든 약 54억 파운드 계약. BAE 몫은 약 46억",1],["호주 해군","호주 해군",1,"헌터급 호위함",1]],"BKSY":[["RKLB","로켓랩",0,"위성 발사, 발사 값을 빌려줌",1],["탈레스알레니아스페이스","탈레스알레니아스페이스",0,"자회사 시호크가 망원경 제작",1],["AMZN","아마존 웹서비스",0,"스펙트라가 도는 클라우드",1],["미국 정찰국 (NRO)","미국 정찰국 (NRO)",1,"10년 사진 계약, 새 지도 위성 개발비",1],["미국 지리정보국 (NGA)","미국 지리정보국 (NGA)",1,"루노 계약, 시설과 물건의 변화 감시",1],["미 공군 연구소","미 공군 연구소",1,"큰 망원경 개발, 최대 9,900만 달러",1],["HEO","HEO",1,"우주에 뜬 물체를 찍는 사진 (호주)",1],["인도 · 인도네시아 고객","인도 · 인도네시아 고객",1,"3세대 위성을 쓰는 나라 전용 사업",1],["스카이파이","스카이파이",1,"로빈후드 투자자에게 보일 시설 사진 시범",1]],"CACI":[["블랙스톤이 굴리는 펀드","블랙스톤이 굴리는 펀드",0,"우주 감지기 회사 아카를 판 곳, 2026년 3월 약 26억 달러",1],["ORCL","오라클",0,"국방부 회계 시스템을 옮긴 클라우드. 연방 인사 시스템 교체도 함께 함",1],["AMZN","아마존 웹서비스",0,"클라우드를 대신 굴려 주는 협력사 자격",1],["MUFG 은행","MUFG 은행",0,"정부에서 받을 돈을 최대 3억 5,000만 달러까지 먼저 사 줌",1],["미국 육군","미국 육군",1,"등에 메는 전파 장비, 인사와 급여 시스템",1],["미국 중부사령부","미국 중부사령부",1,"한도 15억 달러 작전 지원",1],["미국 특수작전사령부","미국 특수작전사령부",1,"5년 16억 달러 작전 기획",1],["미국 해군","미국 해군",1,"함정용 전파 장비, 배 설계, 전자전 기술",1],["미국 세관국경보호국","미국 세관국경보호국",1,"국경 단속 전산, 12개월 최대 3억 1,500만 달러",1],["미국 보훈부","미국 보훈부",1,"회계 시스템 교체, 6년 최대 3억 800만 달러",1],["NASA","NASA",1,"달을 돈 오리온 우주선의 레이저 통신",1]],"EADSY":[["047810","KAI",0,"1~9월 3,643억 원, 11.1%",0],["BAESY","BAE",1,"유로파이터를 함께 만들고 미사일 회사 MBDA도 나눠 가짐",0],["RTX","프랫앤드휘트니 (RTX)",0,"A220과 A320neo 계열의 기어드 터보팬 엔진",1],["GE","CFM (GE · 사프란 합작)",0,"A320neo 계열의 LEAP-1A 엔진",1],["롤스로이스","롤스로이스",0,"A330neo의 트렌트 7000, A350의 트렌트 XWB 엔진",1],["옛 스피릿 에어로시스템즈 공장","옛 스피릿 에어로시스템즈 공장",0,"2025년 말 넘겨받은 A220 · A350 구조물 작업",1],["PLTR","팔란티어",0,"항공 자료 플랫폼 스카이와이즈",1],["HONA","허니웰 에어로스페이스",0,"A320 · A350에 넣는 장비",1],["MOGA","무그",0,"A350과 A320, A330의 날개와 꼬리 구동 장치",1],["CW","커티스-라이트",0,"A320 · A350 센서와 작동기",1],["ATI","ATI",0,"티타늄 판과 둥근 봉, 예전의 두 배 넘게",1],["DCO","두커먼",0,"A320과 A220 부품",1],["WWD","우드워드",0,"A350 날개 덮개 14장 가운데 12장의 구동 장치",1],["ATRO","아스트로닉스",0,"기내 인터넷 장비와 나중에 다는 좌석 전원",1],["HXL","헥셀",0,"A350 뼈대 소재. 하청 회사까지 더해 2025년 매출의 39%",1],["003490","대한항공",0,"A350 화물칸 문",1],["DAL","델타항공",1,"A220 · A321neo · A330neo · A350을 함께 쓰는 항공사",1],["콴타스","콴타스",1,"시드니에서 런던까지 갈 A350-1000ULR 주문",1],["카타르항공","카타르항공",1,"A350-900과 A350-1000을 처음 받은 항공사",1],["스페인 공군","스페인 공군",1,"A400M 27대 주문 · A330 MRTT 운용",1],["KTOS","크라토스",0,"연차보고서에 적힌 민간 · 해외 고객",0],["VOYG","보이저 테크놀로지스",1,"스타랩의 사람이 사는 방 제작, 합작 주주",0]],"FLY":[["ASTS","AST스페이스모바일",1,"미란다 · 비라 엔진과 만들 권리, 현금 9억 달러와 주식",0],["SPCX","스페이스X",0,"달 착륙선 블루 고스트를 실은 팰컨 9 발사",1],["블루 오리진","블루 오리진",0,"3호가 달에 내려놓을 탐사차",1],["NVDA","엔비디아",0,"달 궤도에서 사진을 바로 처리하는 젯슨 부품",1],["NOC","노스롭그루먼",0,"이클립스 공동 개발, 5,000만 달러 투자",1],["NASA","NASA",1,"달 착륙 임무 네 번 (2029년까지), 화성 임무 부품",1],["미국 우주군","미국 우주군",1,"미사일 경보 소프트웨어, 레이더 고치기, 급한 발사",1],["LMT","록히드마틴",1,"알파 발사 최대 25번 (2031년까지)",1],["LHX","L3해리스",1,"알파 발사 최대 20번 (2027~2031년), 따로 3번",1],["신스펙티브","신스펙티브",1,"알파 발사 최대 10번 (2030년까지)",1],["SSC 스페이스","SSC 스페이스",1,"스웨덴에서 쏘는 알파 2번",1]],"GSAT":[["MDA","MDA 스페이스",0,"바꿔 띄울 17기 3억 2,930만 달러, 다음 위성 50기 넘게 7억 7,500만 달러",1],["RKLB","로켓랩",0,"바꿔 띄울 위성의 몸체",1],["SPCX","스페이스X",0,"두 가지 위성 모두 발사",1],["버웍스 (옛 엑스컴)","버웍스 (옛 엑스컴)",0,"무선망 기술을 2026년 1월에 사 옴",1],["AAPL","애플",1,"아이폰과 애플 워치의 위성 기능, 2025년 매출의 63%",1],["PSN","파슨스",1,"정부용 통신, 가장 큰 망 이용 계약",1],["미국 연방재난관리청 · 육군 · 공군","미국 연방재난관리청 · 육군 · 공군",1,"기업용 추적기",1],["BP · 셸","BP · 셸",1,"기업용 추적기",1],["AMZN","아마존",1,"회사를 통째로 사기로 함, 2027년 마무리 예정",1]],"IRDM":[["189300","인텔리안테크",0,"조난안전과 엘밴드 단말",0],["탈레스 알레니아 스페이스","탈레스 알레니아 스페이스",0,"지금 도는 위성 제작",1],["SPCX","스페이스X",0,"지금 도는 위성 발사",1],["벤치마크 일렉트로닉스","벤치마크 일렉트로닉스",0,"새 제품 개발과 생산",1],["유블럭스","유블럭스",0,"9604 모듈의 바탕 부품",1],["미국 우주군","미국 우주군",1,"군 통신 계약, 한 해 1억 1,050만 달러",1],["GD","제너럴다이내믹스",1,"우주개발청 지상 시설 일의 원청",1],["GRMN","가민",1,"들고 다니는 위치 알림과 문자 기기",1],["CAT","캐터필러",1,"중장비 위치와 상태 알림",1],["DAL","델타항공",1,"조종실 안전 통신",1],["FDX","페덱스",1,"조종실 안전 통신",1],["LHX","L3해리스",1,"위성 빈자리에 고객 장비를 실음",1],["RKLB","로켓랩",1,"회사를 통째로 사 감, 2026년 12월",1]],"KRMN":[["복합 소재 회사","복합 소재 회사",0,"에폭시 · BMI · 페놀 수지 원단 (이름 비공개)",1],["금속 회사","금속 회사",0,"알루미늄 · 구리와 합금 (이름 비공개)",1],["화약 원료 회사","화약 원료 회사",0,"추진제와 분리 장치 원료 (이름 비공개)",1],["LMT","록히드마틴",1,"사드 요격미사일 덮개, 7년 2억 1,800만 달러",1],["LHX","L3해리스",1,"고체 로켓 모터 노즐, 처음 값 약 3억 달러 (2026년 12월)",1],["NOC","노스롭그루먼",1,"해군 훈련용 어뢰 MK 54 부분품, 2,130만 달러",1],["ULA","ULA",1,"벌컨의 보조 로켓 부품과 밸브 (2024년 1월 첫 비행)",1],["미국 해군 사업","미국 해군 사업",1,"버지니아 · 컬럼비아급 잠수함, 공기부양정",1]],"KTOS":[["GE","GE 에어로스페이스",0,"작은 터보팬 엔진 GEK800 · GEK1500 공동 개발 (2025년 6월 정식 협약)",1],["라파엘 (이스라엘)","라파엘 (이스라엘)",0,"로켓 모터 합작사 프로메테우스의 절반 주인",1],["NOC","노스롭그루먼",0,"해병대 발키리에 넣는 자율비행 소프트웨어와 임무 장비",1],["퍼듀대 주크로 연구소","퍼듀대 주크로 연구소",0,"GEK800을 높은 하늘과 같은 조건에서 시험한 곳",1],["미국 공군연구소 (AFRL)","미국 공군연구소 (AFRL)",0,"작은 엔진 GEK800 개발을 돕고 돈을 대는 곳",1],["미국 해군","미국 해군",1,"표적기 BQM-177A · 이지스 레이더 SPY-1 정비 · 오리올 로켓 모터",1],["미국 공군","미국 공군",1,"표적기 BQM-167 · 순항미사일 JASSM용 F143 엔진 개발",1],["미국 해병대","미국 해병대",1,"발키리, 정식 사업으로 채택",1],["미국 육군","미국 육군",1,"표적기 MQM-178",1],["미국 우주군","미국 우주군",1,"위성 통신 지휘 통제, 한도 5억 7,900만 달러",1],["미국 우주개발청 (SDA)","미국 우주개발청 (SDA)",1,"방공용 위성망의 지상 시설, 1억 1,670만 달러",1],["미국 항공우주국 (NASA)","미국 항공우주국 (NASA)",1,"연차보고서에 적힌 고객, 제우스 첫 발사장도 NASA 월롭스",1],["붐 슈퍼소닉","붐 슈퍼소닉",1,"초음속 여객기 오버추어용 엔진 심포니 개발",1],["LMT","록히드마틴",1,"연차보고서에 적힌 방산 고객이자 겨루는 상대",1],["RTX","RTX (레이시온)",1,"연차보고서에 적힌 방산 고객이자 겨루는 상대",1],["LHX","L3해리스",1,"연차보고서에 적힌 방산 고객이자 겨루는 상대",1],["GD","제너럴 다이내믹스",1,"연차보고서에 적힌 방산 고객이자 겨루는 상대",1],["EADSY","에어버스",1,"연차보고서에 적힌 민간 · 해외 고객",1],["MSFT","마이크로소프트",1,"연차보고서에 적힌 민간 고객",1],["AMZN","아마존",1,"연차보고서에 적힌 민간 고객",1]],"LHX":[["FLY","파이어플라이",0,"알파 발사 최대 20번 (2027~2031년), 따로 3번",0],["IRDM","이리듐",0,"위성 빈자리에 고객 장비를 실음",0],["KRMN","카르만",0,"고체 로켓 모터 노즐, 처음 값 약 3억 달러 (2026년 12월)",0],["KTOS","크라토스",0,"연차보고서에 적힌 방산 고객이자 겨루는 상대",0],["PLTR","팔란티어",0,"전장 데이터와 인공지능을 함께 개발",1],["앤듀릴 · 아마존 카이퍼","앤듀릴 · 아마존 카이퍼",0,"새 방산 기술과 위성 통신 협력",1],["다이버전트","다이버전트",0,"레드울프를 3D 프린터로 많이 만들기 위한 협력 (2026년 10월)",1],["미국 국방부 · 정보기관","미국 국방부 · 정보기관",1,"매출의 75%가 미국 정부 (대형 방산 회사를 거친 것 포함)",1],["LMT","록히드마틴",1,"패트리엇 PAC-3과 사드 미사일용 로켓 모터",1],["미국 항공우주국 (NASA)","미국 항공우주국 (NASA)",1,"로먼 우주망원경 · 달 로켓 엔진",1],["100개가 넘는 나라","100개가 넘는 나라",1,"2025년 해외 매출 48억 달러 · 전체의 22%",1],["BWXT","BWX 테크놀로지스",1,"특수 소재 회사 A.O.T.를 2025년 1월에 1억 110만 달러에 넘김",1],["LUNR","인튜이티브머신스",0,"미사일 추적 위성 본체",0],["PKE","파크",0,"L3해리스가 산 로켓 모터 회사. 매출의 11.7%",0]],"LMT":[["274090","켄코아",0,"보고서가 방산 고객으로 적음",0],["BAESY","BAE",0,"F-35 뒤쪽 몸통과 전자전 장비를 사 감",0],["FLY","파이어플라이",0,"알파 발사 최대 25번 (2031년까지)",0],["KRMN","카르만",0,"사드 요격미사일 덮개, 7년 2억 1,800만 달러",0],["KTOS","크라토스",0,"연차보고서에 적힌 방산 고객이자 겨루는 상대",0],["LHX","L3해리스",0,"패트리엇 PAC-3과 사드 미사일용 로켓 모터",0],["RTX","엔진 회사",0,"",1],["부품 회사","부품 회사",0,"",1],["VSAT","비아샛",0,"기상청 C-130J 비행기 두 대의 위성 통신",1],["VOYG","보이저 테크놀로지스",0,"차세대 요격 미사일의 추진과 유도 부품",1],["NOC","노스롭그루먼",0,"F-35 동체 가운데와 레이더, PAC-3 MSE 로켓 모터",1],["MOGA","무그",0,"F-35와 우주 부품, PAC-3 MSE 미사일의 조종 장치. 매출의 8%",1],["KEYS","키사이트",0,"5G 망으로 드론을 알아채는 시연",1],["ONDS","온다스",0,"드론 방어 체계 생텀에 센트릭스 기술을 넣음",1],["DCO","두커먼",0,"미사일 부품. 2025년 매출의 4.2%",1],["MRCY","머큐리 시스템즈",0,"1년 전 13%에서 10% 아래로 줄어듦",1],["HXL","헥셀",0,"F-35, 블랙호크와 CH-53K 헬기",1],["KULR","쿨러 테크놀로지",0,"극초음속 기체 등의 열 관리 (회사 설명)",1],["010130","고려아연",0,"게르마늄 공급과 구매 양해각서 (보도)",1],["미 국방부","미 국방부",1,"",1],["동맹국 정부","동맹국 정부",1,"",1],["BETA","베타 테크놀로지스",1,"MV250의 자율비행 장치 매트릭스",1],["FTAI","FTAI 에비에이션",1,"몬트리올 엔진 공장을 2024년에 삼",1]],"LUNR":[["SPCX","스페이스X",0,"달 착륙선 발사",1],["KBR","KBR",0,"NASA 기술 지원 일을 함께함 (이익의 53%는 KBR 몫)",1],["미쉐린 · 보잉 · 노스롭그루먼","미쉐린 · 보잉 · 노스롭그루먼",0,"월면차를 함께 설계하는 곳",1],["레오나르도 · 텔레스파치오","레오나르도 · 텔레스파치오",0,"달 통신과 항법을 서로 잇는 협력",1],["NASA","NASA",1,"달 착륙, 달 통신망, 지구 관측 위성",1],["LHX","L3해리스",1,"미사일 추적 위성 본체",1],["SATS","에코스타 계열",1,"상업 통신위성 (만드는 중)",1],["밴터","밴터",1,"고해상도 지구 관측 위성에 쓴 본체",1],["노키아 · 컬럼비아 스포츠웨어","노키아 · 컬럼비아 스포츠웨어",1,"달 착륙선에 짐을 맡긴 회사",1],["미국 공군 연구소","미국 공군 연구소",1,"원자력 전기를 쓰는 위성 연구",1]],"MDA":[["GSAT","글로벌스타",1,"바꿔 띄울 17기 3억 2,930만 달러, 다음 위성 50기 넘게 7억 7,500만 달러",0],["SPCX","스페이스X",0,"글로벌스타 위성 8기와 코러스 2기 발사",1],["아이스아이","아이스아이",0,"코러스의 X밴드 레이더 위성",1],["RTX","RTX",0,"2026년 11월 블루캐니언을 넘김",1],["TSAT","텔레샛",1,"라이트스피드 위성 225기",1],["탈레스 알레니아 스페이스","탈레스 알레니아 스페이스",1,"아이리스2 위성 66기의 안테나",1],["BAE 시스템스","BAE 시스템스",1,"미사일 경보 위성의 안테나",1],["미쓰비시전기","미쓰비시전기",1,"일본 방위성 통신 위성의 핵심 장비",1],["캐나다 우주청","캐나다 우주청",1,"우주정거장 로봇 팔, 달 로봇, 레이더 위성",1],["미 공군","미 공군",1,"비행 절차 설계 소프트웨어",1],["VOYG","스타랩",1,"민간 우주정거장의 바깥 로봇 팔",1]],"MNTS":[["SPCX","스페이스X",0,"발사. 8호 계약금 750만 달러를 냄",1],["리프라이즈 스페이스 솔루션스","리프라이즈 스페이스 솔루션스",0,"두 번의 합승 발사와 배치, 1,450만 달러를 냄",1],["벨로3D","벨로3D",0,"금속 3D 프린터로 만든 연료 탱크",1],["나사","나사",1,"결정 기르기 510만, 새 엔진 시험 250만 달러",1],["미국 방위고등연구계획국","미국 방위고등연구계획국",1,"우주 조립 등 약 420만 달러",1],["우주군 스페이스웍스","우주군 스페이스웍스",1,"다른 위성에 다가가는 센서 시험 등 약 190만 달러",1],["칼텍","칼텍",1,"태양광 전송 실험과 로봇 조립 장비를 실음",1],["포털 스페이스 · 오빗팹 · 솔스타 · 시스루나","포털 스페이스 · 오빗팹 · 솔스타 · 시스루나",1,"7호에 실은 시험 장비",1],["콜로라도대 우주물리연구소","콜로라도대 우주물리연구소",1,"9호에 실을 대기 관측 장비 두 대",1]],"NOC":[["FLY","파이어플라이",1,"이클립스 공동 개발, 5,000만 달러 투자",0],["KRMN","카르만",0,"해군 훈련용 어뢰 MK 54 부분품, 2,130만 달러",0],["KTOS","크라토스",1,"해병대 발키리에 넣는 자율비행 소프트웨어와 임무 장비",0],["LMT","록히드마틴",1,"F-35 동체 가운데와 레이더, PAC-3 MSE 로켓 모터",0],["RTX","프랫앤드휘트니 (RTX)",0,"B-21 엔진",1],["SPCX","스페이스X",0,"시그너스 화물선을 팰컨9로 발사 (2026년 11월)",1],["DCO","두커먼",0,"군용기와 레이더 부품. 3.5%, 1년 전 6.0%",1],["MRCY","머큐리 시스템즈",0,"이번 분기 매출의 11%",1],["미 공군","미 공군",1,"B-21 · 센티넬 · B-2 정비 · 글로벌호크",1],["미 해군","미 해군",1,"E-2D · E-130J · 트라이튼 · AARGM-ER",1],["미 육군","미 육군",1,"방공 지휘 체계 IBCS",1],["NASA","NASA",1,"시그너스 화물 운송 · SLS 부스터 · 달 화물 사업",1],["일본","일본",1,"E-2D 18대 · 글로벌호크",1],["한국 공군","한국 공군",1,"글로벌호크",1],["폴란드","폴란드",1,"IBCS",1],["호주 · NATO","호주 · NATO",1,"트라이튼",1],["BWXT","BWX 테크놀로지스",1,"이동식 원자로 펠레의 제어 상자",1]],"PKE":[["아리안그룹","아리안그룹",0,"로켓용 탄소 천 레이카브 C2B. 2033년까지 약 3,600만 유로어치를 사기로 하고 설비 늘릴 돈도 미리 대 줌",1],["듀폰 · 테이진","듀폰 · 테이진",0,"원단 바탕으로 쓰는 섬유 케블라와 트와론의 상표 주인",1],["니덤 · 시티즌스","니덤 · 시티즌스",0,"새 주식 5,000만 달러어치를 시장에 대신 판 증권사",1],["GE","GE 에어로스페이스에 대는 회사들",1,"계열사와 다른 부품 회사를 더해 매출의 39.3%",1],["LHX","에어로젯 로켓다인",1,"L3해리스가 산 로켓 모터 회사. 매출의 11.7%",1],["이스라엘 고객","이스라엘 고객",1,"이름은 안 밝힘. 러시아와 우크라이나에는 큰 고객이 없음",1]],"PL":[["SPCX","스페이스X",0,"위성 발사 (2026년 5월, 9월 등)",1],["GOOGL","구글",0,"사진을 저장하고 처리하는 클라우드, 10% 넘는 주주",1],["NVDA","엔비디아",0,"위성 안에서 사진을 분석하는 젯슨",1],["이자르 · 스토크 · 엑솔런치","이자르 · 스토크 · 엑솔런치",0,"2027년부터 쓸 발사 계약",1],["유럽 국방·정보기관","유럽 국방·정보기관",1,"펠리컨 촬영 시간, 4억 5,080만 유로",1],["스웨덴군","스웨덴군",1,"갖는 위성과 자료, 1억 달러대 초반",1],["미국 국가지리정보국","미국 국가지리정보국",1,"배 감시 2,190만 달러, 지구 감시 800만 달러",1],["독일 정부","독일 정부",1,"촬영 시간, 2억 4,000만 유로 (2025년)와 5년 최대 2,500만 유로",1],["브라질 연방경찰","브라질 연방경찰",1,"불법을 단속하는 위성 감시, 쓰는 공무원 14만 명",1],["카본 매퍼","카본 매퍼",1,"메탄을 찾는 태너저 위성",1]],"RDW":[["BA","보잉",1,"국제우주정거장 태양전지판을 주문",0],["SPCX","스페이스X",0,"우주정거장으로 태양전지판과 실험 장비를 나름",1],["자체 공장","자체 공장",0,"미시간에서 드론 연료전지, 라트비아 등에서 펭귄 드론",1],["액시엄 스페이스","액시엄 스페이스",1,"상업 우주정거장 모듈 두 개의 태양전지판",1],["NASA","NASA",1,"달 기지 전력 시연, 우주정거장 신약 실험",1],["MOGA","무그",1,"ELSA 태양전지판 첫 고객, 1,280만 달러",1],["어센드아크","어센드아크",1,"정지궤도 위성용 ELSA, 약 1,500만 달러",1],["미국 해병대 · 육군 · 주방위군","미국 해병대 · 육군 · 주방위군",1,"스토커 드론",1],["미국 DARPA","미국 DARPA",1,"아주 낮게 나는 위성 오터",1],["유럽우주국","유럽우주국",1,"프로바 위성, 양자 암호 위성, 스킴샛",1],["익스플로레이션 컴퍼니","익스플로레이션 컴퍼니",1,"우주선 닉스에 쓸 도킹 장치 2개",1]],"RKLB":[["BKSY","블랙스카이",1,"위성 발사, 발사 값을 빌려줌",0],["GSAT","글로벌스타",1,"바꿔 띄울 위성의 몸체",0],["IRDM","이리듐",0,"회사를 통째로 사 감, 2026년 12월",0],["자체 생산","자체 생산",0,"엔진·부품까지 직접",1],["NASA","NASA",1,"",1],["미 우주군","미 우주군",1,"",1],["위성 회사","위성 회사",1,"아이스아이·키네이스 등",1]],"SATL":[["SPCX","스페이스X",0,"위성 발사. 남은 자리 42곳 (2025년 말)",1],["테더","테더",0,"주식으로 바꿀 수 있는 빚",1],["PLTR","팔란티어",0,"사진값을 현금 대신 소프트웨어로 냄",1],["포르투갈 CEiiA","포르투갈 CEiiA",1,"마크 V 위성 두 기, 1,800만 달러",1],["알바니아 정부","알바니아 정부",1,"나라 전체 감시, 2026년 1월 11개월 연장",1],["HEO","HEO",1,"우주 물체 사진과 쓰던 위성 뉴샛-34 (호주)",1],["이노베이티브 디펜스 테크놀로지스","이노베이티브 디펜스 테크놀로지스",1,"미 해군 연구용 마크 VI 여섯 기",1],["밴터 (옛 맥사 인텔리전스)","밴터 (옛 맥사 인텔리전스)",1,"미국 정부에 사진을 파는 독점 판매처",1],["수호라","수호라",1,"인도와 네팔 독점 판매처",1]],"SATS":[["LUNR","인튜이티브머신스",0,"상업 통신위성 (만드는 중)",0],["AT&T","AT&T",0,"부스트가 빌려 쓰는 휴대폰 망",1],["맥사 테크놀로지스 (2023년 이름)","맥사 테크놀로지스 (2023년 이름)",0,"주피터 3 위성 제작",1],["TSAT","텔레샛",0,"님믹 5, T19V 위성 임대와 비행기용 저궤도 용량",1],["유텔샛","유텔샛",0,"중남미 휴즈넷 위성과 원웹 저궤도 용량",1],["애플 · 삼성 · 모토로라","애플 · 삼성 · 모토로라",0,"부스트가 파는 휴대폰",1],["TMUS","T모바일",0,"T모바일 망을 빌려 쓰는 회사. 2026년에 덜 빌려 감",1],["SPCX","스페이스X",1,"AWS-4 등 위성 직결 주파수, 약 200억 달러",1],["부스트 가입자","부스트 가입자",1,"719만 3,000명 (2026년 9월 말)",1]],"SIDU":[["SPCX","스페이스X",0,"리지샛 발사",1],["시메라 센스","시메라 센스",0,"4호와 5호에 다는 지구 관측 카메라",1],["커스 GNC","커스 GNC",0,"위성이 스스로 자세를 잡는 소프트웨어",1],["보라고 테크놀로지스","보라고 테크놀로지스",0,"방사선에 견디는 칩 협력",1],["크레이그 테크놀로지스","크레이그 테크놀로지스",1,"대표가 소유한 회사이자 주주. 2025년 매출의 47%가 이곳을 거침 (처음 낸 숫자)",1],["벡텔","벡텔",1,"나사 이동 발사대의 장비 상자",1],["TDY","텔레다인 마린",1,"2026년 상반기 매출의 20% (처음 낸 숫자)",1],["론스타 데이터 홀딩스","론스타 데이터 홀딩스",1,"우주 자료 저장 장비, 상반기 매출의 14% (처음 낸 숫자)",1],["네덜란드 응용과학연구기구","네덜란드 응용과학연구기구",1,"5호에 실을 장비",1],["아르고텍","아르고텍",1,"위성용 케이블 묶음 (2026년 11월)",1]],"SPCE":[["TXT","벨 텍스트론",0,"날개를 접는 장치와 조종 날개판",1],["카본 에어로스페이스 (Qarbon)","카본 에어로스페이스 (Qarbon)",0,"새 우주선의 동체와 날개",1],["RTX","프랫앤드휘트니 캐나다",0,"모선 이브의 제트엔진 넷",1],["버진 엔터프라이즈","버진 엔터프라이즈",0,"버진이라는 이름을 빌려 주고 사용료를 받음",1],["예약한 개인 손님","예약한 개인 손님",1,"700명 넘게 (2026년 10월 말)",1],["스페이스 포 휴머니티","스페이스 포 휴머니티",1,"전세 비행 3번, 최대 18명 (2026년 11월)",1],["퍼듀대학교","퍼듀대학교",1,"5명과 실험 장치가 타는 연구 비행, 2027년 예정",1],["나사","나사",1,"2024년 9월부터 5년, 실험 장비를 실어 주는 계약",1],["미국 공군연구소","미국 공군연구소",1,"우주 날씨 관측을 함께 연구, 24개월 (2026년 10월)",1],["이탈리아 공군 · 국립연구위원회","이탈리아 공군 · 국립연구위원회",1,"2023년 6월 첫 상업 비행의 손님",1]],"SPCX":[["099320","쎄트렉아이",1,"스페이스아이-T를 팰컨 9로 발사",0],["274090","켄코아",0,"보고서가 우주 쪽 매출처로 적은 곳",0],["474170","루미르",1,"루미르엑스 3 · 4 · 5호 발사 (보도)",0],["478340","나라스페이스",1,"옵저버-1A 발사 (2023년 11월)",0],["ASTS","AST스페이스모바일",1,"팰컨 9으로 위성 발사. 휴대폰 직결에서는 겨루는 곳",0],["FLY","파이어플라이",1,"달 착륙선 블루 고스트를 실은 팰컨 9 발사",0],["GSAT","글로벌스타",1,"두 가지 위성 모두 발사",0],["IRDM","이리듐",1,"지금 도는 위성 발사",0],["LUNR","인튜이티브머신스",1,"달 착륙선 발사",0],["MDA","MDA 스페이스",1,"글로벌스타 위성 8기와 코러스 2기 발사",0],["MNTS","모멘터스",1,"발사. 8호 계약금 750만 달러를 냄",0],["NOC","노스롭그루먼",1,"시그너스 화물선을 팰컨9로 발사 (2026년 11월)",0],["PL","플래닛랩스",1,"위성 발사 (2026년 5월, 9월 등)",0],["RDW","레드와이어",1,"우주정거장으로 태양전지판과 실험 장비를 나름",0],["SATL","새틀로직",1,"위성 발사. 남은 자리 42곳 (2025년 말)",0],["SATS","에코스타",0,"AWS-4 등 위성 직결 주파수, 약 200억 달러",0],["SIDU","사이더스 스페이스",1,"리지샛 발사",0],["NVDA","엔비디아",0,"콜로서스 GPU (H100 약 10만 개 · GB200 · GB300 각 약 11만 개)",1],["그레인 매니지먼트","그레인 매니지먼트",0,"800MHz 주파수 매각 합의 (2026년 10월 8일 · 금액 비공개)",1],["TSLA","테슬라",0,"배터리 메가팩 4억 8,000만 달러어치 (2026년 1~9월, 10-Q) · xAI에 판매 5억 600만 달러 (2025년)",1],["INTC","인텔",0,"테슬라와 함께 칩 공장 테라팹 기본 협약",1],["밸러 에퀴티","밸러 에퀴티",0,"xAI에 장비 임대 · 2026년 1~4월 19억 1,700만 달러 지급",1],["GOOGL","알파벳",0,"2015년 9억 달러 투자 · 약 5억 5,100만 주 보유 (2026년 6월 말, 블룸버그)",1],["상장 투자자","상장 투자자",0,"2026년 6월 공모 순수입 856억 7,500만 달러 (초과 배정 포함)",1],["TXN","텍사스인스트루먼트",0,"스타링크에 셔먼 공장의 300mm 고속 칩을 씀 (2025년 6월 발표)",1],["SNPS","시놉시스",0,"스타링크 칩에 시놉시스 설계도 사용",1],["GS","골드만삭스",0,"2026년 6월 상장 때 주식 파는 일을 맨 앞에서 맡음",1],["이름 비공개 고객 B","이름 비공개 고객 B",1,"2026년 3분기 매출의 34.5% · 보도에 따르면 앤트로픽",1],["ANT","앤트로픽",1,"GPU 임대 · 첫 계약 월 12억 5,000만 달러 · 전체 다 공급되면 월 약 31억 달러",1],["NASA","NASA",1,"유인 · 화물 드래건 · 달 착륙선 · 우주정거장 폐기선 8억 4,300만 달러 (보도 기준)",1],["미국 국방 · 정찰 기관","미국 국방 · 정찰 기관",1,"2026년 3분기 국가 안보 발사 18건 추가 수주",1],["항공사","항공사",1,"스타링크 장착 항공기 3,800대 넘음 (2026년 9월 말)",1],["T-모바일","T-모바일",1,"휴대폰 위성 문자 T-Satellite (2025년 7월 23일 시작, 보도 기준)",1],["VSAT","비아샛",1,"팰컨 헤비로 ViaSat-3 F3 발사 (2026년 4월 29일, 보도 기준)",1],["SPIR","스파이어 글로벌",1,"위성 발사",0],["TSAT","텔레샛",1,"라이트스피드 발사",0],["VOYG","보이저 테크놀로지스",1,"그리핀은 팰컨 헤비로, 스타랩은 스타십으로 발사",0],["YSS","요크 스페이스 시스템즈",1,"1단계 위성 21기씩 두 번, 팰컨9으로 발사",0]],"SPIR":[["SPCX","스페이스X",0,"위성 발사",1],["NVDA","엔비디아",0,"날씨 인공지능 모델을 만든 바탕 도구 (어스-2)",1],["셰플러","셰플러",0,"유럽에서 위성 장비를 만들자는 양해각서 (2026년 5월)",1],["딜 디펜스","딜 디펜스",0,"우주에서 미리 알리는 경보를 함께 하자는 양해각서 (2026년 6월)",1],["미국 해양대기청","미국 해양대기청",1,"공기 자료 3,320만 달러, 새 마이크로파 위성 2,800만 달러",1],["유럽 기상위성기구","유럽 기상위성기구",1,"전파로 재는 공기 자료, 1년 300만 유로",1],["딜로이트","딜로이트",1,"위성 8기를 더 만들어 돌려 주는 계약",1],["미리오타","미리오타",1,"사물 통신용 위성 16기를 더 늘리는 계약",1],["에이아이대시","에이아이대시",1,"나무와 날씨로 생기는 정전을 미리 보는 날씨 예보",1],["케이플러","케이플러",1,"배 추적 사업을 사 감, 2025년 4월 약 2억 3,890만 달러",1]],"TSAT":[["189300","인텔리안테크",0,"게이트웨이 안테나 2,113만 3,000달러",0],["MDA","MDA 스페이스",0,"라이트스피드 위성 225기",0],["SATS","에코스타",1,"님믹 5, T19V 위성 임대와 비행기용 저궤도 용량",0],["SPCX","스페이스X",0,"라이트스피드 발사",1],["캐나다 · 퀘벡 정부","캐나다 · 퀘벡 정부",0,"라이트스피드 대출, 2026년 9월 말 15억 2,000만 캐나다달러 남음",1],["벨 TV · 쇼 다이렉트","벨 TV · 쇼 다이렉트",1,"캐나다 가정 위성 방송",1],["디시 네트워크","디시 네트워크",1,"미국 가정 위성 방송에 위성 한 기",1],["휴즈","휴즈",1,"남미 가정 인터넷 용량",1],["엑스플로어","엑스플로어",1,"캐나다 시골 가정 인터넷 용량",1],["VSAT","비아샛",1,"라이트스피드 여러 해 계약, 비행기와 배 인터넷",1],["캐나다 국방투자청","캐나다 국방투자청",1,"북극 군 통신 27억 캐나다달러 (늘리는 몫 포함)",1],["오랑주","오랑주",1,"라이트스피드 용량 약속, 프랑스 지상국 자리",1],["NASA","NASA",1,"저궤도 위성 자문",1]],"VOYG":[["LMT","록히드마틴",1,"차세대 요격 미사일의 추진과 유도 부품",0],["MDA","MDA 스페이스",0,"민간 우주정거장의 바깥 로봇 팔",0],["EADSY","에어버스",0,"스타랩의 사람이 사는 방 제작, 합작 주주",1],["SPCX","스페이스X",0,"그리핀은 팰컨 헤비로, 스타랩은 스타십으로 발사",1],["PLTR","팔란티어",0,"정보 분석과 스타랩 운영 소프트웨어, 합작 주주",1],["미쓰비시상사","미쓰비시상사",0,"스타랩 합작 주주",1],["NASA","NASA",1,"달 착륙 계약, 우주정거장 실험과 스타랩 지원금",1],["ANDURIL","안두릴",1,"로켓 모터와 자세 조종 장치, 지금까지 6,000만 달러 넘음",1],["RTX","RTX",1,"미사일 방어용 광학 유도 기술",1],["BA","밀레니엄 스페이스",1,"소형 위성의 자세 센서 (보잉 자회사)",1],["유럽우주국","유럽우주국",1,"비숍 에어록 이용",1]],"VSAT":[["189300","인텔리안테크",0,"선박 위성 서비스에 맞춘 안테나",0],["211270","AP위성",0,"새 위성 단말기 145억 5,697만 원",0],["BA","보잉",0,"비아샛-3 위성 몸체 제작",0],["LMT","록히드마틴",1,"기상청 C-130J 비행기 두 대의 위성 통신",0],["SPCX","스페이스X",0,"팰컨 헤비로 ViaSat-3 F3 발사 (2026년 4월 29일, 보도 기준)",0],["TSAT","텔레샛",0,"라이트스피드 여러 해 계약, 비행기와 배 인터넷",0],["HON","하니웰",0,"비즈니스 제트기에 다는 제트웨이브 단말",1],["애드밸류 솔루션","애드밸류 솔루션",0,"위성끼리 자료를 넘기는 서비스",1],["YSS","요크 스페이스 시스템즈",0,"하이드라 맥스 단말기 여러 대",1],["ARQQ","아르킷",0,"군용 통신 제품 넷어질리티에 넣음",1],["아메리칸 · 사우스웨스트 항공","아메리칸 · 사우스웨스트 항공",1,"무료 기내 와이파이",1],["에티하드 항공","에티하드 항공",1,"모든 비행기에 아마라",1],["하팍로이드","하팍로이드",1,"전 세계 화물선에 넥서스웨이브",1],["미국 정부","미국 정부",1,"2026년 3분기 매출의 20%, 위성 통신과 암호 장비",1],["에쿼티스","에쿼티스",1,"휴대폰 직결 위성 160기와 지상 장비, 최대 26억 달러 (UAE 스페이스42와 함께 세운 회사)",1]],"YSS":[["VSAT","비아샛",1,"하이드라 맥스 단말기 여러 대",0],["SPCX","스페이스X",0,"1단계 위성 21기씩 두 번, 팰컨9으로 발사",1],["엔펄전","엔펄전",0,"오비온 추진기를 유럽에 파는 협력",1],["터마","터마",0,"유럽에서 함께 위성을 팔 덴마크 회사",1],["미국 우주개발청","미국 우주개발청",1,"1단계와 2단계 통신 위성, 2025년 매출의 거의 전부",1],["미 우주군","미 우주군",1,"정지궤도 감시 위성, 우주 데이터망 시험",1],["투모로우아이오","투모로우아이오",1,"날씨 위성 20기 넘게, 1억 8,700만 달러",1],["NASA · 존스홉킨스 응용물리연구소","NASA · 존스홉킨스 응용물리연구소",1,"통신 시험 위성 바드",1],["미 해군","미 해군",1,"하이드라 단말기 108대",1]]}};
const D=window.DATA,$=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const LAB={lander:'달 표면에 선 착륙선',capsule:'날개 두 장을 편 우주선',geo:'접시 두 개를 단 큰 위성',nav:'길 찾기 위성',flat:'납작한 통신 위성',array:'네모난 큰 안테나 판',cam:'아래를 내려다보는 위성',station:'우주정거장',tug:'짐을 실은 위성',stage:'1단을 떼고 올라가는 로켓',plane:'우주선',pad:'발사대에 선 로켓',shop:'위성을 조립하는 방',dish:'접시 안테나'};
const W={lander:.8,capsule:.62,geo:.98,nav:.62,flat:.72,array:.8,cam:1,station:.95,tug:.62,stage:.34,plane:.8,pad:.82,shop:.92,dish:.7};
const btn=([t,n])=>{const c=D.c[t];return`<button type="button" data-t="${t}" class="b ${c.s}"><b>${c.n}</b><i>${n}</i>${c.F?`<i>${c.F[0]}, ${!/%/.test(c.F[1])?c.F[1]:parseFloat(c.F[1].replace('−','-').replace(',',''))<-100?'손실이 매출보다 커요':c.F[1]}</i>`:''}</button>`};
const EN={ground:['돈은 땅에서 가장 많이 벌어요','2025년 위성 산업의 매출 3,030억 달러를 나눈 거예요. 로켓을 쏘는 일은 4%뿐이에요.',[['1,652억 달러','땅의 장비. 길 찾기 칩과 안테나'],['1,050억 달러','위성 서비스. 방송, 인터넷, 사진'],['204억 달러','위성 만들기'],['124억 달러','로켓 쏘기']]],
sky:['올해 쏜 로켓의 절반 가까이가 스페이스X예요','2026년 12월 23일까지 우주로 쏜 로켓이에요.',[['305번','세계 전체. 지난해는 한 해 329번'],['140번','스페이스X. 무게로는 77%를 실었어요'],['96번','중국'],['1kg에 7,000달러','스페이스X 합승 로켓에 작은 위성을 싣는 값']]],
leo:['움직이는 위성 셋 가운데 둘이 스타링크예요','지구와 가까워 신호가 빠르고 사진이 또렷해요. 대신 한 기가 보는 땅이 좁아서 많이 띄워야 해요.',[['1만 6,977기','지금 움직이는 위성. 약 95%가 이 높이에 있어요'],['1만 1,137기','스타링크. 2026년 12월 23일'],['498기','아마존 레오가 지금까지 쏜 위성'],['0.004초','550km 위성까지 신호가 갔다 오는 시간']]],
geo:['지구와 함께 돌아 늘 같은 자리에 떠 있어요','접시 안테나를 한 번만 맞추면 돼서 방송에 써요. 멀어서 통화나 게임에는 느려요.',[['24시간','한 바퀴 도는 시간. 지구가 도는 시간과 같아요'],['3기','극지방을 뺀 지구 대부분을 덮는 데 필요한 수'],['0.24초','신호가 갔다 오는 시간. 스타링크의 약 65배']]],
moon:['사람이 다시 내리는 때는 2028년으로 잡혀 있어요','아르테미스 3호는 달에 내리지 않고 지구 둘레에서 착륙선과 붙는 연습을 하는 것으로 바뀌었어요.',[['2027년 초','파이어플라이 두 번째 착륙선'],['2027년 3~4월','인튜이티브머신스 세 번째 착륙선'],['2027년 여름','아르테미스 3호, 지구 둘레 연습'],['2028년 초','아르테미스 4호, 사람이 내리는 첫 비행']]]};
const NO={lander:'블루오리진(미국), 아이스페이스(일본), 애스트로보틱(미국)',capsule:'블루오리진(미국)',geo:'SES(룩셈부르크), 탈레스 알레니아(프랑스)',flat:'아마존 레오(미국), 유텔샛 원웹(프랑스), 궈왕과 첸판(중국)',cam:'밴터(미국), 아이스아이(핀란드)',station:'액시엄, 배스트(미국)',tug:'밀레니엄, 보잉 자회사(미국)',stage:'블루오리진, ULA(미국), 아리안스페이스(프랑스), 중국항천(중국)',pad:'아비오(이탈리아), IHI(일본)',dish:'KSAT(노르웨이), SSC(스웨덴)'};
const enter=k=>{const[h,p,F]=EN[k];return`<div class="en"><h2 class="big">${h}</h2><p>${p}</p><ul>${F.map(([v,d])=>`<li><b>${v}</b>${d}</li>`).join('')}</ul></div>`};
const html=D.z.map(([k,n,alt,G])=>`${k=='sky'?'<div id="edge" class="d"><p>약 100 km. 여기부터 우주라고 불러요</p></div>':''}<section class="z ${k=='sky'||k=='ground'?'l':'d'}" id="${k}" aria-label="${n}, ${alt}"><div class="g">${G.map(([f,h,L,nt])=>`<div class="o"><svg data-f="${f}" role="img" aria-label="${LAB[f]}"></svg><div><h2>${h}</h2>${nt?`<p class="nt">${nt}</p>`:''}<div class="li">${L.map(btn).join('')}</div>${NO[f]?`<p class="no">노몬에 아직 없는 곳 ${NO[f]}</p>`:''}</div></div>`).join('')}</div>${enter(k)}${k=='ground'?'<p class="fn">높이 숫자는 실제 값이지만 화면 간격은 실제 비율이 아니에요. 그림은 겉모양만 그린 일반적인 모습이에요. 회사 숫자는 최근 네 분기 매출과 본업 이익률이고, 우주가 아닌 사업도 들어 있어요. 매출보다 더 크게 잃은 회사는 손실로만 적었어요. 에코스타는 2026년 3분기 매출이 앞 분기의 3분의 1로 줄어서, 네 분기를 더한 값이 지금 크기보다 커요. 위성 산업 매출은 미국 위성산업협회의 2026년 5월 보고서, 로켓 횟수는 플라이트아틀라스, 위성 수는 셀레스트랙 목록을 센 값(2026년 12월 23일)이에요. 신호 시간은 거리를 빛의 빠르기로 나눈 노몬 셈이고 장비에서 걸리는 시간은 빠져 있어요. 달 일정은 미국 항공우주국과 회사 발표이고 자주 바뀌어요.</p>':''}</section>`).join('');
$('.mm').innerHTML=html;HL.inject(document);
for(const s of $$('svg[data-f]')){const w=document.createElement('div');w.setAttribute('data-hairline','');w.style.cssText='aspect-ratio:auto;display:block;touch-action:auto';s.replaceWith(w);w.append(s);s.style.position='static';const K=SPACE[s.dataset.f](s);if(s.dataset.f=='stage')s._n=K.P(0,0,111);if(s.dataset.f=='pad')s._n=K.P(8,10,144);
 const b=s.getBBox(),p=6;if(s.dataset.f=='dish'){b.y-=b.height*.45;b.height*=1.45}if(s.dataset.f=='shop'){b.y-=b.height*.2;b.height*=1.2}const q=W[s.dataset.f];if(s.closest('#ground'))s.setAttribute('preserveAspectRatio','xMidYMax meet');s.setAttribute('viewBox',`${b.x-p} ${b.y-p} ${b.width+2*p} ${b.height+2*p}`);s.style.width=q*100+'%';s.style.marginInline='auto'}
/* 배경: 지구 가장자리, 멀리 보이는 지구, 달 땅 */
const bg=(id,h,x)=>$('#'+id).insertAdjacentHTML('beforeend',`<svg class="bg" style="height:${h}px" viewBox="0 0 1440 ${h}" preserveAspectRatio="none" aria-hidden="true">${x}</svg>`);
/* 발사 길: 발사대 로켓 끝에서 하늘의 로켓까지 */
function path(){const a=$('[data-f=pad]').getBoundingClientRect(),b=$('[data-f=stage]').getBoundingClientRect(),h=$('#sky .o').getBoundingClientRect(),q=$('.mm').getBoundingClientRect();let p=$('.path');if(!p){$('.mm').style.position='relative';$('.mm').insertAdjacentHTML('beforeend','<svg class="path l" aria-hidden="true"><line/><line/></svg>');p=$('.path')}
 const L=$$('line',p),at=f=>{const v=$(`[data-f=${f}]`),m=v.getScreenCTM(),n=v._n;return[n[0]*m.a+m.e-q.x,n[1]*m.d+m.f-q.y]},set=(l,x,y1,y2)=>{l.setAttribute('x1',x);l.setAttribute('x2',x);l.setAttribute('y1',y1);l.setAttribute('y2',y2)},[sx,sy]=at('stage'),[px,py]=at('pad'),e=$('#edge').getBoundingClientRect();p.style.display=innerWidth>1100?'':'none';set(L[0],sx,sy-14,e.top-q.y+118);set(L[1],px,py-14,h.bottom-q.y+32)}

const ord=D.z.map(z=>z[0]),rail=$('#rail'),ol=$('ol',rail);ol.innerHTML='<i id="mk"></i>'+D.z.map(([k,n,a])=>`<li data-k="${k}"><button type="button"><b>${n}</b><span>${a}</span></button></li>`).join('');
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
ol.addEventListener('click',e=>{const l=e.target.closest('li');if(l)$('#'+l.dataset.k).scrollIntoView({behavior:calm?'auto':'smooth',block:'end'})});
function tick(){const m=innerHeight*.5,S=ord.map(k=>$('#'+k).getBoundingClientRect()),mid=S.map(r=>r.top+r.height/2);let i=S.findIndex(r=>r.bottom>m);if(i<0)i=S.length-1;
 $$('li',ol).forEach((l,j)=>l.classList.toggle('on',j==i));const e=$('#edge').getBoundingClientRect(),cutY=e.top+e.height*.56,small=innerWidth<=1100;rail.className=small?'d':'';for(const x of [$('h1',rail),$('.s',rail),...$$('li',ol),$('#info')]){const r=x.getBoundingClientRect(),dk=small||r.top+r.height/2<cutY;x.classList.toggle('d',dk);x.classList.toggle('l',!dk)}
 const Y=$$('li',ol).map(l=>l.offsetTop+10);let y=Y[0];for(let j=0;j<mid.length;j++)if(mid[j]<=m){const n=mid[j+1];y=n===undefined?Y[j]:Y[j]+(Y[j+1]-Y[j])*Math.min(1,(m-mid[j])/(n-mid[j]))}
 if(scrollY+innerHeight>=document.documentElement.scrollHeight-4){y=Y.at(-1);$$('li',ol).forEach((l,j)=>l.classList.toggle('on',j==Y.length-1))}$('#mk').style.transform=`translateY(${y-4}px)`;$('#mk').className=small||ol.getBoundingClientRect().top+y<cutY?'d':'l'}
addEventListener('scroll',tick,{passive:true});addEventListener('resize',()=>{tick();path()});
/* 땅에서 시작 */
try{history.scrollRestoration='manual'}catch(e){}const down=()=>{path();if(innerWidth>1100)scrollTo(0,document.documentElement.scrollHeight);tick()};down();document.fonts.ready.then(down);addEventListener('load',down,{once:true});
const info=$('#info'),h0=info.innerHTML;let cur=null;const cut=a=>a.slice(0,6).join(', ')+(a.length>6?` 외 ${a.length-6}곳`:'');
function pick(t){cur=t===cur?null:t;const r=cur?D.r[cur]||[]:[],R=Object.fromEntries(r.map(v=>[v[0],v[2]]));document.body.classList.toggle('sel',!!cur);$$('.b').forEach(b=>{const k=b.dataset.t;b.classList.toggle('me',k===cur);b.classList.toggle('up',k!==cur&&R[k]===0);b.classList.toggle('dn',k!==cur&&R[k]===1);b.setAttribute('aria-pressed',k===cur)});
 if(!cur){info.innerHTML=h0;return}const f=s=>r.filter(v=>v[2]==s).sort((a,b)=>b[4]-a[4]).map(v=>v[1]);info.innerHTML=`<b>${D.c[cur].n}의 매입처</b><span>${cut(f(0))||'찾지 못했어요'}</span><b>${D.c[cur].n}의 고객</b><span>${cut(f(1))||'찾지 못했어요'}</span>`}
document.addEventListener('click',e=>{const b=e.target.closest('.b');if(b)pick(b.dataset.t)});addEventListener('keydown',e=>{if((e.key=='Escape'||e.key=='Backspace')&&cur)pick(cur)});window.pick=pick;

}}