// my-3d-video · 逐帧渲染器（替代 npx remotion render）
// 流程：本地静态服务 → Puppeteer 无头 Chromium(SwiftShader 软渲染 WebGL) →
//       逐帧 window.seek(frame) + JPEG 截帧 → ffmpeg 编码 h264+aac 并混入整轨配音。
// 用法：node render.mjs [--start=0] [--end=N] [--quality=85]
// 环境变量：FFMPEG_BIN（ffmpeg 路径，缺省用 PATH 里的 ffmpeg）
import puppeteer from 'puppeteer';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = Object.fromEntries(process.argv.slice(2).map(a => {
  const m = a.match(/^--([^=]+)=(.*)$/); return m ? [m[1], m[2]] : [a.replace(/^--/, ''), true];
}));
const MIME = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json', '.hdr': 'application/octet-stream', '.bin': 'application/octet-stream',
  '.css': 'text/css', '.woff2': 'font/woff2' };

const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const exe = process.env.PUPPETEER_EXECUTABLE_PATH
  || (fs.existsSync('/usr/local/bin/browser') ? '/usr/local/bin/browser' : undefined);
const browser = await puppeteer.launch({
  headless: 'new',
  ...(exe ? { executablePath: exe } : {}),
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader',
         '--use-angle=swiftshader', '--hide-scrollbars'],
});
const page = await browser.newPage();
page.on('pageerror', e => console.error('[pageerror]', e.message));
page.on('console', m => { if (m.type() === 'error') console.error('[console]', m.text()); });

await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'networkidle0', timeout: 120000 });
await page.waitForFunction('window.__ready === true', { timeout: 120000 });
const meta = await page.evaluate(() => window.__meta);
await page.setViewport({ width: meta.width, height: meta.height, deviceScaleFactor: 1 });

const start = parseInt(args.start || '0', 10);
const end = Math.min(parseInt(args.end || String(meta.totalFrames), 10), meta.totalFrames);
const quality = parseInt(args.quality || '85', 10);
const framesDir = path.join(ROOT, 'out', 'frames');
fs.mkdirSync(framesDir, { recursive: true });

console.log(`渲染 ${end - start} 帧 @ ${meta.width}x${meta.height} ${meta.fps}fps（SwiftShader 软渲染）`);
const t0 = Date.now();
for (let f = start; f < end; f++) {
  await page.evaluate(fr => window.seek(fr), f);
  await page.screenshot({ path: path.join(framesDir, `${String(f).padStart(6, '0')}.jpg`), type: 'jpeg', quality });
  if ((f - start) % 30 === 0) {
    const el = (Date.now() - t0) / 1000;
    console.log(`  帧 ${f}/${end}  已用 ${el.toFixed(0)}s  预计剩余 ${(el / Math.max(1, f - start + 1) * (end - f - 1)).toFixed(0)}s`);
  }
}
await browser.close();
server.close();

// ---------- ffmpeg 编码 + 混音 ----------
const ffmpeg = process.env.FFMPEG_BIN || 'ffmpeg';
const out = path.join(ROOT, 'out', 'final.mp4');
const narration = path.join(ROOT, 'public', 'audio', 'narration-full.mp3');
const cmd = ['-y', '-framerate', String(meta.fps), '-start_number', String(start),
  '-i', path.join(framesDir, '%06d.jpg')];
if (fs.existsSync(narration) && start === 0) cmd.push('-i', narration);
cmd.push('-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p');
if (fs.existsSync(narration) && start === 0) cmd.push('-c:a', 'aac', '-ar', '24000', '-shortest');
cmd.push('-movflags', '+faststart', out);
console.log('ffmpeg', cmd.join(' '));
const r = spawnSync(ffmpeg, cmd, { stdio: 'inherit' });
if (r.status !== 0) { console.error('ffmpeg 编码失败'); process.exit(1); }
console.log(`✅ 成片：${out}`);