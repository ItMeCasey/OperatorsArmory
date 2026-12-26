/**
 * Transparent 128x128 3/4 isometric GUI icon renderer for OperatorsArmory .obj models.
 * Usage: node scripts/obj_pipeline/render_icons.mjs <build_dir> <out_icon_dir>
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('H:/Minecraft Projects/Diorama/node_modules/playwright-core');

const THREE_ROOT = 'H:/Minecraft Projects/Diorama/node_modules/three';
const CHROME_EXE = 'C:/Users/casey/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe';
const ICON_SIZE = 128;

const [, , buildDirArg, outDirArg] = process.argv;
if (!buildDirArg || !outDirArg) {
  console.error('Usage: node render_icons.mjs <build_dir> <out_icon_dir>');
  process.exit(1);
}

const BUILD_DIR = path.resolve(buildDirArg);
const PARTS_DIR = path.join(BUILD_DIR, 'parts');
const OUT_DIR = path.resolve(outDirArg);
fs.mkdirSync(OUT_DIR, { recursive: true });

// Discover all individual part .obj files + any assembled hero .obj in BUILD_DIR
const targets = [];
if (fs.existsSync(PARTS_DIR)) {
  for (const f of fs.readdirSync(PARTS_DIR).sort()) {
    if (f.endsWith('.obj')) {
      targets.push({ id: path.basename(f, '.obj'), url: `/parts/${f}`, mtlDir: '/parts/', mtlName: 'viewer.mtl', angle: 'part' });
    }
  }
}
for (const f of fs.readdirSync(BUILD_DIR).sort()) {
  if (f.endsWith('.obj')) {
    targets.push({ id: path.basename(f, '.obj'), url: `/${f}`, mtlDir: '/', mtlName: 'viewer.mtl', angle: 'gun' });
  }
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.obj': 'text/plain; charset=utf-8',
  '.mtl': 'text/plain; charset=utf-8',
  '.png': 'image/png',
};

const HTML = `<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<script type="importmap">
{
  "imports": {
    "three": "/three/build/three.module.js",
    "three/addons/": "/three/examples/jsm/"
  }
}
</script>
</head>
<body style="margin:0;background:transparent;">
<canvas id="c" width="${ICON_SIZE}" height="${ICON_SIZE}"></canvas>
<script type="module">
import * as THREE from 'three';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';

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

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(${ICON_SIZE}, ${ICON_SIZE}, false);
renderer.setClearColor(0x000000, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.28;
renderer.outputColorSpace = THREE.SRGBColorSpace;

window.renderIcon = async (target) => {
  const obj = await new Promise((resolve, reject) => {
    const mtlLoader = new MTLLoader();
    mtlLoader.setPath(target.mtlDir);
    mtlLoader.load(target.mtlName, (mats) => {
      mats.preload();
      const loader = new OBJLoader();
      loader.setMaterials(mats);
      loader.load(target.url, resolve, undefined, reject);
    }, undefined, reject);
  });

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
      else if (n === 'brass') { metalness = 0.86; roughness = 0.26; }
      else if (n === 'polymer_fde' || n === 'polymer_tan') { metalness = 0.04; roughness = 0.82; }
      else if (n === 'rubber') { metalness = 0.02; roughness = 0.92; }
      else if (n === 'optic_front') { metalness = 0.35; roughness = 0.08; emissive = new THREE.Color(0x0c2432); emissiveIntensity = 0.45; }
      else if (n === 'optic_rear') { metalness = 0.15; roughness = 0.10; emissive = new THREE.Color(0xffffff); emissiveMap = tex; emissiveIntensity = 1.05; }
      else if (n === 'light_lens') { metalness = 0.42; roughness = 0.14; emissive = new THREE.Color(0xfff4dc); emissiveMap = tex; emissiveIntensity = 0.35; }
      else if (n === 'laser_lens') { metalness = 0.22; roughness = 0.12; emissive = new THREE.Color(0xff2818); emissiveIntensity = 0.95; }
      else if (n === 'amber') { metalness = 0.30; roughness = 0.32; emissive = new THREE.Color(0xf0a020); emissiveIntensity = 0.48; }
      else if (n === 'wood') { metalness = 0.04; roughness = 0.72; }
      else if (n === 'bakelite') { metalness = 0.08; roughness = 0.42; }
      else if (n === 'od_green') { metalness = 0.04; roughness = 0.80; }
      else if (n === 'blued_steel') { metalness = 0.78; roughness = 0.28; }
      return new THREE.MeshStandardMaterial({
        name: n, color: 0xffffff, map: tex, metalness, roughness,
        flatShading: true, emissive, emissiveMap, emissiveIntensity,
      });
    });
    child.material = Array.isArray(child.material) ? conv : conv[0];
  });

  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xf0f5fc, 0x45423c, 2.35));
  const key = new THREE.DirectionalLight(0xfff7e8, 3.4); key.position.set(30, 38, 22); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9bc8ff, 2.6); rim.position.set(-28, 22, -32); scene.add(rim);
  const fill = new THREE.DirectionalLight(0xdce4ee, 1.8); fill.position.set(24, 6, -24); scene.add(fill);

  // Subtle diagonal gun tilt for full rifles; crisp 3/4 isometric for individual parts
  const root = new THREE.Group();
  root.add(obj);
  if (target.angle === 'gun') {
    root.rotation.set(0.18, 0.72, -0.32);
  } else {
    root.rotation.set(0.32, 0.78, 0.0);
  }
  scene.add(root);
  root.updateMatrixWorld(true);

  const box = new THREE.Box3().setFromObject(root);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const span = Math.max(size.x, size.y, 1e-3);
  // Fit strictly inside ~82% of icon frame for safe transparent padding on all 4 edges
  const half = (span / 2) / 0.82;
  const depth = Math.max(size.z, span) * 2.5;
  const cam = new THREE.OrthographicCamera(-half, half, half, -half, 0.1, depth + 100);
  cam.position.set(center.x, center.y, center.z + depth * 0.6 + 10);
  cam.lookAt(center);

  renderer.clear();
  renderer.render(scene, cam);
  return document.getElementById('c').toDataURL('image/png');
};
window.__READY__ = true;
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
    const page = await browser.newPage({ viewport: { width: ICON_SIZE, height: ICON_SIZE } });
    await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle' });
    await page.waitForFunction(() => window.__READY__ === true, { timeout: 30000 });

    for (const t of targets) {
      const dataUrl = await page.evaluate((target) => window.renderIcon(target), t);
      const b64 = dataUrl.replace(/^data:image\/png;base64,/, '');
      const outPath = path.join(OUT_DIR, `${t.id}.png`);
      fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));
    }
    console.log(`Rendered ${targets.length} transparent ${ICON_SIZE}x${ICON_SIZE} icons into ${OUT_DIR}`);
  } finally {
    if (browser) await browser.close();
    server.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
