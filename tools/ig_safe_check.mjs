#!/usr/bin/env node
// ig_safe_check.mjs: Instagram Reels safe-zone gate for a HyperFrames project (1080x1920).
// Seeks the GSAP timeline (window.__timelines[id]) every --step seconds and reports:
//   OFF-FRAME : a visible text/card element is cut by the canvas edge (not full-bleed, not clipped by its own parent)
//   UI-ZONE   : visible text sits under Instagram's UI (top bar, bottom caption/name area, right icon column)
//   MARGIN    : visible text closer than --margin px to the left/right edge
//   TEXT-SIZE : visible text with computed font-size < 36 px (< 28 px for monospace)
//   HAIRLINE  : visible border/outline/rule thinner than 3 px on elements > 40x40 px (warning)
//   GRAIN     : SVG feTurbulence or element with id/class matching grain|noise and opacity > 0
//   INK       : background colour darker than #111316 behind visible text
// Opt out per element with data-bleed (intentional bleed) or data-safe-ignore.
// Usage: node tools/ig_safe_check.mjs <projectDir> [--step 0.5] [--margin 60] [--min-hold 0.5] [--no-style] [--json out.json]
// Environment (floor plans, rooms, backdrops the camera crops on purpose): mark the container data-bleed.
// Exit 1 when blocking issues exist (OFF-FRAME, UI-ZONE, TEXT-SIZE, GRAIN, INK); MARGIN and HAIRLINE are warnings.
import { createRequire } from "module";
import http from "http";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const TOOLBOX = process.env.STUDIO_TOOLBOX
  || path.join(path.dirname(fileURLToPath(import.meta.url)), "..", ".toolbox");
process.env.PLAYWRIGHT_BROWSERS_PATH ||= path.join(TOOLBOX, "ms-playwright");
const require = createRequire(path.join(TOOLBOX, "node", "node_modules") + path.sep);
const { chromium } = require("playwright");

const args = process.argv.slice(2);
const dir = path.resolve(args[0] || ".");
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const STEP = parseFloat(opt("--step", "0.5"));
const MARGIN = parseInt(opt("--margin", "60"), 10);
const JSON_OUT = opt("--json", null);
const MIN_HOLD = parseFloat(opt("--min-hold", "0.5")); // seconds a problem must persist (exits/whips that cross the edge are fine)
const STYLE = !args.includes("--no-style");

// Instagram Reels UI over a 1080x1920 frame (measured on post 5, Samsung, 2026-11).
const ZONES = {
  top: { x0: 0, y0: 0, x1: 1080, y1: 200 },          // "Reels" header + camera icon
  bottom: { x0: 0, y0: 1530, x1: 1080, y1: 1920 },   // profile name, follow, caption, audio, progress bar
  right: { x0: 960, y0: 950, x1: 1080, y1: 1530 },   // like / comment / share / save column
};

const MIME = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".ttf": "font/ttf",
  ".mp4": "video/mp4", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".aac": "audio/aac" };
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": MIME[path.extname(p).toLowerCase()] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, r));
const port = server.address().port;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
await page.waitForFunction(() => window.__timelines && Object.keys(window.__timelines).length > 0, null, { timeout: 20000 });
await page.evaluate(() => document.fonts.ready);
const duration = await page.evaluate(() => {
  const root = document.querySelector("[data-composition-id]");
  return parseFloat(root?.dataset.duration) || Object.values(window.__timelines)[0].duration();
});

