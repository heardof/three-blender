// my-3d-video · Three.js 渲染核心（替代 Remotion Composition）
// 铁律：一切动画由 seek(frame) 确定性驱动，禁止 performance.now / requestAnimationFrame 实时时钟。
// G-CLOCK：过程演示步骤 = 当前口播句 ctx.step；句内进度 ctx.lp 只驱动微动作。
import * as THREE from 'three';
import { SCENES, FOCUS_MAP } from './scenes.mjs';

const plan = await (await fetch('/src/plan.json')).json();
let subtitles = [];
try { subtitles = await (await fetch('/src/subtitles.json')).json(); } catch (e) { /* 字幕未生成时静默 */ }

const FPS = plan.fps || 30;
const W = plan.width || 1920, H = plan.height || 1080;
const TOTAL = Math.ceil((plan.duration || 10) * FPS);
const FADE = 0.4; // 场景转场淡入淡出时长（秒），G-TRANS：禁止裸切

// ---------- 渲染器 / 相机 / 灯光 ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
document.getElementById('stage').appendChild(renderer.domElement);

const world = new THREE.Scene();
world.background = new THREE.Color(0x06142e);
world.fog = new THREE.Fog(0x06142e, 14, 34);

const camera = new THREE.PerspectiveCamera(45, W / H, 0.1, 100);
camera.position.set(0, 1.8, 7.5);
camera.lookAt(0, 0.8, 0);

world.add(new THREE.AmbientLight(0x9fb6d4, 1.25));
world.add(new THREE.HemisphereLight(0x9fd8ff, 0x0a1a2a, 0.75));
const key = new THREE.DirectionalLight(0xffffff, 2.9); key.position.set(4, 8, 6); world.add(key);
const rim = new THREE.DirectionalLight(0x2dd4ff, 1.9); rim.position.set(-6, 3, -4); world.add(rim);
const fill = new THREE.DirectionalLight(0xffb020, 0.8); fill.position.set(-3, 2, 5); world.add(fill);

// 渐进式环境光（提升金属/玻璃质感，替代 HDRI）
world.environment = null;

// 星空（确定性生成，不随帧变化）
{
  const N = 420, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const a = Math.sin(i * 12.9898) * 43758.5453, b = Math.sin(i * 78.233) * 12345.6789;
    pos[i * 3] = ((a - Math.floor(a)) - 0.5) * 40;
    pos[i * 3 + 1] = (b - Math.floor(b)) * 14 + 2;
    pos[i * 3 + 2] = -12 - (a - Math.floor(a)) * 10;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  world.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xbfe6ff, size: 0.06, transparent: true, opacity: 0.75 })));
}

// ---------- 场景注册（每个 plan.scenes 一个 THREE.Group） ----------
const registry = [];
const readyList = [];
for (const sc of plan.scenes) {
  const factory = SCENES[sc.id] || SCENES.intro;
  if (!factory) throw new Error('未知场景 id: ' + sc.id);
  const built = factory.build(THREE, { plan, scene: sc });
  const group = built.group || built;
  if (built.ready) readyList.push(built.ready);
  group.visible = false;
  group.traverse(o => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach(m => {
      m.transparent = true;
      m.userData.baseOpacity = m.opacity ?? 1;
      o.userData.baseScale = o.scale.x;
      m.userData.baseEmissive = m.emissiveIntensity ?? 0.12;
    });
    if (o.userData.focusable === undefined) o.userData.focusable = true;
  });
  world.add(group);
  registry.push({ meta: sc, factory, group, texts: factory.texts || [] });
}
await Promise.all(readyList); // 等贴图/模型就绪再开始截帧

// ---------- 焦点铁律：讲到哪高亮哪（3D 版） ----------
function applyFocus(group, focusName) {
  group.traverse(o => {
    if (!o.isMesh || !o.userData.focusable) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    const isFocus = focusName && (o.name === focusName || o.name.includes(focusName));
    o.scale.setScalar((o.userData.scaleNow ?? o.scale.x) * (isFocus ? 1.08 : 1));
    mats.forEach(m => {
      let op = o.userData.opacityNow ?? 1;
      if (focusName && !isFocus) op *= 0.42;
      m.opacity = Math.min(1, Math.max(0, op));
      if (m.emissive) {
        const e = o.userData.emissiveNow ?? 0.12;
        m.emissiveIntensity = isFocus ? Math.min(1.6, e * 1.9 + 0.25) : e;
      }
    });
  });
}

