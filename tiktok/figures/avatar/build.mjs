// Profil fotoğrafı: ön duvarları cam (yalnız çizgi) bir kutu, içinde iki dişli ve mil. "İçini Gör".
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "../../../kit/iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const W = 400, H = 400;
const BOX = { x: -50, y: -50, w: 100, d: 100, r: 4 };
const TOP = 92, WALL = 5, FLOOR = 6;
const P = k.fitProjection([...k.boxCorners(BOX, -6, TOP)], W, H, { pad: 46, azimuth: 45 });
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);

function gearRing(cx, cy, r, teeth, depth = 4.5) {
  const pts = [];
  for (let i = 0; i < teeth; i++) {
    const a0 = (i / teeth) * Math.PI * 2, st = (Math.PI * 2) / teeth;
    for (const [f, rr] of [[0.0, r], [0.18, r + depth], [0.5, r + depth], [0.68, r]]) {
      const a = a0 + f * st; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
    }
  }
  return pts;
}

function gear(cx, cy, r, z, h, teeth, lit, rot = 0) {
  const back = [], front = [], st = (Math.PI * 2) / teeth, dep = 4.6;
  const centerDepth = k.depthOf([cx, cy, z], P);
  for (let i = 0; i < teeth; i++) {
    const a0 = rot + i * st;
    const q = [[a0 + st * 0.1, r - 1], [a0 + st * 0.4, r - 1], [a0 + st * 0.32, r + dep], [a0 + st * 0.18, r + dep]]
      .map(([a, rr]) => [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
    const mid = a0 + st * 0.25;
    const d = k.depthOf([cx + Math.cos(mid) * r, cy + Math.sin(mid) * r, z], P);
    (d < centerDepth ? back : front).push({ d, svg: S(k.extrude(q, z, h, P), { tone: "hi", crease: "lo", lit }) });
  }
  const out = [];
  back.sort((a, b) => a.d - b.d).forEach((t) => out.push(t.svg));
  out.push(S(k.cylinder(cx, cy, r, z, h, P, 72, 0.4), { tone: "hi", crease: "lo", lit }));
  front.sort((a, b) => a.d - b.d).forEach((t) => out.push(t.svg));
  out.push(L(k.ring(cx, cy, r - 4, z + h, P, 64), { tone: "lo" }));
  out.push(L(k.ring(cx, cy, r * 0.5, z + h, P, 48), { tone: "faint" }));
  out.push(S(k.cylinder(cx, cy, r * 0.26, z + h, 2.4, P, 32), { tone: "mid" }));
  out.push(D([0, 1, 2, 3, 4, 5].map((i) => { const a = (i / 6) * Math.PI * 2; return at([cx + Math.cos(a) * r * 0.38, cy + Math.sin(a) * r * 0.38, z + h]); }), { size: 0.8, tone: "lo" }));
  out.push(D([at([cx, cy, z + h + 2.4])], { size: 1.3, tone: "hi" }));
  return out.join("");
}

const body = [];
body.push(`<path class="iso-halo" d="${k.haloOf(k.insetPlan(BOX, -4), -6, 6, P)}"/>`);
// taban
body.push(S(k.slabOf(BOX, -6, FLOOR, P, 4, 1), { tone: "mid" }));
// arka duvarlar (x ve y), ön duvarlar cam
body.push(S(k.slabOf({ x: BOX.x, y: BOX.y, w: BOX.w, d: WALL, r: 1 }, 0, TOP, P, 2, 0.6), { tone: "mid" }));
body.push(S(k.slabOf({ x: BOX.x, y: BOX.y + WALL, w: WALL, d: BOX.d - WALL, r: 1 }, 0, TOP, P, 2, 0.6), { tone: "mid" }));
// arka duvarlarda cıvatalar ve oluk
body.push(D([[-38, -45], [38, -45]].flatMap(([x, y]) => [at([x, BOX.y + WALL, 12]), at([x, BOX.y + WALL, TOP - 12])]), { size: 0.8 }));
body.push(D([[-45, -30], [-45, 38]].flatMap(([x, y]) => [at([BOX.x + WALL, y, 12]), at([BOX.x + WALL, y, TOP - 12])]), { size: 0.8 }));
// mil ve dişliler
body.push(S(k.cylinder(-8, -8, 3.4, 0, 30, P, 24), { tone: "mid", crease: "none" }));
body.push(S(k.cylinder(30, 27, 2.6, 0, 30, P, 24), { tone: "mid", crease: "none" }));
body.push(gear(-8, -8, 29, 30, 9, 22, true));
body.push(gear(30, 27, 15, 30, 9, 11, false, 0.2));
// cam ön yüzler: kenar çizgileri
const c = [[BOX.x + BOX.w, BOX.y], [BOX.x, BOX.y + BOX.d]];
body.push(L(c.map(([x, y]) => `M${at([x, y, 0]).join(" ")}L${at([x, y, TOP]).join(" ")}`).join(""), { tone: "mid" }));
// üst: yalnız arka iki kenar (ön yarı kesit)
const tl = (a, b) => k.lineOnTop(a, b, TOP, P);
body.push(L(tl([BOX.x, BOX.y], [BOX.x + BOX.w, BOX.y]) + tl([BOX.x, BOX.y], [BOX.x, BOX.y + BOX.d]), { tone: "hi" }));
body.push(D([at([BOX.x, BOX.y, TOP]), at([BOX.x + BOX.w, BOX.y, TOP]), at([BOX.x, BOX.y + BOX.d, TOP])], { size: 1.1 }));

const svg = k.figureSvg({ width: W, height: H, label: "İçini Gör: içinde dişliler görünen kutu", body, standalone: "dark" });
const accent = process.argv[2] || "#40e0d0";
const mix = (f) => "#" + [1, 3, 5].map((i) => Math.round(parseInt(accent.slice(i, i + 2), 16) * f).toString(16).padStart(2, "0")).join("");
writeFileSync(join(HERE, "avatar.svg"), svg.replace("</style>", `.iso{--anatomy-lit:${accent};--anatomy-lit-top:${mix(0.42)};--anatomy-lit-shade:${mix(0.26)}}</style>`));
console.log("wrote avatar.svg");