const scan = ([t, Z, M, STYLE]) => {
  const tl = Object.values(window.__timelines)[0];
  tl.seek(t, false);
  const root = document.querySelector("[data-composition-id]") || document.body;
  const W = 1080, H = 1920, out = [];
  const name = el => el.id ? `#${el.id}` : `${el.tagName.toLowerCase()}${el.classList.length ? "." + [...el.classList].join(".") : ""}`;
  const pathOf = el => { const parts = []; for (let e = el; e && e !== root && parts.length < 3; e = e.parentElement) parts.unshift(name(e)); return parts.join(" > "); };
  const ownText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
  const parseColor = str => {
    if (!str || str === "transparent") return null;
    let m = str.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+))?\s*\)$/i);
    if (m) return { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : +m[4] };
    m = str.match(/^color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\s*\)$/i);
    if (m) return { r: +m[1] * 255, g: +m[2] * 255, b: +m[3] * 255, a: m[4] === undefined ? 1 : +m[4] };
    return null;
  };
  const toHex = c => "#" + [c.r, c.g, c.b].map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("").toUpperCase();
  const luma = c => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  const MIN_INK_LUMA = 0.2126 * 17 + 0.7152 * 19 + 0.0722 * 22; // #111316
  const visChain = el => {
    let op = 1, hidden = false, clip = { x0: -1e9, y0: -1e9, x1: 1e9, y1: 1e9 };
    for (let e = el; e && e !== root; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === "none" || cs.visibility === "hidden") { hidden = true; break; }
      op *= parseFloat(cs.opacity);
      if (e !== el && /(hidden|clip)/.test(cs.overflow + cs.overflowX + cs.overflowY)) {
        const er = e.getBoundingClientRect();
        clip = { x0: Math.max(clip.x0, er.left), y0: Math.max(clip.y0, er.top), x1: Math.min(clip.x1, er.right), y1: Math.min(clip.y1, er.bottom) };
      }
    }
    return { op, hidden, clip };
  };
  for (const el of root.querySelectorAll("*")) {
    if (["VIDEO", "AUDIO", "CANVAS", "SCRIPT", "STYLE", "IMG", "svg"].includes(el.tagName) && !ownText(el)) continue;
    // data-layout-ignore counts only on the element itself: on a container it silenced the whole 3D world in post 5.
    if (el.closest("[data-safe-ignore]") || el.hasAttribute("data-layout-ignore")) continue;
    const { op, hidden, clip } = visChain(el);
    if (hidden || op < 0.08) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8) continue;
    const v = { x0: Math.max(r.left, clip.x0), y0: Math.max(r.top, clip.y0), x1: Math.min(r.right, clip.x1), y1: Math.min(r.bottom, clip.y1) };
    if (v.x1 - v.x0 < 4 || v.y1 - v.y0 < 4) continue;                       // clipped away by its own parent
    if (v.x1 <= 0 || v.x0 >= W || v.y1 <= 0 || v.y0 >= H) continue;          // fully off-canvas = not on screen
    const isText = ownText(el);
    const cs = getComputedStyle(el);
    const isCard = !isText && (cs.backgroundColor !== "rgba(0, 0, 0, 0)" || parseFloat(cs.borderTopWidth) > 0 || cs.backgroundImage !== "none");
    if (!isText && !isCard) continue;
    const area = (v.x1 - v.x0) * (v.y1 - v.y0);
    if (area > 0.6 * W * H) continue;                                         // full-bleed backgrounds
    const bleed = el.closest("[data-bleed]");
    const tag = isText ? "text" : "card";
    const label = pathOf(el), sample = isText ? el.textContent.trim().slice(0, 28) : "";
    if (!bleed) {
      // A clipping parent whose edge sits on the frame edge IS the frame: cut there counts as off-frame.
      const cut = {
        left: clip.x0 > 4 ? 0 : Math.round(-r.left),
        right: clip.x1 < W - 4 ? 0 : Math.round(r.right - W),
        top: clip.y0 > 4 ? 0 : Math.round(-r.top),
        bottom: clip.y1 < H - 4 ? 0 : Math.round(r.bottom - H),
      };
      const sides = Object.entries(cut).filter(([, px]) => px > 2).map(([s, px]) => `${s} ${px}px`);
      if (sides.length) out.push({ kind: "OFF-FRAME", tag, label, sample, detail: sides.join(", ") });
    }
    if (isText && op >= 0.3) {
      for (const [zn, z] of Object.entries(Z)) {
        const ix = Math.min(v.x1, z.x1) - Math.max(v.x0, z.x0), iy = Math.min(v.y1, z.y1) - Math.max(v.y0, z.y0);
        if (ix > 6 && iy > 6) out.push({ kind: "UI-ZONE", tag, label, sample, zone: zn, detail: `${zn} (${Math.round(ix)}x${Math.round(iy)}px)` });
      }
      if (!bleed && (v.x0 < M - 2 || v.x1 > W - M + 2) && v.x0 > -2 && v.x1 < W + 2)
        out.push({ kind: "MARGIN", tag, label, sample, detail: `x ${Math.round(v.x0)}-${Math.round(v.x1)}` });
    }
  }
  if (STYLE) {
    const mediaRects = [];
    for (const m of root.querySelectorAll("video, img, canvas")) {
      const vc = visChain(m);
      if (vc.hidden || vc.op < 0.5) continue;
      const mr = m.getBoundingClientRect();
      const mv = { x0: Math.max(mr.left, vc.clip.x0), y0: Math.max(mr.top, vc.clip.y0), x1: Math.min(mr.right, vc.clip.x1), y1: Math.min(mr.bottom, vc.clip.y1) };
      if (mv.x1 > 0 && mv.x0 < W && mv.y1 > 0 && mv.y0 < H && mv.x1 - mv.x0 >= 8 && mv.y1 - mv.y0 >= 8) mediaRects.push(mv);
    }
    const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "LINK", "META", "HEAD", "TITLE", "SOURCE", "TRACK", "BR"]);
    for (const el of root.querySelectorAll("*")) {
      if (SKIP_TAGS.has(el.tagName) || el.closest("[data-safe-ignore]")) continue;
      const tagLow = el.tagName.toLowerCase();
      if (tagLow === "feturbulence") {
        const target = el.closest("svg") || el;
        const vc = visChain(target);
        if (!vc.hidden && vc.op > 0) {
          out.push({ kind: "GRAIN", tag: "fx", label: pathOf(el), sample: "", detail: `feTurbulence (opacity ${+vc.op.toFixed(3)})` });
        }
        continue;
      }
      const cls = typeof el.className === "string" ? el.className : (el.className?.baseVal || "");
      const isGrainName = /grain|noise/i.test(el.id || "") || /grain|noise/i.test(cls);
      const cs = getComputedStyle(el);
      const hasBgTurb = /feturbulence/i.test(cs.backgroundImage || "");
      const { op, hidden, clip } = visChain(el);
      if (hidden) continue;
      const r = el.getBoundingClientRect();
      if (isGrainName || hasBgTurb) {
        if (op > 0 && r.width > 0 && r.height > 0 && r.right > 0 && r.left < W && r.bottom > 0 && r.top < H) {
          const what = hasBgTurb && !isGrainName ? "feTurbulence bg" : "grain/noise";
          out.push({ kind: "GRAIN", tag: "fx", label: pathOf(el), sample: "", detail: `${what} (opacity ${+op.toFixed(3)})` });
        }
      }
      if (op < 0.08) continue;
      const v = { x0: Math.max(r.left, clip.x0), y0: Math.max(r.top, clip.y0), x1: Math.min(r.right, clip.x1), y1: Math.min(r.bottom, clip.y1) };
      if (v.x1 <= 0 || v.x0 >= W || v.y1 <= 0 || v.y0 >= H || v.x1 - v.x0 < 1 || v.y1 - v.y0 < 1) continue;
      const isText = ownText(el);
      if (isText && v.x1 - v.x0 >= 4 && v.y1 - v.y0 >= 4) {
        const label = pathOf(el), sample = el.textContent.trim().slice(0, 28);
        const fs = parseFloat(cs.fontSize);
        const isMono = /\b(mono|monospace|consolas|courier|menlo|fira\s*code|jetbrains|source\s*code|sf\s*mono|ibm\s*plex\s*mono)\b/i.test(cs.fontFamily || "");
        const minPx = isMono ? 28 : 36;
        if (fs > 0 && fs < minPx - 0.05) {
          out.push({ kind: "TEXT-SIZE", tag: "text", label, sample, detail: `${Math.round(fs * 10) / 10}px < ${minPx}px${isMono ? " (mono)" : ""}` });
        }
        let bg = null, covered = false;
        for (let e = el; e && e !== root; e = e.parentElement) {
          const ecs = getComputedStyle(e);
          const c = parseColor(ecs.backgroundColor);
          if (c && c.a >= 0.5) { bg = c; break; }
          if (ecs.backgroundImage && ecs.backgroundImage !== "none" && !/feturbulence/i.test(ecs.backgroundImage)) { covered = true; break; }
        }
        if (!bg && !covered) {
          const cx = (v.x0 + v.x1) / 2, cy = (v.y0 + v.y1) / 2;
          if (mediaRects.some(mr => cx >= mr.x0 && cx <= mr.x1 && cy >= mr.y0 && cy <= mr.y1)) {
            covered = true;
          } else {
            for (const fb of [root, document.body, document.documentElement]) {
              if (!fb) continue;
              const c = parseColor(getComputedStyle(fb).backgroundColor);
              if (c && c.a >= 0.5) { bg = c; break; }
            }
          }
        }
        if (bg && luma(bg) < MIN_INK_LUMA - 0.05) {
          out.push({ kind: "INK", tag: "text", label, sample, detail: `${toHex(bg)} < #111316` });
        }
      }
      if (!(el instanceof SVGElement && tagLow !== "svg")) {
        let best = null;
        const pick = (px, desc) => { if (!best || px < best.px) best = { px, desc }; };
        if (r.width > 40 && r.height > 40) {
          for (const side of ["Top", "Right", "Bottom", "Left"]) {
            const st = cs[`border${side}Style`];
            if (st === "none" || st === "hidden") continue;
            const bc = parseColor(cs[`border${side}Color`]);
            const bw = parseFloat(cs[`border${side}Width`]);
            if (bc && bc.a > 0 && bw > 0 && bw < 2.95) pick(bw, `border ${Math.round(bw * 10) / 10}px`);
          }
          if (cs.outlineStyle !== "none" && cs.outlineStyle !== "hidden") {
            const oc = parseColor(cs.outlineColor);
            const ow = parseFloat(cs.outlineWidth);
            if (oc && oc.a > 0 && ow > 0 && ow < 2.95) pick(ow, `outline ${Math.round(ow * 10) / 10}px`);
          }
        }
        const longSide = Math.max(r.width, r.height), thinSide = Math.min(r.width, r.height);
        if (longSide > 40 && thinSide > 0 && thinSide < 2.95) {
          const isRule = el.tagName === "HR" || (!isText && el.children.length === 0 && ((parseColor(cs.backgroundColor)?.a || 0) > 0 || cs.backgroundImage !== "none"));
          if (isRule) pick(thinSide, `rule ${Math.round(thinSide * 10) / 10}x${Math.round(longSide)}px`);
        }
        if (best) out.push({ kind: "HAIRLINE", tag: "rule", label: pathOf(el), sample: "", detail: best.desc });
      }
    }
  }
  return out;
};

