// Fig: Kapasitif dokunmatik ekran test düzeneği.
// Taban plakası üstünde bir ekran yığını (panel + ITO satır/sütun ızgarası + cam çerçevesi),
// yanda kontrol çipi ve şerit kablo; iki yan ray üzerinde gezen bir köprü ve dikey "robot parmak".
// Zaman çizelgesi: location.hash içinde JSON beats; window.__setT(t) ile kare kare sürülür.
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "../../../kit/iso-kit.mjs";
import { kitScript } from "../../../scripts/inline-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const WIDTH = 620, HEIGHT = 470;

const PLATE = { x: -140, y: -86, w: 280, d: 172, r: 8 };
const PLATE_H = 12, FOOT_H = 5;
const SCREEN = { x: -78, y: -50, w: 156, d: 100, r: 7 };
const PANEL_H = 8;                 // ekran paneli
const SENSOR_Z = PANEL_H, SENSOR_H = 3;
const GRID_Z = SENSOR_Z + SENSOR_H; // ızgara yüzeyi
const GLASS_Z = GRID_Z + 9;         // ön cam (saydam: yalnız çizgileri)
const COLS = [-60, -42, -24, -6, 12, 30, 48, 66].map((x) => x - 3);
const ROWS = [-36, -22, -8, 6, 20, 34];
const RAIL_X = [-122, 122];
const BRIDGE_Z = 86;
const FINGER_R = 5.2;
const CHIP = { x: 86, y: 28, w: 24, d: 26, r: 2 };

const P = k.fitProjection(
  [...k.boxCorners(PLATE, -PLATE_H - FOOT_H, 0), [RAIL_X[0], -60, BRIDGE_Z + 12], [RAIL_X[1], 60, BRIDGE_Z + 12], [RAIL_X[0], 60, BRIDGE_Z + 12], [RAIL_X[1], -60, BRIDGE_Z + 12]],
  WIDTH, HEIGHT, { pad: 26, azimuth: 40 },
);
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const byDepth = (pts) => [...pts].sort((a, b) => k.depthOf([a[0], a[1], 0], P) - k.depthOf([b[0], b[1], 0], P));

function plate() {
  const out = [`<path class="iso-halo" d="${k.haloOf(PLATE, -PLATE_H - FOOT_H, PLATE_H, P)}"/>`];
  for (const [x, y] of byDepth(k.corners(PLATE, 22))) {
    out.push(S(k.cylinder(x, y, 7, -PLATE_H - FOOT_H, 1.6, P, 28), { tone: "lo" }));
    out.push(S(k.cylinder(x, y, 5.4, -PLATE_H - FOOT_H + 1.6, FOOT_H - 1.6, P, 28), { tone: "mid" }));
  }
  out.push(S(k.slabOf(PLATE, -PLATE_H, PLATE_H, P, 8, 1.6), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(PLATE, 5), 0, P), { tone: "lo" }));
  const screws = k.corners(PLATE, 10);
  out.push(L(screws.map(([x, y]) => k.ring(x, y, 2.2, 0, P, 16)).join(""), { tone: "lo" }));
  out.push(D(screws.map(([x, y]) => at([x, y, 0])), { size: 0.5 }));
  // ön kenarda cetvel şeridi
  const strip = { x: -100, y: PLATE.y + PLATE.d - 15, w: 170, d: 7, r: 1 };
  out.push(S(k.slabOf(strip, 0, 0.6, P, 3), { tone: "lo", crease: "none" }));
  const t = k.topTicks(strip.x + 4, strip.x + strip.w - 4, 4, 5, strip.y + 0.8, 0.6, [2, 3.6], P);
  out.push(L(t.minor, { tone: "lo" }), L(t.major, { tone: "mid" }));
  // etiket plakası
  const label = { x: -128, y: -74, w: 34, d: 16, r: 1.5 };
  out.push(S(k.slabOf(label, 0, 0.8, P, 3), { tone: "lo", crease: "none" }));
  for (const yy of [-70, -66, -62]) out.push(L(k.lineOnTop([label.x + 4, yy], [label.x + label.w - 4, yy], 0.8, P), { tone: "faint", free: "both" }));
  return out.join("");
}

