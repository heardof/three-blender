# simcraft-three (three-blender)

通用「视觉动画」生成技能：Three.js 真 3D + 动态图形，内置 40 人动画制作专家团队 / 12 部门。
A general-purpose visual-animation skill: real 3D via Three.js + motion graphics, with a built-in 40-expert animation production team across 12 departments.

Fork 自 hearof-video（Remotion 管线改造为 Three.js），
并整合 [simcraft](https://github.com/dotslashsimran/simcraft)（MIT，完整 vendored 于 `vendor/simcraft/`）。

## 能做什么

- 科普/教学动画、数据可视化动画、品牌 MG 动效、仿真/流程演示动画
- 三种模式：**口播**（edge-tts 配音驱动时间轴）/ **无口播**（音乐节拍驱动）/ **无缝循环**（simcraft code-loop，抖动抗锯齿+运动模糊）
- 渲染管线：Three.js (WebGL) → Puppeteer 无头逐帧 `seek(frame)` 截帧 → ffmpeg h264+aac；无显卡可用（SwiftShader 软渲染）

## 专家团队（config/production-team.json 单一事实源）

12 部门 40 专家：制片人 / 总导演 / **视效项目经理** / 故事总监 / 领域专家 / 编剧 / 艺术总监 /
角色与场景设计 / 分镜 / 动画总监 / 信息设计 / Three.js 引擎专家 / 技术动画 TD / 素材总监 /
**3D建模总专家（全类目）** / 3D 模型搜寻 / PBR 材质搜寻 / **资产管线** /
**置景总监** / **灯光指导** / **材质着色** / **特效仿真** /
动画总监 / **摄影指导** / **转场设计** / **绑定动画** / 信息设计 /
Three.js 引擎专家 / 技术动画 TD / **实时性能** / **合成调色** /
**Blender 深化部**：**Blender 项目经理** / **重拓扑专家** / **雕刻专家** / **着色节点专家** /
**渲染专家** / **物理仿真专家** / **绑定动画专家** / **回灌导出专家** /
音频总监 / 剪辑 / 字幕 / 渲染交付 / 总检验。

## 施工规范（references/）

| 文档 | 内容 |
|---|---|
| `MODELING.md` | C1–C8 全类目建模矩阵、真实度分级 T1/T2/T3、人物五项数值修正 |
| `ASSET-SOURCES.md` | 已实测核验的真实资产源与直链模式（Poly Haven 522 / Khronos / three.js / gobkit） |
| `SCENE-CONSTRUCTION.md` | 八层置景分解 L0–L7、每元素 12 字段、密度/遮挡/留白量化 |
| `CAMERA-MOTION.md` | 推进三段式、关键帧表、缓动库、焦距换算、景深与 180° 轴线 |
| `TRANSITIONS.md` | 12 类转场实现方案与参数、防闪烁红线 |
| `LIGHTING-LOOKDEV.md` | 三点光+IBL、阴影参数、PBR 通道与色彩空间、后处理栈顺序 |
| `FX-SIMULATION.md` | 粒子/体积/流体/布料/软体的确定性实现 |
| `BLENDER-REFINEMENT.md` | Three.js→Blender→回灌深化流程：L1–L6 等级、交接单、重拓扑/雕刻/着色/渲染/仿真/绑定、回灌归一、G-BLENDER 闸门 |

## 机器闸门

原有：G-ASSET-USE / G-ELEM-LAND / G-TRANS / G-ALIGN / G-CLOCK / G-HANDOFF / G-MOTION / G-LOOP

v5 新增（老项目自动降级 N/A）：

| 闸门 | 脚本 | 卡什么 |
|---|---|---|
| G-REAL | `19-asset-realism.py` | GLB 实测面数/贴图/PBR，英雄主体真实度红线 |
| G-SCENE | `20-scene-audit.py` | 八层齐全、12 字段、零占位词、落地率 ≥90% |
| G-TRANSITION | `21-transition-audit.py` | 边界覆盖率 100%、动机/handles、类型 ≥3 种 |
| G-LOOKDEV | `22-lookdev-audit.py` | 灯光 rig、雾 far、色彩空间、后处理顺序 |
| G-BLENDER | `23-blender-audit.py` | Blender 深化交接覆盖、各专家报告字段、回灌清单归一、回灌 glb 实测、差异台账无未仲裁偏差 |

**Blender 深化流程**：第 5 步 Three.js 场景完成 → 第 6 步 Blender 深化（重拓扑/雕刻/着色/渲染/仿真/绑定）
→ 回灌归一导出 `blender-refined.glb` → 回灌 Three.js 终渲染。无 Blender 时第 6 步自动降级 N/A，不追溯判死。
详见 `references/BLENDER-REFINEMENT.md`。

- **设计↔代码单通道沟通**：视效项目经理产出交接单 `handoff-spec.json` 与差异台账 `design-code-diff.json`，设计师不直接改代码、TD 不擅改设计意图。
- **专家调度**：`scripts/16-team-dispatch.py step|brief|roster` 生成任务书，宿主 Agent 用独立子代理逐岗派发。
- **机器闸门**：素材引用率 / 元素落地率 / 时钟确定性 / 设计-代码差异（G-HANDOFF）/ 运动质检（G-MOTION）/ 循环三检（G-LOOP），总检验一票否决。

## 快速开始

```bash
# 1) 安装为 Agent 技能：把本目录放进宿主 Agent 的技能目录（如 ~/.claude/skills/ 或豆包 .user_skills/）
# 2) 建项目（物化渲染模板）
python3 scripts/00-init.py 我的主题 --duration 60
cd videos/<项目目录> && npm install   # three + puppeteer
# 3) 按 SKILL.md 的 0-8 步工作流推进；导出：
python3 scripts/07-export.py
# 无缝循环模式（render-loop.mjs 需物化到项目目录运行）：
cp <skill>/scripts/render-loop.mjs . && node render-loop.mjs scene.html out/loop.mp4 --preview
python3 <skill>/scripts/17-loop-check.py out/loop.mp4
# 成片运动质检：
python3 <skill>/scripts/18-motion-audit.py out/final.mp4
```

依赖：Node 20+、Python 3.9+（edge-tts / imageio-ffmpeg / numpy / pillow）、ffmpeg。
浏览器自动探测：`PUPPETEER_EXECUTABLE_PATH` → `/usr/local/bin/browser`（若存在）→ puppeteer 自带 Chromium。
无需任何 API key（配音走免费的 edge-tts）。

## 目录

- `SKILL.md` — 技能主文档（工作流/铁律/闸门）
- `config/` — 团队、总检验闸门、主题配置
- `scripts/` — 00-18 号管线脚本 + render-loop.mjs
- `templates/` — index.html / main.mjs / scenes.mjs / render.mjs / storyboard 模板
- `references/` — 焦点导演法 / 资产规范 / 设计-代码交接协议 / simcraft 整合说明 / 团队名册
- `vendor/simcraft/` — simcraft 24 技能包（MIT，见其 LICENSE）

## License

MIT（本技能）；vendor/simcraft 保留原 MIT LICENSE 与出处。