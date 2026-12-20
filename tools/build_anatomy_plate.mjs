#!/usr/bin/env node
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "/Users/danielmichael/anatomy/kit/iso-kit.mjs";
import { kitScript } from "/Users/danielmichael/anatomy/scripts/inline-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT_PATH = join(HERE, "..", "assets", "anatomy", "catechetical-triplex-plate.html");

const WIDTH = 620;
const HEIGHT = 390;

const PLATE = { x: -140, y: -68, w: 280, d: 136, r: 8 };
const PLATE_H = 12;
const FOOT_H = 5;

const RAIL_FROM = -108;
const RAIL_TO = 108;

const DRUMS = [
  { id: "hist", label: "I · Historical", x: -72, r: 20, h: 24, angle: -52, detail: "Scripture & Church History (109 Qs)" },
  { id: "log", label: "II · Logical", x: 0, r: 22, h: 32, angle: 0, detail: "Creed, Commandments, Grace (991 Qs)" },
  { id: "lit", label: "III · Liturgical", x: 72, r: 20, h: 28, angle: 52, detail: "Sacraments, Prayer & Rites (20 Lessons)" },
];

const DIAL = [0, -38];
const DIAL_Z = 78;
const DIAL_R = 20;
const DIAL_H = 10;

const P = k.fitProjection(
  [
    ...k.boxCorners(PLATE, -PLATE_H - FOOT_H, 0),
    [0, -38, DIAL_Z + DIAL_H + 14],
  ],
  WIDTH,
  HEIGHT,
  { pad: 28, azimuth: 42 }
);

const at = (pt) => k.iso(pt, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const byDepth = (pts) => [...pts].sort((a, b) => k.depthOf([a[0], a[1], 0], P) - k.depthOf([b[0], b[1], 0], P));

function buildBase() {
  const out = [`<path class="iso-halo" d="${k.haloOf(PLATE, -PLATE_H - FOOT_H, PLATE_H, P)}"/>`];
  for (const [x, y] of byDepth(k.corners(PLATE, 24))) {
    out.push(S(k.cylinder(x, y, 7, -PLATE_H - FOOT_H, 1.6, P, 28), { tone: "lo" }));
    out.push(S(k.cylinder(x, y, 5.4, -PLATE_H - FOOT_H + 1.6, FOOT_H - 1.6, P, 28), { tone: "mid" }));
  }
  out.push(S(k.slabOf(PLATE, -PLATE_H, PLATE_H, P, 8, 1.6), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(PLATE, 5), 0, P), { tone: "lo" }));

  const screws = k.corners(PLATE, 10);
  out.push(L(screws.map(([x, y]) => k.ring(x, y, 2.2, 0, P, 16)).join(""), { tone: "lo" }));
  out.push(D(screws.map(([x, y]) => at([x, y, 0])), { size: 0.5 }));

  // Front ruler strip
  const strip = { x: -116, y: PLATE.y + PLATE.d - 16, w: 232, d: 8, r: 1 };
  out.push(S(k.slabOf(strip, 0, 0.7, P, 3), { tone: "lo", crease: "none" }));
  const ticks = k.topTicks(strip.x + 6, strip.x + strip.w - 6, 4, 5, strip.y + 0.8, 0.7, [2, 3.8], P);
  out.push(L(ticks.minor, { tone: "lo" }), L(ticks.major, { tone: "mid" }));
  out.push(D([at([strip.x + 3, strip.y + 4, 0.7]), at([strip.x + strip.w - 3, strip.y + 4, 0.7])], { size: 0.45 }));

  // Engraved label plate on front-right
  const lbl = { x: 64, y: 26, w: 58, d: 18, r: 1.5 };
  out.push(S(k.slabOf(lbl, 0, 0.8, P, 3), { tone: "hi", crease: "none" }));
  const rulesD = [0, 1, 2].map((i) => {
    const ry = lbl.y + 5.2 + i * 3.8;
    const p1 = at([lbl.x + 5, ry, 0.8]);
    const p2 = at([lbl.x + lbl.w - (i === 2 ? 16 : 6), ry, 0.8]);
    return `M${p1[0].toFixed(2)},${p1[1].toFixed(2)} L${p2[0].toFixed(2)},${p2[1].toFixed(2)}`;
  }).join("");
  out.push(L(rulesD, { tone: "lo", free: true }));
  out.push(D([at([lbl.x + 3, lbl.y + 3, 0.8]), at([lbl.x + lbl.w - 3, lbl.y + 3, 0.8])], { size: 0.4 }));
  return out.join("");
}