function rails() {
  const out = [];
  for (const x of RAIL_X) {
    out.push(S(k.slabOf({ x: x - 4, y: -72, w: 8, d: 144, r: 1.2 }, 0, 4, P, 3, 0.4), { tone: "mid" }));
    out.push(L(k.lineOnTop([x, -70], [x, 70], 4, P), { tone: "faint" }));
    for (const y of [-78, 72]) out.push(S(k.slabOf({ x: x - 6, y, w: 12, d: 6, r: 1.2 }, 0, 9, P, 3, 0.5), { tone: "mid" }));
    out.push(D([at([x, -66, 4]), at([x, 66, 4])], { size: 0.45 }));
  }
  return out.join("");
}

function screen() {
  const out = [`<path class="iso-halo" d="${k.haloOf(k.insetPlan(SCREEN, -2), 0, 0.1, P)}" style="filter:blur(3px)"/>`];
  out.push(S(k.slabOf(SCREEN, 0, PANEL_H, P, 8, 0.8), { tone: "mid" }));
  out.push(S(k.slabOf(k.insetPlan(SCREEN, 1), SENSOR_Z, SENSOR_H, P, 8, 0.5), { tone: "lo", crease: "lo" }));
  // sütun elektrotları (alt katman, y boyunca)
  for (const x of COLS) out.push(S(k.slabOf({ x: x - 1.6, y: SCREEN.y + 6, w: 3.2, d: SCREEN.d - 12, r: 0.6 }, GRID_Z, 0.5, P, 2), { tone: "lo", crease: "none", flat: true }));
  // satır elektrotları (üst katman, x boyunca, aralarında yalıtkan)
  for (const y of ROWS) out.push(S(k.slabOf({ x: SCREEN.x + 6, y: y - 1.6, w: SCREEN.w - 12, d: 3.2, r: 0.6 }, GRID_Z + 0.8, 0.5, P, 2), { tone: "mid", crease: "none", flat: true }));
  // kesişim noktaları
  const nodes = [];
  for (const x of COLS) for (const y of ROWS) nodes.push(at([x, y, GRID_Z + 1.3]));
  out.push(D(nodes, { size: 0.35, tone: "lo" }));
  // tarama ışıkları (canlı katman): her elektrot için üstte parlayan çizgi
  COLS.forEach((x, i) => out.push(`<path data-col="${i}" class="iso-line" data-tone="lit" style="opacity:0;stroke-width:2.2" d="${k.lineOnTop([x, SCREEN.y + 7], [x, SCREEN.y + SCREEN.d - 7], GRID_Z + 0.6, P)}"/>`));
  ROWS.forEach((y, i) => out.push(`<path data-row="${i}" class="iso-line" data-tone="lit" style="opacity:0;stroke-width:2.2" d="${k.lineOnTop([SCREEN.x + 7, y], [SCREEN.x + SCREEN.w - 7, y], GRID_Z + 1.4, P)}"/>`));
  // ön cam: dört köşe direği + saydam çerçeve çizgisi
  for (const [x, y] of byDepth(k.corners(SCREEN, 5))) out.push(S(k.cylinder(x, y, 1.8, GRID_Z, GLASS_Z - GRID_Z, P, 16), { tone: "mid", crease: "none" }));
  return out.join("");
}

function glass() {
  const out = [];
  out.push(L(k.planOutline(SCREEN, GLASS_Z, P), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(SCREEN, 2.5), GLASS_Z, P), { tone: "faint" }));
  out.push(D(k.corners(SCREEN, 5).map(([x, y]) => at([x, y, GLASS_Z])), { size: 0.5 }));
  return out.join("");
}

