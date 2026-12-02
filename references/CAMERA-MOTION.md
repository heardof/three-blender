# 镜头推进与运镜施工规范（摄影指导 cinematographer）

**核心纪律：禁止只写「镜头推进」四个字。必须给关键帧表、缓动、速度上限、景深与构图。**

---

## 一、推进三段式（叙事结构）

| 段 | 名称 | 机位 | 焦距 | 时长占比 | 观众心理 |
|---|---|---|---|---|---|
| 1 | **建立** Establish | 远、高、广 | 24–35mm | 30–40% | 「这是哪里」 |
| 2 | **接近** Approach | 中距、降到视平线 | 35–50mm | 35–45% | 「正在发生什么」 |
| 3 | **沉浸** Immerse | 近、人眼高度或贴近主体 | 50–85mm | 20–30% | 「我在现场」 |

广州塔人潮片实测参数（可直接复用为模板）：

```
段1 t=0    pos[-3.2, 7.2, 30.0]  lookAt[1.6, 5.4, -11]  fov 54
段3 t=18   pos[ 0.9, 1.78, 11.0] lookAt[1.6, 3.0, -11]  fov 48
```

要点：**相机高度从 7.2m 降到 1.78m（人眼高度）**，观众才会从「俯瞰模型」变成「站在人群里」。

---

## 二、关键帧表（必填格式）

```json
{
  "id": "SH1",
  "size": "大远景→中景",
  "focal_mm": 35,
  "fov": 54,
  "keyframes": [
    { "t": 0,  "pos": [-3.2, 7.2, 30], "lookAt": [1.6, 5.4, -11], "fov": 54, "focus": 32 },
    { "t": 7,  "pos": [-1.4, 4.1, 21], "lookAt": [1.6, 4.4, -11], "fov": 52, "focus": 23 },
    { "t": 18, "pos": [ 0.9, 1.78, 11], "lookAt": [1.6, 3.0, -11], "fov": 48, "focus": 12 }
  ],
  "easing": "smootherstep",
  "speed_cap": "25% 画宽/秒",
  "dof": { "fstop": 2.8, "focus_pull": [32, 12] },
  "composition": "主体居中偏右，占画面高 62%",
  "screen_direction": "左→右",
  "handheld": 0.0
}
```

### 缓动函数库（按情绪选）

| 函数 | 公式 | 适用 |
|---|---|---|
| `linear` | `p` | 机械、匀速扫描、数据流 |
| `smoothstep` | `p²(3-2p)` | 常规推进 |
| `smootherstep` | `p³(6p²-15p+10)` | **电影级慢推进（推荐默认）** |
| `easeOutCubic` | `1-(1-p)³` | 快速切入后稳稳定住 |
| `easeInOutQuint` | 分段五次 | 强烈起停，配合甩镜 |
| `expoOut` | `1-2^(-10p)` | 冲击式推近 |

**速度上限**：画面位移 ≤ 每秒 25% 画宽。超过会眩晕，且软渲染下运动模糊成本暴涨。

---

## 三、焦距与 FOV 换算

```
fov_deg = 2 * atan( (sensorHeight_mm / 2) / focal_mm ) * 180 / PI
```
Three.js `PerspectiveCamera.fov` 是**垂直** FOV，全画幅 sensorHeight = 24mm。

| 焦距 | 垂直 FOV | 观感 |
|---|---|---|
| 24mm | 53.1° | 广角，空间夸张，边缘拉伸 |
| 35mm | 37.8° | 自然广角，建立镜头常用 |
| 50mm | 27.0° | 接近人眼，中景 |
| 85mm | 16.1° | 压缩空间，人像/主体特写 |

> 注意：上表按 24mm 传感器高度计算；若用水平 FOV 需换算，别混用。

---

## 四、景深与焦点拉动

- `fstop` 越小景深越浅；软渲染下用 BokehPass，`focus` 用**世界距离**不是归一化值。
- **focus pull**：从前景（如人群 3m）拉到主体（塔 32m），给起止值与缓动。
- 性能：Bokeh 是重 pass，`perf-engineer` 预算内才开；不开就用雾+构图制造层次。

---

## 五、构图与连续性

1. **三分法**：主体落在画面 1/3 或 2/3 线；地平线不要正好居中。
2. **引导线**：道路、栏杆、人群走向指向主体。
3. **前景遮挡**：画面边缘放 15–30% 遮挡物，立刻产生纵深。
4. **头部留白**：人物特写头顶留 5–10% 空间。
5. **180° 轴线**：跨镜头保持屏幕方向一致；越轴必须给动机镜头（如环绕摇过轴）。

---

## 六、确定性实现（Three.js 骨架）

```js
// camera-plan 关键帧插值：一切由 seek(frame) 驱动
function evalCamera(plan, t) {
  const ks = plan.keyframes;
  let i = 0;
  while (i < ks.length - 2 && t > ks[i + 1].t) i++;
  const a = ks[i], b = ks[i + 1];
  const raw = (t - a.t) / Math.max(1e-6, b.t - a.t);
  const p = smootherstep(Math.min(1, Math.max(0, raw)));
  const lerp3 = (u, v) => u.map((x, k) => x + (v[k] - x) * p);
  return {
    pos: lerp3(a.pos, b.pos),
    lookAt: lerp3(a.lookAt, b.lookAt),
    fov: a.fov + (b.fov - a.fov) * p,
    focus: a.focus + (b.focus - a.focus) * p,
  };
}
```

**禁止**：`Date.now()`、`performance.now()`、`requestAnimationFrame`、`Math.random()` 参与相机。
手持微抖也要用 `sin(t*f1)+sin(t*f2)` 这类纯函数，不能用随机数。

---

## 七、验收

- [ ] 每镜头有景别/焦距/FOV/关键帧/缓动/景深/构图
- [ ] 推进分三段，每段有时长与位移量
- [ ] 速度 ≤25% 画宽/秒
- [ ] 跨镜头轴线一致
- [ ] 首/中/尾三帧实测构图达标
- [ ] 相机全部由 seek 驱动