function buildGantryBack() {
  const out = [];
  // Rear posts & crossbeam behind drums
  for (const px of [-36, 36]) {
    out.push(S(k.cylinder(px, -38, 4.5, 0, DIAL_Z + 4, P, 24), { tone: "mid" }));
    out.push(S(k.cylinder(px, -38, 6.5, 0, 4, P, 24), { tone: "lo" }));
  }
  out.push(S(k.slabOf({ x: -44, y: -42, w: 88, d: 8, r: 2 }, DIAL_Z - 4, 6, P, 4, 0.6), { tone: "mid" }));
  return out.join("");
}

function buildRails() {
  const out = [];
  for (const y of [-16, 12]) {
    out.push(S(k.slabOf({ x: RAIL_FROM, y, w: RAIL_TO - RAIL_FROM, d: 4.5, r: 1 }, 0, 3.2, P, 3, 0.4), { tone: "mid" }));
    out.push(D([RAIL_FROM + 6, RAIL_TO - 6].map((x) => at([x, y + 2.25, 3.2])), { size: 0.4 }));
  }
  for (const x of [RAIL_FROM - 5, RAIL_TO]) {
    out.push(S(k.slabOf({ x, y: -19, w: 5, d: 38, r: 1.2 }, 0, 7, P, 3, 0.5), { tone: "mid" }));
    out.push(D([at([x + 2.5, -14, 7]), at([x + 2.5, 14, 7])], { size: 0.45 }));
  }
  return out.join("");
}

function buildDrums() {
  const sorted = [...DRUMS].sort((a, b) => k.depthOf([a.x, -2, 0], P) - k.depthOf([b.x, -2, 0], P));
  const out = [];
  for (const d of sorted) {
    out.push(`<g class="method-drum" data-method="${d.id}" style="cursor:pointer">`);
    // Plinth
    out.push(S(k.slabOf({ x: d.x - d.r - 3, y: -d.r - 5, w: (d.r + 3) * 2, d: (d.r + 3) * 2, r: 4 }, 3.2, 4, P, 4, 0.5), { tone: "lo" }));
    // Main drum body
    out.push(S(k.cylinder(d.x, -2, d.r, 7.2, d.h, P, 36), { tone: "hi" }));
    // Upper collar
    out.push(S(k.cylinder(d.x, -2, d.r * 0.62, 7.2 + d.h, 4.5, P, 32), { tone: "mid" }));
    // Top cap pin
    out.push(S(k.cylinder(d.x, -2, 3.2, 7.2 + d.h + 4.5, 3, P, 20), { tone: "lit", id: `pin-${d.id}` }));
    out.push(L(k.ring(d.x, -2, d.r * 0.82, 7.2 + d.h, P, 32), { tone: "lo" }));
    out.push(`</g>`);
  }
  return out.join("");
}