function controller() {
  const out = [];
  // şerit kablo: ekran kenarından çipe
  const flex = { x: SCREEN.x + SCREEN.w, y: 34, w: CHIP.x - SCREEN.x - SCREEN.w, d: 10, r: 0.5 };
  out.push(S(k.slabOf(flex, 0.4, 0.6, P, 2), { tone: "lo", crease: "none" }));
  for (const yy of [36, 38, 40, 42]) out.push(L(k.lineOnTop([flex.x, yy], [flex.x + flex.w, yy], 1, P), { tone: "faint" }));
  out.push(S(k.slabOf(CHIP, 0, 4, P, 3, 0.6), { tone: "hi", crease: "lo" }));
  out.push(L(k.planOutline(k.insetPlan(CHIP, 3), 4, P, 3), { tone: "faint" }));
  const pins = [];
  for (let i = 0; i < 5; i++) { pins.push(at([CHIP.x + 4 + i * 4, CHIP.y + CHIP.d + 1, 1])); pins.push(at([CHIP.x + CHIP.w + 1, CHIP.y + 4 + i * 4.4, 1])); }
  out.push(D(pins, { size: 0.45, tone: "mid" }));
  out.push(`<circle data-part="led" cx="${at([CHIP.x + 7, CHIP.y + 7, 4])[0]}" cy="${at([CHIP.x + 7, CHIP.y + 7, 4])[1]}" r="1.6" fill="var(--anatomy-lit)" opacity=".15"/>`);
  out.push(k.faceTextSvg(k.topMatrix([CHIP.x + 12, CHIP.y + 18], 4, P, "x"), "TC-01", { size: 3, tone: "lo", anchor: "middle" }));
  return out.join("");
}

// köprü: iki yan direk + kiriş, y boyunca kayar. Araba x boyunca kayar, parmak z boyunca iner.
function bridge() {
  const out = [];
  for (const x of RAIL_X) {
    out.push(S(k.slabOf({ x: x - 7, y: -7, w: 14, d: 14, r: 2 }, 4, 8, P, 4, 0.6), { tone: "mid" }));
    out.push(S(k.cylinder(x, 0, 3.4, 12, BRIDGE_Z - 12, P, 24), { tone: "mid", crease: "none" }));
  }
  out.push(S(k.slabOf({ x: RAIL_X[0] - 6, y: -6, w: RAIL_X[1] - RAIL_X[0] + 12, d: 12, r: 2 }, BRIDGE_Z, 8, P, 4, 0.6), { tone: "mid" }));
  out.push(L(k.lineOnTop([RAIL_X[0] + 4, 0], [RAIL_X[1] - 4, 0], BRIDGE_Z + 8, P), { tone: "faint" }));
  const t = k.topTicks(RAIL_X[0] + 10, RAIL_X[1] - 10, 5, 5, 3.5, BRIDGE_Z + 8, [1.6, 3], P);
  out.push(L(t.minor, { tone: "lo" }), L(t.major, { tone: "mid" }));
  return out.join("");
}

function carriage() {
  const out = [];
  out.push(S(k.slabOf({ x: -11, y: -10, w: 22, d: 20, r: 2.5 }, BRIDGE_Z - 6, 18, P, 4, 0.6), { tone: "hi", crease: "lo" }));
  out.push(S(k.cylinder(0, 13, 3, BRIDGE_Z + 2, 6, P, 20), { tone: "mid" }));
  out.push(L(k.knurl(0, 13, 3, BRIDGE_Z + 2, BRIDGE_Z + 8, 18, P), { tone: "lo" }));
  out.push(D([at([-7, -6, BRIDGE_Z + 12]), at([7, -6, BRIDGE_Z + 12])], { size: 0.45 }));
  return out.join("");
}