// ---------- 转场：场景边界淡入淡出 ----------
function applyFade(group, fade) {
  group.traverse(o => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach(m => { m.opacity *= fade; });
  });
}

// ---------- DOM 覆盖层：画面文字 + 字幕 ----------
const stBox = document.getElementById('screen-texts');
const subEl = document.getElementById('subtitle');
const subBox = subEl.querySelector('.box');
function renderOverlay(entry, t, lp) {
  stBox.innerHTML = '';
  const appear = Math.min(1, lp / 0.12);
  entry.texts.forEach((tx, i) => {
    const div = document.createElement('div');
    div.className = 'screen-text';
    div.textContent = tx.content;
    div.style.fontSize = (tx.size || 60) + 'px';
    div.style.color = tx.color || '#FFFFFF';
    div.style.top = tx.pos === 'top' ? '80px'
      : tx.pos === 'sub' ? (80 + (entry.texts[0]?.size || 72) * 1.25) + 'px'
      : tx.pos === 'bottom' ? '62%' : '42%';
    div.style.opacity = appear;
    stBox.appendChild(div);
  });
  const sub = subtitles.find(s => t >= s.start && t < s.end);
  if (sub) { subEl.style.display = 'flex'; subBox.innerHTML = sub.lines.map(l => `<div>${l}</div>`).join(''); }
  else subEl.style.display = 'none';
}

// ---------- 确定性 seek：渲染第 frame 帧 ----------
window.seek = function (frame) {
  const t = frame / FPS;
  let idx = registry.findIndex(r => t >= r.meta.start && t < r.meta.end);
  if (idx < 0) idx = t < (registry[0]?.meta.start ?? 0) ? 0 : registry.length - 1;
  registry.forEach((r, i) => { r.group.visible = i === idx; });
  const entry = registry[idx];
  if (!entry) { renderer.render(world, camera); return; }

  const lines = plan.lines.filter(l => l.scene === entry.meta.id);
  let step = lines.findIndex(l => t >= l.start && t < l.end);
  if (step < 0) step = t < (lines[0]?.start ?? 0) ? 0 : lines.length - 1;
  const line = lines[step];
  const lp = line ? Math.max(0, Math.min(1, (t - line.start) / Math.max(0.001, line.end - line.start))) : 1;
  const globalIndex = line ? line.index : (lines[lines.length - 1]?.index ?? 0);
  const focus = FOCUS_MAP[globalIndex] || null;

  const ctx = {
    t, local: t - entry.meta.start, step, lp, focus, fps: FPS,
    sceneProgress: lines.length ? (step + lp) / lines.length : 1,
    camera, THREE,
  };
  // 0) 复位材质基线（避免上一帧焦点/转场乘算被累加）
  entry.group.traverse(o => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    o.scale.setScalar(o.userData.baseScale ?? 1);
    mats.forEach(m => {
      m.opacity = m.userData.baseOpacity ?? 1;
      if (m.emissive) m.emissiveIntensity = m.userData.baseEmissive ?? 0.12;
    });
  });
  // 1) 场景确定性更新（可能改 scale/opacity/emissive）
  entry.factory.update(ctx);
  // 2) 采集本帧基线值，供焦点/转场乘算（避免逐帧累加）
  entry.group.traverse(o => {
    if (!o.isMesh) return;
    o.userData.scaleNow = o.scale.x;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    o.userData.opacityNow = mats[0]?.opacity ?? 1;
    o.userData.emissiveNow = mats[0]?.emissiveIntensity ?? 0.12;
  });
  // 3) 施加焦点、转场
  applyFocus(entry.group, focus);
  const fade = Math.max(0, Math.min(1, ctx.local / FADE, (entry.meta.end - t) / FADE));
  applyFade(entry.group, fade);
  // 4) 覆盖层 + 渲染
  renderOverlay(entry, t, lp);
  renderer.render(world, camera);
};

window.__meta = { totalFrames: TOTAL, fps: FPS, width: W, height: H };
window.seek(0);
window.__ready = true;