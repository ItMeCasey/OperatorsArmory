/**
 * Renders 1600x900 4-angle showcase cards for OperatorsArmory attachments into gallery/attachments/<id>.png.
 * Usage: node scripts/obj_pipeline/render_attachment_cards.mjs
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

const ROOT = path.resolve('H:/Minecraft Projects/OperatorsArmory');
const WORK_DIR = path.join(ROOT, 'art/obj_work/attachments_expansion');
const PARTS_DIR = path.join(WORK_DIR, 'parts');
const TEX_DIR = path.join(ROOT, 'version-26.3/src/main/resources/assets/oa/textures/item/gun_obj');
const OUT_DIR = path.join(ROOT, 'gallery/attachments');
const ICON_OUT_DIR = path.join(ROOT, 'version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon');
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(ICON_OUT_DIR, { recursive: true });

const manifest = JSON.parse(fs.readFileSync(path.join(WORK_DIR, 'manifest.json'), 'utf8'));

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

const fileMap = {
  gunmetal: 'tex_gunmetal.png', phosphate: 'tex_phosphate.png', cavity: 'tex_cavity.png',
  steel: 'tex_steel_accent.png', polymer_fde: 'tex_polymer_fde.png', polymer_tan: 'tex_polymer_tan.png',
  rubber: 'tex_rubber.png', brass: 'tex_brass.png', optic_front: 'tex_optic_front.png',
  optic_rear: 'tex_optic_rear.png', light_lens: 'tex_light_lens.png', laser_lens: 'tex_laser_lens.png',
  amber: 'tex_amber_accent.png', wood: 'tex_wood.png', bakelite: 'tex_bakelite.png',
  od_green: 'tex_od_green.png', blued_steel: 'tex_blued_steel.png',
};
const texLoader = new THREE.TextureLoader();
const TEX = {};
await Promise.all(Object.entries(fileMap).map(async ([k, fname]) => {
  const t = await texLoader.loadAsync('/textures/' + fname);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping;
  TEX[k] = t;
}));

const out = document.getElementById('out');
const g = out.getContext('2d');

const glCanvas = document.createElement('canvas');
const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.48;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);

function drawBackdrop() {
  const base = g.createLinearGradient(0, 0, 330, 900);
  base.addColorStop(0, '#181a18');
  base.addColorStop(1, '#0e100e');
  g.fillStyle = base;
  g.fillRect(0, 0, 1600, 900);
  const g1 = g.createRadialGradient(340, 320, 0, 340, 320, 740);
  g1.addColorStop(0, 'rgba(240,160,32,.11)');
  g1.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = g1; g.fillRect(0, 0, 1600, 900);
  const g2 = g.createRadialGradient(1340, 650, 0, 1340, 650, 700);
  g2.addColorStop(0, 'rgba(92,102,88,.12)');
  g2.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = g2; g.fillRect(0, 0, 1600, 900);
  g.fillStyle = 'rgba(255,255,255,.026)';
  for (let x = 0; x < 1600; x += 32) g.fillRect(x, 0, 1, 900);
  for (let y = 0; y < 900; y += 32) g.fillRect(0, y, 1600, 1);
}

function panel(x, y, w, h, title, idx) {
  g.save();
  g.fillStyle = 'rgba(20,23,20,.82)';
  g.fillRect(x, y, w, h);
  g.strokeStyle = 'rgba(240,160,32,.34)';
  g.lineWidth = 1.5;
  g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
  g.fillStyle = '#f0a020';
  g.fillRect(x, y, 4, 24);
  g.font = '14px "Share Tech Mono", monospace';
  g.fillStyle = '#f0a020';
  g.textBaseline = 'middle';
  g.textAlign = 'left';
  g.fillText('0' + idx + ' // ' + title, x + 14, y + 13);
  g.restore();
}

function convertMats(obj) {
  obj.traverse((child) => {
    if (!child.isMesh) return;
    const mats = Array.isArray(child.material) ? child.material : [child.material];
    const conv = mats.map((m) => {
      const n = m.name || '';
      const tex = TEX[n] || null;
      let metalness = 0.25, roughness = 0.62;
      let emissive = new THREE.Color(0x000000), emissiveMap = null, emissiveIntensity = 0;
      if (n === 'gunmetal') { metalness = 0.56; roughness = 0.34; }
      else if (n === 'phosphate') { metalness = 0.28; roughness = 0.62; }
      else if (n === 'cavity') { metalness = 0.04; roughness = 0.96; }
      else if (n === 'steel') { metalness = 0.84; roughness = 0.24; }
      else if (n === 'brass') { metalness = 0.86; roughness = 0.28; }
      else if (n === 'polymer_fde' || n === 'polymer_tan' || n === 'od_green') { metalness = 0.04; roughness = 0.72; }
      else if (n === 'rubber') { metalness = 0.02; roughness = 0.90; }
      else if (n === 'optic_front') { metalness = 0.10; roughness = 0.08; emissive = new THREE.Color(0x2868b8); emissiveIntensity = 0.45; }
      else if (n === 'optic_rear') { metalness = 0.08; roughness = 0.06; emissive = new THREE.Color(0x2088c8); emissiveIntensity = 0.38; }
      else if (n === 'light_lens') { metalness = 0.05; roughness = 0.05; emissive = new THREE.Color(0xfff4d0); emissiveIntensity = 0.55; }
      else if (n === 'laser_lens') { metalness = 0.05; roughness = 0.08; emissive = new THREE.Color(0xff2a1a); emissiveIntensity = 0.85; }
      else if (n === 'amber') { metalness = 0.15; roughness = 0.28; emissive = new THREE.Color(0xf09c18); emissiveIntensity = 0.35; }
      return new THREE.MeshStandardMaterial({
        map: tex, color: tex ? 0xffffff : m.color, metalness, roughness, emissive, emissiveMap, emissiveIntensity,
        side: THREE.FrontSide,
      });
    });
    child.material = Array.isArray(child.material) ? conv : conv[0];
  });
}

function renderView(obj, w, h, azDeg, elDeg, fill = 0.78) {
  renderer.setSize(w, h, false);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xeef2f8, 0x2a2e28, 1.35));
  const key = new THREE.DirectionalLight(0xfff4e0, 2.4);
  key.position.set(12, 18, 14);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x88b4e8, 1.25);
  rim.position.set(-14, 10, -16);
  scene.add(rim);
  const fillL = new THREE.DirectionalLight(0xf0b060, 0.55);
  fillL.position.set(-12, -4, 10);
  scene.add(fillL);

  const clone = obj.clone(true);
  const box = new THREE.Box3().setFromObject(clone);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  clone.position.sub(center);
  scene.add(clone);

  const camera = new THREE.PerspectiveCamera(30, w / h, 0.05, 500);
  const az = azDeg * Math.PI / 180;
  const el = elDeg * Math.PI / 180;
  const dir = new THREE.Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az));
  const right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), dir).normalize();
  const up = new THREE.Vector3().crossVectors(dir, right).normalize();

  // Compute projected extent for tight framing
  const hx = size.x * 0.5, hy = size.y * 0.5, hz = size.z * 0.5;
  const extR = Math.abs(right.x) * hx + Math.abs(right.y) * hy + Math.abs(right.z) * hz;
  const extU = Math.abs(up.x) * hx + Math.abs(up.y) * hy + Math.abs(up.z) * hz;
  const extD = Math.abs(dir.x) * hx + Math.abs(dir.y) * hy + Math.abs(dir.z) * hz;
  const halfFovV = Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));
  const halfFovH = halfFovV * (w / h);
  const dist = Math.max(extU / (halfFovV * fill), extR / (halfFovH * fill)) + extD * 1.1;

  camera.position.copy(dir.multiplyScalar(dist));
  camera.lookAt(0, 0, 0);
  renderer.render(scene, camera);
  return glCanvas;
}

window.renderCard = async (info) => {
  drawBackdrop();
  const obj = await new Promise((resolve, reject) => {
    const mtlLoader = new MTLLoader();
    mtlLoader.setPath('/parts/');
    mtlLoader.load('viewer.mtl', (mats) => {
      mats.preload();
      const loader = new OBJLoader();
      loader.setMaterials(mats);
      loader.load('/parts/' + info.id + '.obj', resolve, undefined, reject);
    }, undefined, reject);
  });
  convertMats(obj);

  // Header
  g.save();
  g.font = '34px "Share Tech Mono", monospace';
  g.textBaseline = 'middle';
  g.textAlign = 'left';
  const grad = g.createLinearGradient(0, 26, 0, 70);
  grad.addColorStop(0, '#ffd480'); grad.addColorStop(0.5, '#f0a020'); grad.addColorStop(1, '#b86e0c');
  g.fillStyle = grad;
  g.fillText(info.name + '  ·  ' + info.caliber, 32, 48);

  g.textAlign = 'right';
  g.font = '18px "Share Tech Mono", monospace';
  g.fillStyle = '#c8c4ba';
  g.fillText('ID: oa:' + info.id + '  |  SLOT: ' + info.slots.join(',').toUpperCase(), 1568, 36);
  g.font = '16px "Share Tech Mono", monospace';
  g.fillStyle = '#f0a020';
  g.fillText(info.tris.toLocaleString() + ' TRIS  |  ' + info.category + '  |  UV [0.004, 0.996]', 1568, 62);
  g.restore();

  // Panels
  panel(32, 92, 980, 490, 'HERO 3/4 VIEW', 1);
  g.drawImage(renderView(obj, 960, 450, 140, 20, 0.78), 42, 122);

  panel(1032, 92, 536, 236, 'FRONT / MUZZLE', 2);
  g.drawImage(renderView(obj, 516, 196, 180, 8, 0.74), 1042, 122);

  panel(1032, 346, 536, 236, 'REAR / OCULAR', 3);
  g.drawImage(renderView(obj, 516, 196, 0, 6, 0.74), 1042, 376);

  panel(32, 600, 980, 268, 'SIDE PROFILE', 4);
  g.drawImage(renderView(obj, 960, 228, 90, 0, 0.78), 42, 630);

  panel(1032, 600, 536, 268, 'SPECIFICATIONS & STATS', 5);
  g.save();
  g.font = '18px "Share Tech Mono", monospace';
  g.fillStyle = '#d8d4ca';
  g.textAlign = 'left';
  let sy = 648;
  for (const [k, v] of Object.entries(info.stats)) {
    g.fillStyle = '#8c9488';
    g.fillText(k.toUpperCase().padEnd(14, ' '), 1058, sy);
    g.fillStyle = '#ffd480';
    g.fillText(String(v), 1240, sy);
    sy += 28;
  }
  const sz = [
    (info.bounds_max[0] - info.bounds_min[0]).toFixed(2),
    (info.bounds_max[1] - info.bounds_min[1]).toFixed(2),
    (info.bounds_max[2] - info.bounds_min[2]).toFixed(2),
  ];
  g.fillStyle = '#8c9488';
  g.fillText('BOUNDS (1/16)'.padEnd(14, ' '), 1058, 824);
  g.fillStyle = '#c8c4ba';
  g.fillText(sz.join(' x '), 1240, 824);
  g.restore();

  return out.toDataURL('image/png');
};

window.renderIcon = async (info) => {
  const obj = await new Promise((resolve, reject) => {
    const mtlLoader = new MTLLoader();
    mtlLoader.setPath('/parts/');
    mtlLoader.load('viewer.mtl', (mats) => {
      mats.preload();
      const loader = new OBJLoader();
      loader.setMaterials(mats);
      loader.load('/parts/' + info.id + '.obj', resolve, undefined, reject);
    }, undefined, reject);
  });
  convertMats(obj);
  const c = renderView(obj, 128, 128, 138, 22, 0.80);
  return c.toDataURL('image/png');
};
</script>
</body>
</html>`;

const server = http.createServer((req, res) => {
  const urlPath = (req.url || '/').split('?')[0];
  if (urlPath === '/' || urlPath === '/index.html') {
    res.writeHead(200, { 'Content-Type': MIME['.html'] });
    res.end(HTML);
    return;
  }
  if (urlPath === '/font.ttf') {
    res.writeHead(200, { 'Content-Type': MIME['.ttf'] });
    res.end(fs.readFileSync(FONT_PATH));
    return;
  }
  let filePath = null;
  if (urlPath.startsWith('/three/')) filePath = path.join(THREE_ROOT, urlPath.slice('/three/'.length));
  else if (urlPath.startsWith('/parts/') && urlPath.endsWith('.mtl')) {
    const cleanMtl = fs.readFileSync(path.join(PARTS_DIR, 'viewer.mtl'), 'utf8')
      .split(/\r?\n/).filter((l) => !l.startsWith('map_Kd ')).join('\n');
    res.writeHead(200, { 'Content-Type': MIME['.mtl'] });
    res.end(cleanMtl);
    return;
  }
  else if (urlPath.startsWith('/parts/')) filePath = path.join(PARTS_DIR, urlPath.slice('/parts/'.length));
  else if (urlPath.startsWith('/textures/')) filePath = path.join(TEX_DIR, urlPath.slice('/textures/'.length));
  if (filePath && fs.existsSync(filePath)) {
    res.writeHead(200, { 'Content-Type': MIME[path.extname(filePath)] || 'application/octet-stream' });
    res.end(fs.readFileSync(filePath));
    return;
  }
  res.writeHead(404);
  res.end('Not found');
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const { port } = server.address();

const browser = await chromium.launch({
  executablePath: CHROME_EXE,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${port}/`);
await page.waitForFunction(() => typeof window.renderCard === 'function');

for (const info of manifest) {
  const dataUrl = await page.evaluate((i) => window.renderCard(i), info);
  const b64 = dataUrl.replace(/^data:image\/png;base64,/, '');
  fs.writeFileSync(path.join(OUT_DIR, `${info.id}.png`), Buffer.from(b64, 'base64'));

  const iconUrl = await page.evaluate((i) => window.renderIcon(i), info);
  const iconB64 = iconUrl.replace(/^data:image\/png;base64,/, '');
  fs.writeFileSync(path.join(ICON_OUT_DIR, `${info.id}.png`), Buffer.from(iconB64, 'base64'));
  console.log('  rendered card + icon:', info.id + '.png');
}

await browser.close();
server.close();
console.log(`DONE: ${manifest.length} showcase cards rendered to ${OUT_DIR}`);
