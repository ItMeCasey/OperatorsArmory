/**
 * 1600x900 rigid gear showcase card renderer matching gallery/weapons/*.png.
 * Usage: node scripts/gear_obj_pipeline/render_gear_card.mjs <viewer.obj> <stats.json> <out.png>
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
  console.error('Usage: node render_gear_card.mjs <viewer.obj> <stats.json> <out.png>');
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

function drawPanelFrame(x, y, w, h, title, sub = '') {
  g.fillStyle = 'rgba(18,20,18,0.92)';
  g.fillRect(x, y, w, h);
  g.strokeStyle = 'rgba(240,160,32,0.42)';
  g.lineWidth = 1.5;
  g.strokeRect(x + 0.75, y + 0.75, w - 1.5, h - 1.5);
  g.fillStyle = '#f0a020';
  g.fillRect(x, y, w, 3);
  g.font = '15px "Share Tech Mono", monospace';
  g.fillStyle = '#e8e4da';
  g.textAlign = 'left';
  g.textBaseline = 'top';
  g.fillText(title, x + 14, y + 12);
  if (sub) {
    g.textAlign = 'right';
    g.fillStyle = '#8b8a82';
    g.fillText(sub, x + w - 14, y + 12);
  }
}

function drawHeader() {
  const title = stats.brand.toUpperCase() + ' - ' + stats.name.toUpperCase();
  g.save();
  g.font = '46px "Share Tech Mono", monospace';
  g.textBaseline = 'middle';
  g.textAlign = 'left';
  const grad = g.createLinearGradient(0, 26, 0, 70);
  grad.addColorStop(0, '#ffd480');
  grad.addColorStop(0.5, '#f0a020');
  grad.addColorStop(1, '#b86e0c');
  g.fillStyle = 'rgba(0,0,0,.65)';
  g.fillText(title, 34, 52);
  g.fillStyle = grad;
  g.fillText(title, 32, 49);

  g.textAlign = 'right';
  g.font = '18px "Share Tech Mono", monospace';
  g.fillStyle = '#c8c4ba';
  g.fillText('SLOT: ' + stats.slot.toUpperCase() + (stats.guard ? '  ·  LVL ' + stats.guard : ''), 1568, 36);
  g.font = '16px "Share Tech Mono", monospace';
  g.fillStyle = '#f0a020';
  const pctText = stats.reduction_pct >= 0 ? '-' + stats.reduction_pct + '%' : '+' + Math.abs(stats.reduction_pct) + '%';
  g.fillText(stats.obj_tris.toLocaleString() + ' TRIS  (' + pctText + ' VS ' + stats.blocky_tris.toLocaleString() + ' BLOCKY JSON)', 1568, 62);
  g.restore();
}

const texNames = [
  'cordura_coyote','cordura_coyote_dark','cordura_khaki','cordura_olive','cordura_olive_dark','cordura_olive_molle',
  'cordura_ranger','cordura_ranger_dark','cordura_navy','cordura_charcoal','cordura_slate','admin_pocket_coyote',
  'webbing_coyote','webbing_olive','webbing_ranger','webbing_navy','velcro_coyote','velcro_olive',
  'anodized_dark','anodized_gunmetal','rubber_matte','steel_plate','ceramic_plate','poly_plate',
  'helmet_steel','nvg_lens_cyan','nvg_lens_green','thermal_lens','visor_glass','zip_metal',
  'brass_shell','shell_red','shell_blue','amber_tag',
  'blade_steel','blade_dark','wood_walnut','handle_red','olive_drab','olive_drab_dark','spoon_steel',
  'mark_yellow','mark_red','flare_white',
  'smoke_blue','smoke_green','smoke_orange','smoke_purple','smoke_red','smoke_white','smoke_yellow',
];
const tl = new THREE.TextureLoader();
const TEX = {};
await Promise.all(texNames.map(async (k) => {
  const t = await tl.loadAsync('/textures/tex_' + k + '.png');
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping;
  TEX[k] = t;
}));

const obj = await new Promise((resolve, reject) => {
  const ml = new MTLLoader();
  ml.setPath('/');
  ml.load('viewer.mtl', (mats) => {
    mats.preload();
    const ol = new OBJLoader();
    ol.setMaterials(mats);
    ol.load('/${OBJ_NAME}', resolve, undefined, reject);
  }, undefined, reject);
});

obj.traverse((child) => {
  if (!child.isMesh) return;
  const mats = Array.isArray(child.material) ? child.material : [child.material];
  const conv = mats.map((m) => {
    const n = m.name || '';
    const map = TEX[n] || null;
    const isMetal = n.includes('anodized') || n.includes('steel') || n.includes('zip') || n.includes('brass') || n.includes('blade') || n.includes('spoon');
    const isLens = n.includes('lens') || n.includes('visor');
    return new THREE.MeshStandardMaterial({
      name: n, map,
      color: map ? 0xffffff : 0x777777,
      metalness: isLens ? 0.55 : isMetal ? 0.65 : 0.08,
      roughness: isLens ? 0.16 : isMetal ? 0.36 : 0.88,
      flatShading: true,
    });
  });
  child.material = Array.isArray(child.material) ? conv : conv[0];
});

const box = new THREE.Box3().setFromObject(obj);
const center = box.getCenter(new THREE.Vector3());
const size = box.getSize(new THREE.Vector3());
const maxDim = Math.max(size.x, size.y, size.z, 0.01);
obj.position.sub(center);

function renderView(w, h, yawDeg, pitchDeg, distMul = 1.65) {
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  r.setSize(w, h, false);
  r.setClearColor(0x000000, 0);
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.toneMappingExposure = 1.24;
  r.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const grid = new THREE.GridHelper(maxDim * 2.8, 12, 0x3b3d38, 0x20221e);
  grid.position.y = -size.y * 0.5 - maxDim * 0.08;
  scene.add(grid);

  scene.add(obj.clone());

  const key = new THREE.DirectionalLight(0xfff1dc, 2.5);
  key.position.set(-10, 14, -12);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x9fb8d4, 1.0);
  rim.position.set(12, 6, 10);
  scene.add(rim);
  const fill = new THREE.HemisphereLight(0xd8dcd2, 0x1b1c18, 0.95);
  scene.add(fill);

  const cam = new THREE.PerspectiveCamera(34, w / h, 0.05, 500);
  const yaw = yawDeg * Math.PI / 180;
  const pitch = pitchDeg * Math.PI / 180;
  const d = maxDim * distMul;
  cam.position.set(Math.sin(yaw) * Math.cos(pitch) * d, Math.sin(pitch) * d, -Math.cos(yaw) * Math.cos(pitch) * d);
  cam.lookAt(0, 0, 0);
  r.render(scene, cam);
  const snap = document.createElement('canvas');
  snap.width = w; snap.height = h;
  snap.getContext('2d').drawImage(r.domElement, 0, 0);
  r.dispose();
  return snap;
}

drawBackdrop();
drawHeader();

// Panel 1: Hero 3/4 front
drawPanelFrame(32, 92, 980, 620, '01 / 3/4 FRONT HERO', 'NATIVE NEOFORGE:OBJ');
g.drawImage(renderView(980, 580, -34, 24, 1.98), 32, 128);

// Panel 2: Rear 3/4
drawPanelFrame(1028, 92, 540, 302, '02 / REAR 3/4', 'BACK / STRAPS');
g.drawImage(renderView(540, 268, 146, 22, 2.08), 1028, 126);

// Panel 3: Side profile
drawPanelFrame(1028, 410, 540, 302, '03 / SIDE PROFILE', 'ORTHO CHECK');
g.drawImage(renderView(540, 268, -90, 10, 2.15), 1028, 444);

// Bottom telemetry strip
drawPanelFrame(32, 728, 1536, 140, '04 / SPECIFICATION & TRIANGLE BUDGET', stats.id.toUpperCase());
const cols = [
  ['BRAND', stats.brand.toUpperCase(), 64],
  ['SLOT / ROLE', stats.slot.toUpperCase(), 370],
  ['WEIGHT', stats.weight != null ? stats.weight + ' KG' : '—', 640],
  ['OBJ TRIS', stats.obj_tris.toLocaleString(), 860],
  ['BLOCKY JSON', stats.blocky_tris.toLocaleString(), 1090],
  ['DELTA', (stats.reduction_pct >= 0 ? '-' : '+') + Math.abs(stats.reduction_pct) + '%', 1320],
];
cols.forEach(([k, v, cx], i) => {
  g.font = '14px "Share Tech Mono", monospace';
  g.fillStyle = '#8b8a82';
  g.textAlign = 'left';
  g.fillText(k, cx, 774);
  g.font = '22px "Share Tech Mono", monospace';
  g.fillStyle = i >= 3 ? '#f0a020' : '#ece8de';
  g.fillText(v, cx, 800);
});
// Progress bar
const barX = 64, barY = 842, barW = 1472, barH = 10;
g.fillStyle = '#252724';
g.fillRect(barX, barY, barW, barH);
const ratio = stats.blocky_tris > 0 ? Math.min(1, stats.obj_tris / stats.blocky_tris) : 0.5;
g.fillStyle = '#f0a020';
g.fillRect(barX, barY, Math.round(barW * ratio), barH);
window.__READY = true;
</script>
</body>
</html>`;

const server = http.createServer((req, res) => {
  const urlPath = (req.url || '/').split('?')[0];
  let filePath = null;
  if (urlPath === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(HTML);
    return;
  } else if (urlPath === '/stats.json') filePath = STATS_FILE;
  else if (urlPath === '/font.ttf') filePath = FONT_PATH;
  else if (urlPath.startsWith('/three/')) filePath = path.join(THREE_ROOT, urlPath.slice(7));
  else filePath = path.join(BUILD_DIR, urlPath.slice(1));

  if (filePath && fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
    fs.createReadStream(filePath).pipe(res);
  } else {
    res.writeHead(404);
    res.end('Not found');
  }
});

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const browser = await chromium.launch({ executablePath: CHROME_EXE, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__READY === true, { timeout: 30000 });
  await page.screenshot({ path: OUT_PNG });
} finally {
  await browser.close();
  server.close();
}
console.log('Rendered gear card ->', OUT_PNG);
