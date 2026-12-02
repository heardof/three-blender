---
name: simcraft
description: simcraft 技能包（vendored from github.com/dotslashsimran/simcraft，MIT）：24 个视频/工程/学习/设计/规划技能。视频类与本库 three-blender 深度整合——code-loop（Three.js/GLSL 无缝循环渲染+接缝/冻结/闪烁质检）、perspective-illusion（日式透视错觉 3D 循环+闪烁热力图）、vox-explainer（Vox 风格逐词对齐解说图形+冻结检测）、reverse-engineer-video（爆款片逐镜头拆解）、clean-audio（先测量后处理的录音清理）、rough-cut（口播粗剪）、scripted-screencast（脚本化产品演示）、repo-timelapse（git 历史生长动画）。触发：喊「simcraft」或要求无缝循环/生成艺术视频/ shader 循环/透视错觉/拆解参考视频/录音清理。各子技能全文在 skills/<分类>/<名称>/SKILL.md。
version: 1.0.0
license: MIT
---

# simcraft（vendored 技能包索引）

来源：https://github.com/dotslashsimran/simcraft （MIT，保留原 LICENSE）。
本目录是 three-blender 的 vendor 副本，也可 symlink 到宿主 Agent 技能目录作为独立技能安装。子技能按需 Read 对应 SKILL.md 后执行。

## 与 three-blender 的整合关系（详见 three-blender/references/SIMCRAFT.md）

| 子技能 | 被谁用 | 入口 |
|---|---|---|
| video/code-loop | three-engineer / render-engineer | three-blender/scripts/render-loop.mjs（puppeteer 移植版）+ 17-loop-check.py |
| video/vox-explainer | render-engineer（motion_check） | three-blender/scripts/18-motion-audit.py |
| video/perspective-illusion | render-engineer（blink_map） | three-blender/scripts/18-motion-audit.py |
| video/reverse-engineer-video | art-director（对标拆解） | 直接 Read 其 SKILL.md |
| video/clean-audio | voice-director（真人录音清理） | skills/video/clean-audio/scripts/clean_audio.py |

## 全部 24 技能

- **video**: perspective-illusion, code-loop, reverse-engineer-video, scripted-screencast, repo-timelapse, rough-cut, clean-audio, vox-explainer
- **coding**: codebase-map, bisect-anything, flaky-test-killer, benchmark-honestly, api-design-review, security-threat-model, dx-audit
- **learning / design / planning**: 见 skills/ 目录（各含 SKILL.md + reference.md + scripts/）

## 环境适配说明

- 原包用 playwright；本技能已移植为 puppeteer（浏览器自动探测，SwiftShader 软渲染），见 three-blender/scripts/render-loop.mjs。
- ffmpeg 用 FFMPEG / FFMPEG_BIN 环境变量或 imageio-ffmpeg 兜底。
- image-gen 子技能需要外部 API key；未配置时跳过，生图改用宿主 Agent 的图片生成工具。