function buildCarriageAndDial() {
  const out = [];
  // Sliding carriage at x=0 (moved via transform in JS)
  const car = { x: -24, y: 18, w: 48, d: 22, r: 3 };
  out.push(`<g id="carriage-group">`);
  out.push(S(k.slabOf(car, 3.2, 6, P, 4, 0.6), { tone: "hi" }));
  // Bushings on front rail
  for (const bx of [-16, 16]) {
    out.push(S(k.cylinder(bx, 14.2, 3.8, 2.5, 4.5, P, 20), { tone: "mid" }));
  }
  // Knurled control knob
  out.push(S(k.cylinder(0, 29, 7.5, 9.2, 8, P, 28), { tone: "mid" }));
  out.push(L(k.knurl(0, 29, 7.5, 9.2, 17.2, 18, P), { tone: "lo" }));
  // Pointer index tip
  out.push(S(k.cylinder(0, 18, 2.2, 9.2, 10, P, 16), { tone: "lit" }));
  out.push(`</g>`);

  // Central Dial Gauge on gantry
  out.push(S(k.cylinder(DIAL[0], DIAL[1], DIAL_R, DIAL_Z, DIAL_H, P, 36), { tone: "mid" }));
  out.push(S(k.cylinder(DIAL[0], DIAL[1], DIAL_R - 3, DIAL_Z + DIAL_H, 1.4, P, 36), { tone: "hi" }));
  const dticks = k.radialTicks(DIAL[0], DIAL[1], DIAL_R - 3, 24, 5, DIAL_Z + DIAL_H + 1.4, [1.8, 3.4], P);
  out.push(L(dticks.minor, { tone: "lo" }), L(dticks.major, { tone: "mid" }));
  out.push(`<path id="dial-needle" class="iso-line iso-lit" data-free="end" d=""/>`);
  out.push(D([at([DIAL[0], DIAL[1], DIAL_Z + DIAL_H + 1.6])], { size: 1.4, tone: "lit" }));
  return out.join("");
}

const svgBody = buildBase() + buildGantryBack() + buildRails() + buildDrums() + buildCarriageAndDial();
const svg = k.figureSvg({
  width: WIDTH,
  height: HEIGHT,
  label: "Catechetical Triplex Indexer: Historical, Logical, and Liturgical Methods",
  body: svgBody,
});

const card = k.plateHtml({
  fig: "Fig 1",
  title: "Catechetical Triplex Indexer",
  body: svg,
  hint: "Click a drum or press 1–3 / ← →",
  readout: "II · Logical · 991 Qs",
  keys: [
    { mark: "lo", label: "Base & Plinths" },
    { mark: "mid", label: "Gantry & Rails" },
    { mark: "hi", label: "Method Drums" },
    { mark: "lit", label: "Active Index & Needle" },
  ],
  caption: "Deharbe’s Triple Catechetical Method: Historical narrative, Logical synthesis, and Liturgical life.",
});