function finger() {
  const out = [];
  out.push(S(k.cylinder(0, 0, 2.2, 22, 46, P, 20), { tone: "mid", crease: "none" }));
  out.push(S(k.cylinder(0, 0, FINGER_R, 0, 22, P, 32, 1.6), { tone: "hi", lit: true }));
  out.push(L([6, 12, 18].map((z) => k.sideArc(0, 0, FINGER_R, z, P, 20)).join(""), { tone: "faint" }));
  return out.join("");
}

const pos = (c, r) => [COLS[c], ROWS[r]];
const svg = k.figureSvg({
  width: WIDTH, height: HEIGHT,
  label: "Kapasitif dokunmatik ekran test düzeneği: satır ve sütun elektrot ızgarası, kontrol çipi ve iki eksende gezen robot parmak.",
  body: [
    plate(), rails(), controller(), screen(),
    `<g data-part="shadow"><ellipse data-part="spot" cx="0" cy="0" rx="9" ry="5" fill="#000" opacity=".0"/></g>`,
    `<g data-part="pulse"><path data-part="ring" class="iso-line" data-tone="lit" style="opacity:0;stroke-width:1.4" d="${k.ring(0, 0, 8, GRID_Z + 1.5, P, 40)}"/><circle data-part="node" r="2.6" fill="var(--anatomy-lit)" opacity="0"/></g>`,
    glass(),
    `<g data-part="bridge">${bridge()}<g data-part="carriage">${carriage()}<g data-part="finger">${finger()}</g></g></g>`,
  ],
});

