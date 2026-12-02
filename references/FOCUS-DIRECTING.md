# 讲解焦点规范（讲到哪高亮哪）· Three.js 3D 版

**画面元素多时，讲了某点却所有元素都在动 → 观众不知道看哪。必须：讲到哪，哪突出；其他弱化冻结。**

## 核心规则

1. **唯一真源**：以 plan.json 全局句 index 为准，`FOCUS_MAP[globalIndex] = Mesh.name`，绝对确定、可 seek、无状态
2. **焦点态**：scale ×1.08（乘在场景 update 的确定性 scale 之上，不覆盖揭示动画）、`emissiveIntensity 0.55` 自发光提亮
3. **非焦点**：材质 `opacity ×0.32`（transparent=true）、emissive 回落基线 0.12；**内部动画冻结**——场景 update 里对非焦点元素只给静态姿态（用固定相位，不用 ctx.lp）
4. **施加时机**：main.mjs 在 `scene.update(ctx)` 之后统一 traverse 施加焦点，再乘转场 fade；场景代码不要自己抢焦点逻辑
5. **切换**：焦点由句边界瞬时切换（确定性）；如需柔和过渡，用句内前 10 帧做 emissive/opacity 缓动，但 FOCUS_MAP 本身不变

## 代码模式

```js
// scenes.mjs —— 场景 update 内：非焦点元素冻结
update(ctx) {
  const focused = ctx.focus === "数据柱A";
  // 焦点元素：正常微动作
  r["数据柱A"].rotation.y = ctx.sceneProgress * Math.PI * 2;
  // 非焦点元素：固定相位（冻结），不随 lp/sceneProgress 动
  r["背景环"].rotation.y = focused ? 0.6 : ctx.sceneProgress * Math.PI;
}
```

```js
// main.mjs 已内置（无需场景重复实现）：
// applyFocus(group, focusName) → 焦点 scale×1.08 + emissive 0.55；非焦点 opacity×0.32
// applyFade(group, fade)       → 场景边界 0.4s 淡入淡出（G-TRANS）
```

**关键**：所有持续动画（旋转/浮动/粒子/数据流）必须写在 update(ctx) 里由 ctx 驱动；
禁止组件内部自走时钟。否则非焦点元素仍在动、且无法 seek。

## ⚠ 必踩坑：字幕层必须高于 WebGL 画布

字幕/画面文字在 DOM 覆盖层 `#overlay`（index.html），天然叠在 canvas 之上；
不要给 canvas 设 z-index，也不要往 WebGL 里画字幕（软渲染文字发虚）。
验收：渲染后抽帧检测字幕区（底部 64px 起）白字像素，应 > 数千。

## 验收清单

- 同一帧：焦点元素明显更亮/更大，非焦点明显变暗且静止
- 同一句内：焦点不跳变、步骤不重播（G-CLOCK）
- 任意 seek 到第 N 帧：画面与顺序渲染第 N 帧完全一致（确定性）
- 字幕带内无场景文字；DOM 画面文字距字幕带 ≥40px