const hits = new Map();
for (let t = 0; t <= duration + 1e-6; t += STEP) {
  const ts = +t.toFixed(2);
  for (const i of await page.evaluate(scan, [ts, ZONES, MARGIN, STYLE])) {
    const key = `${i.kind}|${i.label}|${i.zone || ""}`;
    const h = hits.get(key) || { ...i, times: [], worst: i.detail };
    h.times.push(ts); hits.set(key, h);
  }
}
await browser.close(); server.close();

const ranges = ts => { const r = []; for (const t of ts) { const last = r[r.length - 1]; if (last && t - last[1] <= STEP + 1e-6) last[1] = t; else r.push([t, t]); } return r.map(([a, b]) => a === b ? `${a}s` : `${a}-${b}s`).join(", "); };
const longest = ts => { let best = 0, a = ts[0]; for (let i = 1; i <= ts.length; i++) { if (i === ts.length || ts[i] - ts[i - 1] > STEP + 1e-6) { best = Math.max(best, ts[i - 1] - a); a = ts[i]; } } return best; };
const ORDER = ["OFF-FRAME", "UI-ZONE", "TEXT-SIZE", "GRAIN", "INK", "MARGIN", "HAIRLINE"];
const WARNINGS = new Set(["MARGIN", "HAIRLINE"]);
const list = [...hits.values()].filter(h => longest(h.times) >= MIN_HOLD - 1e-6).sort((a, b) => ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind) || a.times[0] - b.times[0]);
for (const h of list) console.log(`${h.kind.padEnd(9)} ${h.tag}  ${ranges(h.times)}  ${h.label}${h.sample ? ` «${h.sample}»` : ""}  [${h.detail}]`);
const bad = list.filter(h => !WARNINGS.has(h.kind)).length;
console.log(`\n${list.length} issue groups (${bad} blocking) over ${Math.round(duration / STEP) + 1} samples, step ${STEP}s.`);
if (JSON_OUT) fs.writeFileSync(JSON_OUT, JSON.stringify(list, null, 2));
process.exit(bad ? 1 : 0);