const liveJs = `
(function(){
  var P = ${JSON.stringify(P)};
  var DRUMS = ${JSON.stringify(DRUMS)};
  var DIAL = ${JSON.stringify(DIAL)};
  var DIAL_Z = ${DIAL_Z};
  var DIAL_H = ${DIAL_H};
  var DIAL_R = ${DIAL_R};

  var curIdx = 1;
  var curX = DRUMS[1].x;
  var curAngle = DRUMS[1].angle;
  var targetX = curX;
  var targetAngle = curAngle;
  var lastClick = 0;

  var carriageEl = document.getElementById("carriage-group");
  var needleEl = document.getElementById("dial-needle");
  var readoutEl = document.querySelector(".iso-readout");
  var svgEl = document.getElementById("triplex-svg");

  function setTheme(t) {
    document.documentElement.setAttribute("data-theme", t === "dark" ? "dark" : "light");
    document.body.classList.toggle("dark", t === "dark");
  }
  try {
    var saved = localStorage.getItem("cursus-theme");
    if (saved) setTheme(saved);
  } catch (e) {}
  window.addEventListener("message", function(ev) {
    if (ev.data && ev.data.__cursus === 1 && ev.data.op === "theme") {
      setTheme(ev.data.theme);
    }
  });

  function isoPt(x, y, z) {
    return iso([x, y, z], P);
  }

  function renderState(x, angleDeg) {
    var p0 = isoPt(0, 0, 0);
    var p1 = isoPt(x, 0, 0);
    var dx = p1[0] - p0[0];
    var dy = p1[1] - p0[1];
    if (carriageEl) {
      carriageEl.setAttribute("transform", "translate(" + dx.toFixed(2) + "," + dy.toFixed(2) + ")");
    }
    if (needleEl) {
      var rad = (angleDeg - 90) * Math.PI / 180;
      var nx = DIAL[0] + Math.cos(rad) * (DIAL_R - 5.5);
      var ny = DIAL[1] + Math.sin(rad) * (DIAL_R - 5.5);
      var c = isoPt(DIAL[0], DIAL[1], DIAL_Z + DIAL_H + 1.5);
      var tip = isoPt(nx, ny, DIAL_Z + DIAL_H + 1.5);
      needleEl.setAttribute("d", "M" + c[0].toFixed(2) + "," + c[1].toFixed(2) + " L" + tip[0].toFixed(2) + "," + tip[1].toFixed(2));
    }
  }

  function selectMethod(idx) {
    curIdx = (idx + DRUMS.length) % DRUMS.length;
    var d = DRUMS[curIdx];
    targetX = d.x;
    targetAngle = d.angle;
    if (readoutEl) readoutEl.textContent = d.label + " · " + d.detail;
    lastClick = performance.now();
  }

  document.querySelectorAll(".method-drum").forEach(function(el) {
    el.addEventListener("click", function() {
      var id = el.getAttribute("data-method");
      var idx = DRUMS.findIndex(function(d) { return d.id === id; });
      if (idx >= 0) selectMethod(idx);
    });
  });

  window.addEventListener("keydown", function(e) {
    if (e.key === "ArrowRight") selectMethod(curIdx + 1);
    else if (e.key === "ArrowLeft") selectMethod(curIdx - 1);
    else if (e.key === "1") selectMethod(0);
    else if (e.key === "2") selectMethod(1);
    else if (e.key === "3") selectMethod(2);
  });

  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var prev = performance.now();
  function tick(now) {
    var dt = Math.min(0.05, (now - prev) / 1000);
    prev = now;
    if (!reduced && now - lastClick > 4500) {
      var tourIdx = Math.floor((now / 3200) % DRUMS.length);
      if (tourIdx !== curIdx) {
        curIdx = tourIdx;
        targetX = DRUMS[curIdx].x;
        targetAngle = DRUMS[curIdx].angle;
        if (readoutEl) readoutEl.textContent = DRUMS[curIdx].label + " · " + DRUMS[curIdx].detail;
      }
    }
    var k = reduced ? 1 : 1 - Math.exp(-8 * dt);
    curX += (targetX - curX) * k;
    curAngle += (targetAngle - curAngle) * k;
    renderState(curX, curAngle);
    requestAnimationFrame(tick);
  }
  renderState(curX, curAngle);
  requestAnimationFrame(tick);
})();
`;

const html = k.pageHtml({
  title: "Fig 1 — Catechetical Triplex Indexer",
  body: `<div style="max-width:740px;margin:0 auto;padding:12px">${card}</div>`,
  script: kitScript() + liveJs,
  theme: "light",
});

// Add dark-theme CSS overrides matching Cursus/Mensura palette
const customCss = `
<style>
  :root[data-theme="dark"] body, body.dark {
    --iso-paper: #15110d;
    --iso-card: #1e1812;
    --iso-ink: #efe6d5;
    --iso-mute: #afa08b;
    --iso-line: #3e3226;
    --iso-lo: #241c14;
    --iso-mid: #34291d;
    --iso-hi: #4b3b2a;
    --iso-top: #5c4834;
    --iso-side-l: #2b2218;
    --iso-side-r: #1d160f;
    --iso-lit: #e05a5d;
    --iso-stroke: #d4ae5a;
    background: #15110d;
    color: #efe6d5;
  }
  :root[data-theme="light"] body {
    --iso-paper: #f7f0de;
    --iso-card: #fbf7ed;
    --iso-ink: #22190f;
    --iso-mute: #6b5d4e;
    --iso-line: #d9cbae;
    --iso-lit: #a11a1e;
    background: #f7f0de;
    color: #22190f;
  }
</style>
`;

writeFileSync(OUT_PATH, html.replace("</head>", customCss + "</head>"), "utf8");
console.log("Wrote Anatomy plate:", OUT_PATH);
