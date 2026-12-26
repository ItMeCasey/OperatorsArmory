/**
 * Reusable 1600x900 weapon showcase card renderer for OperatorsArmory.
 * Usage: node scripts/obj_pipeline/render_cards.mjs <assembled.obj> <stats.json> <out.png>
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('H:/Minecraft Projects/Diorama/node_modules/playwright-core');

const THREE_ROOT = 'H:/Minecraft Projects/Diorama/node_modules/three';
const FONT_PATH = 'H:/Minecraft Projects/Diorama/src/ShareTechMono-Regular.ttf';
const CHROME_EXE = 'C:/Users/casey/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe';

const [, , objArg, statsArg, outArg] = process.argv;
if (!objArg || !statsArg || !outArg) {
  console.error('Usage: node render_cards.mjs <assembled.obj> <stats.json> <out.png>');
  process.exit(1);
}

const OBJ_FILE = path.resolve(objArg);
const BUILD_DIR = path.dirname(OBJ_FILE);
const OBJ_NAME = path.basename(OBJ_FILE);
const STATS_FILE = path.resolve(statsArg);
const OUT_PNG = path.resolve(outArg);
fs.mkdirSync(path.dirname(OUT_PNG), { recursive: true });

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.obj': 'text/plain; charset=utf-8',
  '.mtl': 'text/plain; charset=utf-8',
  '.png': 'image/png',
  '.ttf': 'font/ttf',
};

const HTML = `<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @font-face { font-family: 'Share Tech Mono'; src: url('/font.ttf') format('truetype'); }
  html, body { margin: 0; padding: 0; width: 1600px; height: 900px; overflow: hidden; background: #0e100e; }
  canvas { display: block; width: 1600px; height: 900px; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "/three/build/three.module.js",
    "three/addons/": "/three/examples/jsm/"
  }
}
</script>
</head>
<body>
<canvas id="out" width="1600" height="900"></canvas>
<script type="module">
import * as THREE from 'three';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';

await document.fonts.ready;
const stats = await (await fetch('/stats.json')).json();

const out = document.getElementById('out');
const g = out.getContext('2d');

function drawBackdrop() {
  const base = g.createLinearGradient(0, 0, 330, 900);
  base.addColorStop(0, '#181a18');
  base.addColorStop(1, '#0e100e');
  g.fillStyle = base;
  g.fillRect(0, 0, 1600, 900);
  const glows = [
    [320, 340, 740, 'rgba(240,160,32,.11)'],
    [1340, 650, 700, 'rgba(92,102,88,.12)'],
  ];
  for (const [x, y, r, color] of glows) {
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, color);
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, 1600, 900);
  }
  g.fillStyle = 'rgba(255,255,255,.026)';
  for (let x = 0; x < 1600; x += 32) g.fillRect(x, 0, 1, 900);
  for (let y = 0; y < 900; y += 32) g.fillRect(0, y, 1600, 1);
}

function drawHeader() {
  g.save();
  const label = stats.brand + ' - ' + stats.name + '  \u00B7  ' + stats.caliber;
  g.font = '46px "Share Tech Mono", monospace';
  g.textBaseline = 'middle';
  g.textAlign = 'left';
  const grad = g.createLinearGradient(0, 26, 0, 70);
  grad.addColorStop(0, '#ffd480');
  grad.addColorStop(0.5, '#f0a020');
  grad.addColorStop(1, '#b86e0c');
  g.fillStyle = 'rgba(0,0,0,.65)';
  g.fillText(label, 34, 52);
  g.fillStyle = grad;
  g.fillText(label, 32, 49);

  g.textAlign = 'right';
  g.font = '18px "Share Tech Mono", monospace';
  g.fillStyle = '#c8c4ba';
  g.fillText('BUILD: ' + stats.build, 1568, 36);
  g.font = '16px "Share Tech Mono", monospace';
  g.fillStyle = '#f0a020';
  const deltaStr = stats.reduction_pct >= 0 ? ('-' + stats.reduction_pct + '%') : ('+' + Math.abs(stats.reduction_pct).toFixed(1) + '%');
  g.fillText(stats.total_obj_tris.toLocaleString() + ' TRIS  (' + deltaStr + ' VS ' + stats.total_blocky_tris.toLocaleString() + ' BLOCKY JSON)', 1568, 62);
  g.restore();
}

function drawPanelFrame(x, y, w, h, accent = true) {
  g.fillStyle = 'rgba(18,20,18,0.92)';
  g.fillRect(x, y, w, h);
  g.strokeStyle = '#3a3d38';
  g.lineWidth = 1.5;
  g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
  if (accent) {
    g.fillStyle = '#f0a020';
    g.fillRect(x, y, w, 3);
  }
}

function drawBadge(x, y, text) {
  g.save();
  g.font = '14px "Share Tech Mono", monospace';
  const tw = g.measureText(text).width;
  g.fillStyle = 'rgba(14,16,14,0.88)';
  g.fillRect(x, y, tw + 20, 26);
  g.fillStyle = '#f0a020';
  g.fillRect(x, y, 3, 26);
  g.textBaseline = 'middle';
  g.textAlign = 'left';
  g.fillStyle = '#f0ece4';
  g.fillText(text, x + 11, y + 13.5);
  g.restore();
}

async function preloadTextures() {
  const fileMap = {
    gunmetal: 'tex_gunmetal.png',
    phosphate: 'tex_phosphate.png',
    cavity: 'tex_cavity.png',
    steel: 'tex_steel_accent.png',
    polymer_fde: 'tex_polymer_fde.png',
    polymer_tan: 'tex_polymer_tan.png',
    rubber: 'tex_rubber.png',
    brass: 'tex_brass.png',
    optic_front: 'tex_optic_front.png',
    optic_rear: 'tex_optic_rear.png',
    light_lens: 'tex_light_lens.png',
    laser_lens: 'tex_laser_lens.png',
    amber: 'tex_amber_accent.png',
    wood: 'tex_wood.png',
    bakelite: 'tex_bakelite.png',
    od_green: 'tex_od_green.png',
    blued_steel: 'tex_blued_steel.png',
  };
  const loader = new THREE.TextureLoader();
  const out = {};
  await Promise.all(Object.entries(fileMap).map(async ([k, fname]) => {
    const tex = await loader.loadAsync('/textures/' + fname);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    out[k] = tex;
  }));
  return out;
}

const PRELOADED_TEXTURES = await preloadTextures();

function loadGun() {
  return new Promise((resolve, reject) => {
    const mtlLoader = new MTLLoader();
    mtlLoader.setPath('/');
    mtlLoader.load('viewer.mtl', (materials) => {
      materials.preload();
      const objLoader = new OBJLoader();
      objLoader.setMaterials(materials);
      objLoader.setPath('/');
      objLoader.load('${OBJ_NAME}', (obj) => {
        obj.traverse((child) => {
          if (!child.isMesh) return;
          const mats = Array.isArray(child.material) ? child.material : [child.material];
          const converted = mats.map((m) => {
            const name = m.name || '';
            const tex = PRELOADED_TEXTURES[name] || null;
            let metalness = 0.25, roughness = 0.65;
            let emissive = new THREE.Color(0x000000), emissiveMap = null, emissiveIntensity = 0;
            if (name === 'gunmetal') { metalness = 0.56; roughness = 0.34; }
            else if (name === 'phosphate') { metalness = 0.28; roughness = 0.64; }
            else if (name === 'cavity') { metalness = 0.04; roughness = 0.96; }
            else if (name === 'steel') { metalness = 0.84; roughness = 0.24; }
            else if (name === 'brass') { metalness = 0.86; roughness = 0.26; }
            else if (name === 'polymer_fde' || name === 'polymer_tan') { metalness = 0.04; roughness = 0.82; }
            else if (name === 'rubber') { metalness = 0.02; roughness = 0.92; }
            else if (name === 'optic_front') {
              metalness = 0.35; roughness = 0.08;
              emissive = new THREE.Color(0x0c2432); emissiveIntensity = 0.45;
            } else if (name === 'optic_rear') {
              metalness = 0.15; roughness = 0.10;
              emissive = new THREE.Color(0xffffff); emissiveMap = tex; emissiveIntensity = 1.10;
            } else if (name === 'light_lens') {
              metalness = 0.42; roughness = 0.14;
              emissive = new THREE.Color(0xfff4dc); emissiveMap = tex; emissiveIntensity = 0.35;
            } else if (name === 'laser_lens') {
              metalness = 0.22; roughness = 0.12;
              emissive = new THREE.Color(0xff2818); emissiveIntensity = 0.95;
            } else if (name === 'amber') {
              metalness = 0.30; roughness = 0.32;
              emissive = new THREE.Color(0xf0a020); emissiveIntensity = 0.48;
            } else if (name === 'wood') { metalness = 0.04; roughness = 0.72; }
            else if (name === 'bakelite') { metalness = 0.08; roughness = 0.42; }
            else if (name === 'od_green') { metalness = 0.04; roughness = 0.80; }
            else if (name === 'blued_steel') { metalness = 0.78; roughness = 0.28; }
            return new THREE.MeshStandardMaterial({
              name, color: 0xffffff, map: tex, metalness, roughness,
              flatShading: true, emissive, emissiveMap, emissiveIntensity,
            });
          });
          child.material = Array.isArray(child.material) ? converted : converted[0];
        });
        resolve(obj);
      }, undefined, reject);
    }, undefined, reject);
  });
}

function makeStudioScene(gun, mode) {
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xebf2fa, 0x45423c, 2.15));
  const key = new THREE.DirectionalLight(0xfff6e6, 3.25); key.position.set(38, 44, 24); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9bc8ff, 2.75); rim.position.set(-34, 26, -38); scene.add(rim);
  const amberRim = new THREE.DirectionalLight(0xf0a020, 1.55); amberRim.position.set(24, -14, -30); scene.add(amberRim);
  const fill = new THREE.DirectionalLight(0xdce4ee, 1.65); fill.position.set(34, 8, 28); scene.add(fill);
  scene.add(gun);
  if (mode === 'hero') {
    const grid = new THREE.GridHelper(110, 22, 0x3a3d38, 0x222521);
    grid.position.set(0, -14.5, -2);
    scene.add(grid);
  } else if (mode === 'side') {
    const grid = new THREE.GridHelper(90, 18, 0x30332e, 0x1e201d);
    grid.rotation.z = Math.PI / 2;
    grid.position.set(-10, -2, -2);
    scene.add(grid);
  }
  return scene;
}

function renderViewport(renderer, scene, camera, w, h, bgTop, bgBot) {
  renderer.setSize(w, h, false);
  renderer.setClearColor(0x000000, 0);
  renderer.render(scene, camera);
  const tmp = document.createElement('canvas');
  tmp.width = w; tmp.height = h;
  const tg = tmp.getContext('2d');
  const bg = tg.createLinearGradient(0, 0, 0, h);
  bg.addColorStop(0, bgTop); bg.addColorStop(1, bgBot);
  tg.fillStyle = bg; tg.fillRect(0, 0, w, h);
  const rg = tg.createRadialGradient(w * 0.5, h * 0.48, 20, w * 0.5, h * 0.48, Math.max(w, h) * 0.65);
  rg.addColorStop(0, 'rgba(62,68,64,0.34)'); rg.addColorStop(0.65, 'rgba(22,25,23,0.10)'); rg.addColorStop(1, 'rgba(8,10,9,0.52)');
  tg.fillStyle = rg; tg.fillRect(0, 0, w, h);
  tg.drawImage(renderer.domElement, 0, 0);
  return tmp;
}

function addSubtleWireOverlay(root, opacity = 0.06) {
  root.traverse((c) => {
    if (!c.isMesh) return;
    const edges = new THREE.EdgesGeometry(c.geometry, 26);
    c.add(new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0xf0a020, transparent: true, opacity })));
  });
}

function projectPoint(vec, camera, w, h) {
  const v = vec.clone().project(camera);
  return { x: (v.x * 0.5 + 0.5) * w, y: (-v.y * 0.5 + 0.5) * h };
}

function drawRightPanel() {
  const px = 1124, py = 96, pw = 444, ph = 776;
  drawPanelFrame(px, py, pw, ph, true);
  let y = py + 24;
  g.textBaseline = 'top'; g.textAlign = 'left';
  g.font = '14px "Share Tech Mono", monospace'; g.fillStyle = '#8c928c';
  g.fillText('05 / FPS TRIANGLE BUDGET & COMPARISON', px + 20, y); y += 28;

  const boxW = (pw - 52) / 2;
  g.fillStyle = 'rgba(240,160,32,0.10)'; g.fillRect(px + 20, y, boxW, 68);
  g.strokeStyle = '#f0a020'; g.lineWidth = 1; g.strokeRect(px + 20.5, y + 0.5, boxW - 1, 67);
  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#ffd480';
  g.fillText('BEVELED .OBJ LIVE', px + 32, y + 12);
  g.font = '32px "Share Tech Mono", monospace'; g.fillStyle = '#f0ece4';
  g.fillText(stats.total_obj_tris.toLocaleString(), px + 32, y + 30);
  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#f0a020';
  g.fillText('TRIS', px + 130, y + 46);

  const rx = px + 32 + boxW;
  g.fillStyle = 'rgba(255,255,255,0.03)'; g.fillRect(rx, y, boxW, 68);
  g.strokeStyle = '#3a3d38'; g.strokeRect(rx + 0.5, y + 0.5, boxW - 1, 67);
  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#8c928c';
  g.fillText('PREVIOUS BLOCKY JSON', rx + 12, y + 12);
  g.font = '32px "Share Tech Mono", monospace'; g.fillStyle = '#9aa09a';
  g.fillText(stats.total_blocky_tris.toLocaleString(), rx + 12, y + 30);
  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#8c928c';
  g.fillText('TRIS', rx + 110, y + 46);
  y += 84;

  const cap = stats.budget_tris || 1750;
  const headroom = cap - stats.total_obj_tris;
  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#c8c4ba';
  g.fillText('BUDGET CAP: ' + cap.toLocaleString() + ' TRIS', px + 20, y);
  g.textAlign = 'right'; g.fillStyle = headroom >= 0 ? '#8bd46a' : '#f07050';
  const deltaStr2 = stats.reduction_pct >= 0 ? ('-' + stats.reduction_pct + '%') : ('+' + Math.abs(stats.reduction_pct).toFixed(1) + '%');
  g.fillText(headroom + ' TRIS HEADROOM  (' + deltaStr2 + ' VS JSON)', px + pw - 20, y);
  g.textAlign = 'left'; y += 18;
  const barW = pw - 40;
  g.fillStyle = '#262925'; g.fillRect(px + 20, y, barW, 12);
  const fillFrac = Math.min(1, stats.total_obj_tris / cap);
  g.fillStyle = '#f0a020'; g.fillRect(px + 20, y, barW * fillFrac, 12);
  g.fillStyle = '#ffd480'; g.fillRect(px + 20 + barW * fillFrac - 2, y - 2, 2, 16);
  y += 28;

  g.font = '12px "Share Tech Mono", monospace'; g.fillStyle = '#8c928c';
  g.fillText('PART', px + 20, y);
  g.textAlign = 'right';
  g.fillText('OBJ', px + 286, y); g.fillText('JSON', px + 344, y); g.fillText('SAVED', px + pw - 20, y);
  g.textAlign = 'left'; y += 18;
  g.fillStyle = '#3a3d38'; g.fillRect(px + 20, y, barW, 1); y += 9;

  const rows = [];
  let railObj = 0, railJson = 0, railCnt = 0;
  for (const s of stats.parts) {
    if (s.name.startsWith('rail_section_')) { railObj += s.obj_tris; railJson += s.blocky_tris; railCnt++; }
    else rows.push({ name: s.name, obj: s.obj_tris, json: s.blocky_tris });
  }
  if (railCnt > 0) rows.push({ name: 'rail_section_short (x' + railCnt + ')', obj: railObj, json: railJson });
  rows.sort((a, b) => b.obj - a.obj);

  const maxJson = Math.max(1, ...rows.map(r => Math.max(r.json, r.obj)));
  for (let i = 0; i < Math.min(rows.length, 16); i++) {
    const r = rows[i];
    const pct = r.json ? Math.round((1 - r.obj / r.json) * 100) : 0;
    if (i % 2 === 0) { g.fillStyle = 'rgba(255,255,255,0.018)'; g.fillRect(px + 18, y - 3, pw - 36, 25); }
    g.font = '12.5px "Share Tech Mono", monospace'; g.fillStyle = '#f0ece4'; g.fillText(r.name, px + 22, y);
    g.textAlign = 'right';
    g.fillStyle = '#ffd480'; g.fillText(String(r.obj), px + 286, y);
    g.fillStyle = '#8c928c'; g.fillText(String(r.json), px + 344, y);
    g.fillStyle = pct >= 0 ? '#8bd46a' : '#f0a020';
    g.fillText((pct >= 0 ? '-' : '+') + Math.abs(pct) + '%', px + pw - 22, y);
    g.textAlign = 'left';
    const bx = px + 22, by = y + 15, bw = pw - 44;
    g.fillStyle = '#2d302c'; g.fillRect(bx, by, bw * (r.json / maxJson), 3.5);
    g.fillStyle = '#f0a020'; g.fillRect(bx, by, bw * (r.obj / maxJson), 3.5);
    y += 26;
  }

  y += 10;
  g.fillStyle = '#3a3d38'; g.fillRect(px + 20, y, barW, 1); y += 12;
  g.font = '12.5px "Share Tech Mono", monospace'; g.fillStyle = '#f0a020';
  g.fillText('NEOFORGE 26.3 NOTES', px + 20, y); y += 20;
  g.font = '12.5px Bahnschrift, "Segoe UI", sans-serif'; g.fillStyle = '#c8c4ba';
  for (const n of (stats.notes || [])) { g.fillText(n, px + 20, y); y += 18; }
}

async function run() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.24;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  drawBackdrop();
  drawHeader();

  // 01 / HERO 3/4 VIEW (auto-framed to weapon bounding box)
  const heroGun = await loadGun();
  const bbox = new THREE.Box3().setFromObject(heroGun);
  const bCenter = bbox.getCenter(new THREE.Vector3());
  const bSize = bbox.getSize(new THREE.Vector3());
  const maxSpan = Math.max(bSize.x, bSize.y, bSize.z, 8.0);
  const heroDist = Math.max(24.0, maxSpan * 1.42);

  const heroScene = makeStudioScene(heroGun, 'hero');
  const hw = 1076, hh = 492;
  const heroCam = new THREE.PerspectiveCamera(28, hw / hh, 0.5, Math.max(220, heroDist * 5));
  heroCam.position.set(bCenter.x + heroDist * 0.72, bCenter.y + heroDist * 0.34, bCenter.z - heroDist * 0.72);
  heroCam.lookAt(bCenter.x, bCenter.y - maxSpan * 0.02, bCenter.z);
  const heroImg = renderViewport(renderer, heroScene, heroCam, hw, hh, '#1c1f1c', '#101210');
  drawPanelFrame(32, 96, hw, hh, true);
  g.drawImage(heroImg, 32, 96);
  drawBadge(48, 112, '01 / HERO 3/4 VIEW — ASSEMBLED (RIGHT / EJECTION PORT SIDE)');
  g.save();
  g.font = '13px "Share Tech Mono", monospace';
  g.fillStyle = 'rgba(14,16,14,0.82)'; g.fillRect(48, 548, 690, 26);
  g.fillStyle = '#c8c4ba'; g.textBaseline = 'middle';
  g.fillText('LOW-POLY BEVELED .OBJ  \u2022  NEOFORGE 26.3 NATIVE  \u2022  256x256 DIFFUSE MAPS', 60, 561);
  g.restore();

  // 02 / SIDE PROFILE (auto-framed orthographic)
  const sideGun = await loadGun();
  const sideScene = makeStudioScene(sideGun, 'side');
  const sw = 382, sh = 276;
  const sideSpan = Math.max(bSize.z * 0.72, bSize.y * 0.88 * (sw / sh), 6.5);
  const sideCam = new THREE.OrthographicCamera(-sideSpan, sideSpan, sideSpan * (sh / sw), -sideSpan * (sh / sw), 0.5, 220);
  sideCam.position.set(bCenter.x + maxSpan * 1.4 + 20, bCenter.y, bCenter.z);
  sideCam.lookAt(bCenter.x, bCenter.y, bCenter.z);
  const sideImg = renderViewport(renderer, sideScene, sideCam, sw, sh, '#181a18', '#111311');
  drawPanelFrame(32, 596, sw, sh, true);
  g.drawImage(sideImg, 32, 596);
  drawBadge(46, 610, '02 / SIDE PROFILE (RIGHT)');
  g.save(); g.font = '11px "Share Tech Mono", monospace'; g.fillStyle = '#8c928c';
  g.fillText('REAR (+Z)', 46, 856);
  g.textAlign = 'right'; g.fillText('MUZZLE (-Z)', 32 + sw - 14, 856);
  g.restore();

  // 03 / EXPLODED ATTACHMENTS (auto-computed radial offsets relative to center)
  const expGun = await loadGun();
  const partCenters = {};
  expGun.traverse((c) => {
    if (!c.isMesh) return;
    const cb = new THREE.Box3().setFromObject(c);
    const cc = cb.getCenter(new THREE.Vector3());
    const dx = cc.x - bCenter.x;
    const dy = cc.y - bCenter.y;
    const dz = cc.z - bCenter.z;
    const isCore = c.name.includes('receiver') || c.name.includes('lower') || c.name.includes('action') || c.name.includes('frame') || c.name.includes('chassis');
    if (!isCore) {
      const push = 0.28;
      c.position.set(dx * push * 1.6, dy * push * 2.2, dz * push * 1.3);
      c.updateMatrixWorld(true);
    }
    partCenters[c.name] = new THREE.Box3().setFromObject(c).getCenter(new THREE.Vector3());
  });
  addSubtleWireOverlay(expGun, 0.06);
  const expScene = makeStudioScene(expGun, 'exploded');
  const ew = 410, eh = 276;
  const expDist = Math.max(18.0, maxSpan * 1.55);
  const expCam = new THREE.PerspectiveCamera(34, ew / eh, 0.5, Math.max(220, expDist * 5));
  expCam.position.set(bCenter.x + expDist * 0.68, bCenter.y + expDist * 0.30, bCenter.z - expDist * 0.72);
  expCam.lookAt(bCenter.x, bCenter.y, bCenter.z);
  const expImg = renderViewport(renderer, expScene, expCam, ew, eh, '#181a18', '#111311');
  const ex = 422, ey = 596;
  drawPanelFrame(ex, ey, ew, eh, true);
  g.drawImage(expImg, ex, ey);
  drawBadge(ex + 14, ey + 14, '03 / EXPLODED PARTS (' + stats.parts.length + ')');

  // 04 / 1ST-PERSON REAR POV (centered sight-line framing with per-weapon overrides)
  const adsGun = await loadGun();
  const adsScene = makeStudioScene(adsGun, 'ads');
  const aw = 268, ah = 276;
  const adsCam = new THREE.PerspectiveCamera(36, aw / ah, 0.2, 160);
  const wid = stats.id || '';
  if (wid === 'lm95') {
    // Look cleanly across the top of the QBZ-95 carry handle onto the hooded front sight post
    adsCam.position.set(bCenter.x, bbox.max.y + 0.55, bbox.max.z + 5.8);
    adsCam.lookAt(bCenter.x, bbox.max.y - 0.52, bbox.min.z + bSize.z * 0.16);
  } else if (wid === 'dh2') {
    // Centered cleanly down the rear peep aperture onto the front sight hood
    adsCam.position.set(bCenter.x, bbox.max.y - 0.22, bbox.max.z + 2.6);
    adsCam.lookAt(bCenter.x, bbox.max.y - 0.48, bbox.min.z + bSize.z * 0.20);
  } else if (wid === 'sg8') {
    // Slightly elevated & back so the stock doesn't dominate the lower frame
    adsCam.position.set(bCenter.x, bbox.max.y + 1.15, bbox.max.z + Math.max(7.2, bSize.z * 0.20));
    adsCam.lookAt(bCenter.x, bbox.max.y - 0.35, bbox.min.z + bSize.z * 0.22);
  } else if (wid === 'lm92' || wid === 'm9c' || wid === 'm45' || wid === 'r6' || wid === 'k9' || wid === 'k46') {
    // Crisp dead-center iron sight picture
    adsCam.position.set(bCenter.x, bbox.max.y + 0.16, bbox.max.z + Math.max(3.6, bSize.z * 0.22));
    adsCam.lookAt(bCenter.x, bbox.max.y - 0.24, bbox.min.z + bSize.z * 0.12);
  } else {
    adsCam.position.set(bCenter.x + 1.05, bbox.max.y + 0.50, bbox.max.z + Math.max(3.8, bSize.z * 0.14));
    adsCam.lookAt(bCenter.x, bbox.max.y - bSize.y * 0.12, bbox.min.z + bSize.z * 0.25);
  }
  const adsImg = renderViewport(renderer, adsScene, adsCam, aw, ah, '#1a1d1a', '#101210');
  const ax = 840, ay = 596;
  drawPanelFrame(ax, ay, aw, ah, true);
  g.drawImage(adsImg, ax, ay);
  drawBadge(ax + 12, ay + 14, '04 / 1ST-PERSON REAR POV');
  g.save(); g.font = '10px "Share Tech Mono", monospace'; g.fillStyle = '#c8c4ba';
  g.fillText('REAR SIGHT LINE', ax + 14, ay + ah - 18); g.restore();

  drawRightPanel();
  window.__READY__ = true;
}

run().catch((err) => { console.error(err); window.__ERROR__ = String(err); });
</script>
</body>
</html>`;

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0];
      if (urlPath === '/' || urlPath === '/index.html') {
        res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
        res.end(HTML);
        return;
      }
      if (urlPath === '/font.ttf') {
        res.writeHead(200, { 'Content-Type': 'font/ttf' });
        fs.createReadStream(FONT_PATH).pipe(res);
        return;
      }
      if (urlPath === '/stats.json') {
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        fs.createReadStream(STATS_FILE).pipe(res);
        return;
      }
      const filePath = urlPath.startsWith('/three/')
        ? path.join(THREE_ROOT, urlPath.slice('/three/'.length))
        : path.join(BUILD_DIR, urlPath.slice(1));
      if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end('Not found: ' + urlPath);
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve(server));
  });
}

async function main() {
  const server = await startServer();
  const port = server.address().port;
  let browser;
  try {
    browser = await chromium.launch({
      headless: true,
      executablePath: CHROME_EXE,
      args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
    });
    const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
    page.on('pageerror', (err) => console.error('[pageerror]', err));
    await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle' });
    await page.waitForFunction(() => window.__READY__ === true || window.__ERROR__, { timeout: 30000 });
    const err = await page.evaluate(() => window.__ERROR__ || null);
    if (err) throw new Error('Card render failed: ' + err);
    await page.screenshot({ path: OUT_PNG, fullPage: false });
    console.log('Saved showcase card:', OUT_PNG);
  } finally {
    if (browser) await browser.close();
    server.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