const live = `
const P = ${JSON.stringify(P)};
const COLS = ${JSON.stringify(COLS)}, ROWS = ${JSON.stringify(ROWS)};
const GLASS_Z = ${GLASS_Z}, GRID_Z = ${GRID_Z}, BRIDGE_Z = ${BRIDGE_Z};
const svg = document.querySelector(".iso-stage svg");
const q = (s) => svg.querySelector(s);
const bridgeEl = q('[data-part="bridge"]'), carriageEl = q('[data-part="carriage"]'), fingerEl = q('[data-part="finger"]');
const ringEl = q('[data-part="ring"]'), nodeEl = q('[data-part="node"]'), pulseEl = q('[data-part="pulse"]'), led = q('[data-part="led"]');
const spot = q('[data-part="spot"]');
const cols = [...svg.querySelectorAll("[data-col]")], rows = [...svg.querySelectorAll("[data-row]")];
const readout = document.querySelector("[data-readout]");
// beats: [{t0,t1,mode:"idle|charge|scan|touch|glove",c,r}]
let beats = [];
try { beats = JSON.parse(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
if (!beats.length) beats = [{t0:0,t1:3,mode:"touch",c:2,r:1},{t0:3,t1:6,mode:"scan",c:5,r:3},{t0:6,t1:9,mode:"glove",c:4,r:2},{t0:9,t1:12,mode:"charge",c:3,r:2}];
const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const isoXY = (x, y, z) => { const v = iso([x, y, z], P); return v; };
const UP = 62; // parmağın kalkık yüksekliği (cam üstü)
function stateAt(t) {
  let b = beats[0];
  for (const x of beats) if (t >= x.t0) b = x;
  const prev = beats[Math.max(0, beats.indexOf(b) - 1)];
  const u = t - b.t0, len = b.t1 - b.t0;
  // konuma kay (ilk 0.7 sn), in (0.7-1.1), basılı tut, kalk (son 0.4)
  const k = ease(u / 0.7);
  const px = prev.c ?? b.c, py = prev.r ?? b.r;
  const x = COLS[px] + (COLS[b.c] - COLS[px]) * k, y = ROWS[py] + (ROWS[b.r] - ROWS[py]) * k;
  const presses = b.mode === "touch" || b.mode === "scan" || b.mode === "glove";
  let lift = UP;
  if (presses) { const down = ease((u - 0.7) / 0.4), up = ease((u - (len - 0.45)) / 0.4); lift = UP * (1 - down + up); }
  return { b, u, len, x, y, lift, touching: presses && lift < 0.5 };
}
function draw(t) {
  const s = stateAt(t), b = s.b;
  bridgeEl.setAttribute("transform", translateAlong(P, [0, s.y, 0]));
  carriageEl.setAttribute("transform", translateAlong(P, [s.x, 0, 0]));
  fingerEl.setAttribute("transform", translateAlong(P, [0, 0, GLASS_Z + s.lift]));
  const g = isoXY(s.x, s.y, GLASS_Z);
  spot.setAttribute("cx", g[0]); spot.setAttribute("cy", g[1]);
  spot.setAttribute("opacity", (0.45 * (1 - s.lift / UP)).toFixed(3));
  // ızgara ışıkları
  let colA = cols.map(() => 0), rowA = rows.map(() => 0), found = 0;
  if (b.mode === "charge") { const w = 0.35 + 0.25 * Math.sin(t * 4); colA = colA.map(() => w); rowA = rowA.map(() => w); }
  if (b.mode === "touch" || b.mode === "scan") {
    const rate = b.mode === "scan" ? 9 : 14; // satır/sn
    const sweep = Math.max(0, s.u - 0.3) * rate;
    rowA = rows.map((_, i) => { const d = (sweep % rows.length) - i; return Math.max(0, 1 - Math.abs(d) * 1.3); });
    if (s.touching) colA[b.c] = 0.9;
    if (s.touching) found = 1;
  }
  cols.forEach((el, i) => el.style.opacity = colA[i].toFixed(3));
  rows.forEach((el, i) => el.style.opacity = rowA[i].toFixed(3));
  // dokunma noktası
  const n = isoXY(COLS[b.c], ROWS[b.r], GRID_Z + 1.5), o = isoXY(0, 0, GRID_Z + 1.5);
  nodeEl.setAttribute("cx", n[0]); nodeEl.setAttribute("cy", n[1]);
  const ph = found ? ((t * 1.6) % 1) : 0, sc = 0.6 + ph * 1.6;
  nodeEl.setAttribute("opacity", found ? "1" : "0");
  ringEl.style.opacity = found ? (1 - ph).toFixed(3) : "0";
  ringEl.setAttribute("transform", "translate(" + n[0] + " " + n[1] + ") scale(" + sc + ") translate(" + (-o[0]) + " " + (-o[1]) + ")");
  led.setAttribute("opacity", found ? (0.6 + 0.4 * Math.sin(t * 20)).toFixed(2) : (b.mode === "glove" ? "0.15" : "0.3"));
  fingerEl.style.opacity = b.mode === "glove" ? "0.55" : "1";
  const text = found ? "satır " + (b.r + 1) + " · sütun " + (b.c + 1) + " · DOKUNMA" : b.mode === "glove" && s.lift < 0.5 ? "sinyal yok · algılanmadı" : b.mode === "charge" ? "ızgara yüklü · bekliyor" : "taranıyor…";
  if (readout.textContent !== text) readout.textContent = text;
}
window.__setT = draw;
draw(0);
`;

const body = k.plateHtml({
  fig: "Fig 1", title: "Dokunmatik ekran", hint: "Robot parmak · ITO ızgara",
  readout: "taranıyor…",
  body: `<div class="iso-stage">${svg}</div>`,
});
const accent = process.argv[2] || "#40e0d0";
const css = `<style>.iso{--anatomy-lit:${accent};--anatomy-page:#0b0b0b}.iso-page{margin:20px auto}.iso-plate-corner{font-size:12px}</style>`;
writeFileSync(join(HERE, "figure.html"), k.pageHtml({ title: "Dokunmatik ekran", theme: "dark", body, script: kitScript() + live }).replace("</head>", css + "</head>"));
console.log("wrote figure.html");
