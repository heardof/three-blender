# simcraft 整合说明（v4.1.0）

来源：github.com/dotslashsimran/simcraft（MIT），完整 vendored 于 `vendor/simcraft/`，
也可以 symlink 到宿主 Agent 的技能目录，作为独立技能安装。

## 一、借了什么、谁在用

| simcraft 资产 | 整合方式 | 责任专家 | 步骤 |
|---|---|---|---|
| code-loop 渲染器（抖动抗锯齿+运动模糊+接缝帧） | 移植为 `scripts/render-loop.mjs`（playwright→puppeteer，SwiftShader 软渲染） | render-engineer | 8 |
| code-loop 无缝循环规则（相位纯函数/整数圈/噪声走圆/首尾同速） | 写入 three-engineer 任务与引擎规格 | three-engineer | 3,5 |
| code-loop check_loop.py（接缝/冻结/闪烁） | 封装 `scripts/17-loop-check.py`，CI 闸门 **G-LOOP**（仅循环模式） | render-engineer / CI | 8 |
| vox-explainer motion_check.py（>0.5s 冻结判死） | 封装进 `scripts/18-motion-audit.py`，CI 闸门 **G-MOTION**（所有成片） | render-engineer / CI | 8 |
| perspective-illusion blink_map.py（静止帧闪烁热力图） | 同上，闪烁像素 >2000 判 FAIL（--blink-max 可调） | render-engineer / CI | 8 |
| reverse-engineer-video（爆款逐镜头拆解法） | art-director 对标工具，量化进 taste-recipe | art-director | 3 |
| clean-audio（先测量后清理） | 用户提供真人录音时先清理再进时间轴 | voice-director | 6 |
| perspective-illusion / vox-explainer 风格方法 | 美术风格备选库（Read 原 SKILL.md 取法） | art-director | 3 |

未整合（与本技能管线重叠或场景不符）：rough-cut（口播粗剪，我们走 TTS）、
scripted-screencast / repo-timelapse（专用场景，需要时直接 Read 原技能）、
coding/learning/design/planning 类（非动画管线，保留在 vendor 供独立调用）。

## 二、第三种工作模式：无缝循环（loop）

在口播/无口播之外，新增**循环模式**：生成艺术、MG 循环背景、shader 视觉。

1. 需求单标注 `mode: loop`，plan.json 写 `loop: true` 与 LOOP 毫秒数（4/6/8/10s，须为 60/30/25fps 的整数帧）。
2. three-engineer 按 code-loop 规则出引擎规格；页面实现契约：
   `window.LOOP / READY / render(ms) / renderMany([[ms,jx,jy],...]) / setJitter(x,y) / probe(ms)`。
   模板：`vendor/simcraft/skills/video/code-loop/templates/three_starter.html`（或 shader_starter.html）。
3. 导出：`node scripts/render-loop.mjs <page.html> out/loop.mp4 [--preview] [--gif] [--size=1920x1080]`
   - 每帧 Halton 抖动多采样平均（抗锯齿）+ 快门内分层采样（运动模糊），probe 自动决定采样数（8–32）。
   - 自动写 `loop.seam-first.png / loop.seam-next.png`（t=0 与 t=LOOP 帧，纯周期页面应字节一致）。
4. 质检：`python3 scripts/17-loop-check.py out/loop.mp4 --heat out/blink.png`
   - 接缝：精确帧对比 + 视频内 40px 瓦片突变检测；冻结：跨缝静止段；闪烁：亮度抖变像素统计。
5. G-CLOCK 同样适用：禁止 Date.now()/rAF/Math.random()（渲染期），一切是相位的纯函数。

## 三、G-MOTION（所有成片必过）

```bash
python3 scripts/18-motion-audit.py out/final.mp4 --blink-heat out/blink-heat.png
```
- 冻结：任何 >0.5s 画面静止 → FAIL（开场 1s 豁免）——「每个节拍都必须有东西在动」。
- 闪烁：镜头近静止帧中亮度上下抖变的像素 >2000 → FAIL，热力图定位问题区域。
- 常见病因与修法（来自 simcraft）：屏幕锚定的噪点/纹理→改世界锚定；长焦 z-fighting→拉开表面间距；
  预览模式的 shimmer 是设计使然，只在终稿上判闪烁。

## 四、环境适配记录

- playwright → puppeteer；浏览器按 PUPPETEER_EXECUTABLE_PATH → /usr/local/bin/browser（若存在）→ puppeteer 自带 Chromium 顺序探测；--enable-unsafe-swiftshader --use-angle=swiftshader 支持无显卡软渲染。
- puppeteer screenshot 返回 Uint8Array：已用 Buffer.from 包装（接缝字节对比需要 Buffer.equals）。
- **render-loop.mjs 必须物化到项目目录再运行**（与 render.mjs 同理，ESM 从脚本所在目录解析 node_modules）：
  `cp <skill>/scripts/render-loop.mjs <项目>/ && cd <项目> && node render-loop.mjs ...`
- ffmpeg：FFMPEG / FFMPEG_BIN / imageio-ffmpeg 三级兜底。
- numpy 2.5.5 已具备（check_loop/blink_map 依赖）。
- 原包 image-gen 需外部 API key；未配置时跳过，生图改用宿主 Agent 的图片生成工具。

## 五、18-motion-audit 的两处标定（相对原版的改动及理由）

1. **冻结阈值**：原 motion_check 用 diff<1.0@160x90，实测会把电影级慢运镜误判为冻结
   （《智慧广州》慢运镜段 diff 0.3–1.0，真冻结 diff≈0）。内置版取 **0.15@320x180**：
   只抓真正停住的画面，容忍慢运镜。算法其余部分（0.5s 窗口、开场 1s 豁免）不变。
2. **闪烁检测流式化**：原 blink_map 一次性载入全片 float32，60s 720p 片会 OOM 被杀。
   内置版按 240 帧分块流式计算（同算法：符号翻转×静止帧掩码），内存 O(分块)，长片安全。

## 六、端到端验证记录（2026-12-01）

- G-MOTION 对《智慧广州》61.5s 成片：冻结 PASS、闪烁 0 像素 PASS。
- 循环链路：simcraft three_starter.html（LOOP=8000ms）→ render-loop.mjs --preview 240 帧
  → 17-loop-check：接缝 mean 0.000（3 像素 max 7，JPEG 预览编码所致）、冻结 0、闪烁 0，**RESULT: PASS**。