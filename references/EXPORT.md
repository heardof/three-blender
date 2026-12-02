# 导出规则（渲染闸门）· Three.js 版

## 安全导出命令

```bash
cd <工作目录>
npm install            # 首次：three + puppeteer（自动下载 Chromium）
python scripts/07-export.py
# 等价于：
FFMPEG_BIN=$(which ffmpeg) node render.mjs --quality=85
```

管线：本地静态服务 → Puppeteer 无头 Chromium（SwiftShader 软渲染 WebGL）→
逐帧 `window.seek(frame)` + JPEG 截帧到 `out/frames/` → ffmpeg 编码 h264+aac 混入整轨配音。

## 参数为什么这样设

| 参数 | 原因 |
|---|---|
| `--enable-unsafe-swiftshader --use-angle=swiftshader` | 云主机无显卡，用 CPU 软渲染 WebGL，无需 GPU |
| `--no-sandbox --disable-dev-shm-usage` | 容器环境必需，/dev/shm 太小会导致 Chromium 崩溃 |
| JPEG quality 85 | 中间帧质量与磁盘占用的平衡；最终质量由 crf 决定 |
| `-crf 20 -preset veryfast` | 质量与速度平衡，别用 placebo/veryslow |
| `-ar 24000` | 对齐 edge-tts 源采样率（24kHz），避免重采样 |
| `-pix_fmt yuv420p` | 播放器兼容性 |
| `-shortest` | 画面帧数=音轨时长×fps，以最短流收尾防黑屏尾巴 |
| 单帧验证 `--start=N --end=N+1` | 替代 remotion still，审关键帧用 |

## 常见失败原因排查

1. **Chromium 起不来**：`Failed to launch the browser process` → 确认 `npm install` 完整（puppeteer 下载了 Chromium）；容器加 `--no-sandbox`
2. **WebGL 不可用**：页面黑屏/`Error creating WebGL context` → 确认启动参数含 `--enable-unsafe-swiftshader`；看 `[pageerror]` 日志
3. **页面 __ready 超时**：`waitForFunction` 超时 → 多为 scenes.mjs 语法错误或 plan.json 缺失；先 `node --check src/scenes.mjs`
4. **内存爆**：`Target closed` → 降分辨率（theme.json step1_主题.width/height）或分段渲染 `--start/--end` 后拼接
5. **模块 404**：`[console] Failed to load` → importmap 指向 `/node_modules/three/...`，必须在项目根 `npm install`
6. **音画不同步**：Duration ≠ 音轨时长 → 重跑 05-plan.py（ffprobe 实测），禁止手填时长
7. **磁盘空间**：逐帧 JPEG 占空间，`df -h` 确认；交付后可清 `out/frames/`

## 导出后验证（必做）

```bash
ffmpeg -i out/final.mp4 2>&1 | grep -E 'Duration|Stream'
# Duration 必须 ≈ 音轨真实时长
# 必须有 Video: h264 和 Audio: aac 两条流
ffmpeg -y -ss 1 -i out/final.mp4 -frames:v 1 out/verify.png
# 抽帧人工审：焦点/字幕带/画面文字
```

## 性能参考

SwiftShader 软渲染 1080p 约 1–3 帧/秒（视场景复杂度）；60 秒 30fps = 1800 帧，
约 10–30 分钟。预览可用 720p（theme.json 设 width/height）+ `--start/--end` 分段。