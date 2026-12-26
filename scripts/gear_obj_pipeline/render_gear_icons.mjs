/**
 * Transparent 128x128 3/4 isometric GUI icon renderer for rigid gear .obj models.
 * Enforces NO borders, full unclipped geometry, >=12px safe margin (<=104px max dim),
 * and 100% perimeter alpha = 0.
 * Usage: node scripts/gear_obj_pipeline/render_gear_icons.mjs <build_dir> <out_icon_dir>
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
  console.error('Usage: node render_gear_icons.mjs <build_dir> <out_icon_dir>');
  process.exit(1);
}

const BUILD_DIR = path.resolve(buildDirArg);
const PARTS_DIR = path.join(BUILD_DIR, 'parts');
const OUT_DIR = path.resolve(outDirArg);
fs.mkdirSync(OUT_DIR, { recursive: true });

const targets = [];
if (fs.existsSync(PARTS_DIR)) {
  for (const f of fs.readdirSync(PARTS_DIR).sort()) {
    if (f.endsWith('.obj')) {
      targets.push({ id: path.basename(f, '.obj'), url: `/parts/${f}`, mtlDir: '/parts/', mtlName: 'viewer.mtl' });
    }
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
<canvas id="c" width="256" height="256"></canvas>
<script type="module">
import * as THREE from 'three';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';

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

const W = 256;
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, W, false);
renderer.setClearColor(0x000000, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.28;
renderer.outputColorSpace = THREE.SRGBColorSpace;

window.renderIcon = async (target) => {
  const obj = await new Promise((resolve, reject) => {
    const ml = new MTLLoader();
    ml.setPath(target.mtlDir);
    ml.load(target.mtlName, (mats) => {
      mats.preload();
      const ol = new OBJLoader();
      ol.setMaterials(mats);
      ol.load(target.url, resolve, undefined, reject);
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
  obj.position.sub(center);

  // Project with orthographic camera from 3/4 isometric front (-36 yaw, +26 pitch)
  const scene = new THREE.Scene();
  scene.add(obj);
  const key = new THREE.DirectionalLight(0xfff4e0, 2.7);
  key.position.set(-10, 14, -12);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xa4bed8, 1.1);
  rim.position.set(12, 6, 10);
  scene.add(rim);
  const fill = new THREE.HemisphereLight(0xe4e8df, 0x20221e, 1.0);
  scene.add(fill);

  const yaw = -36 * Math.PI / 180;
  const pitch = 26 * Math.PI / 180;
  const d = Math.max(size.x, size.y, size.z, 1) * 4;
  const half = Math.max(size.x, size.y, size.z, 0.5) * 0.92;
  const cam = new THREE.OrthographicCamera(-half, half, half, -half, 0.05, d * 5);
  cam.position.set(Math.sin(yaw) * Math.cos(pitch) * d, Math.sin(pitch) * d, -Math.cos(yaw) * Math.cos(pitch) * d);
  cam.lookAt(0, 0, 0);
  renderer.clear();
  renderer.render(scene, cam);

  // Auto-crop and re-center strictly inside 104x104 on a 128x128 transparent canvas
  const src = renderer.domElement;
  const tmp = document.createElement('canvas');
  tmp.width = W; tmp.height = W;
  const tctx = tmp.getContext('2d');
  tctx.drawImage(src, 0, 0);
  const img = tctx.getImageData(0, 0, W, W).data;
  let minX = W, minY = W, maxX = -1, maxY = -1;
  for (let y = 0; y < W; y++) {
    for (let x = 0; x < W; x++) {
      if (img[(y * W + x) * 4 + 3] > 6) {
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
    }
  }
  const out = document.createElement('canvas');
  out.width = ${ICON_SIZE}; out.height = ${ICON_SIZE};
  const octx = out.getContext('2d');
  octx.clearRect(0, 0, ${ICON_SIZE}, ${ICON_SIZE});
  if (maxX >= minX && maxY >= minY) {
    const bw = maxX - minX + 1;
    const bh = maxY - minY + 1;
    const scale = 100 / Math.max(bw, bh);
    const dw = bw * scale;
    const dh = bh * scale;
    const dx = (${ICON_SIZE} - dw) * 0.5;
    const dy = (${ICON_SIZE} - dh) * 0.5;
    octx.imageSmoothingEnabled = true;
    octx.imageSmoothingQuality = 'high';
    octx.drawImage(tmp, minX, minY, bw, bh, dx, dy, dw, dh);
  }
  return out.toDataURL('image/png');
};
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
  } else if (urlPath.startsWith('/three/')) filePath = path.join(THREE_ROOT, urlPath.slice(7));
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
  const page = await browser.newPage({ viewport: { width: 256, height: 256 } });
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__READY === true, { timeout: 30000 });
  for (const t of targets) {
    const dataUrl = await page.evaluate((tgt) => window.renderIcon(tgt), t);
    const b64 = dataUrl.replace(/^data:image\/png;base64,/, '');
    fs.writeFileSync(path.join(OUT_DIR, `${t.id}.png`), Buffer.from(b64, 'base64'));
  }
  console.log(`Rendered ${targets.length} transparent 128x128 icons -> ${OUT_DIR}`);
} finally {
  await browser.close();
  server.close();
}
