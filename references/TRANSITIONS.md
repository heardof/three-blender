# 转场施工规范（转场设计师 transition-designer）

**核心纪律：每个场景边界都要有设计。禁止无动机裸切、纯黑场硬跳、全片只用一种转场。**

---

## 一、12 类转场库（含实现方案与参数）

| # | 类型 | 适用动机 | 实现要点 | 典型时长 |
|---|---|---|---|---|
| 1 | **匹配剪辑** match cut | 两场有同形状/同运动/同色 | 前后帧主体轮廓对齐（位置误差 <5% 画宽） | 0（硬切但对齐） |
| 2 | **运动接续** motion match | 运动方向一致 | 前场出画速度 = 后场入画速度 | 0–0.2s |
| 3 | **甩镜** whip pan | 顺运动方向甩到下一场 | 角速度 0→180°/s→0，配运动模糊 | 0.3–0.5s |
| 4 | **穿越遮挡物** wipe-through-object | 镜头穿过前景物体 | 指定遮挡 Mesh，相机路径穿过其包围盒 | 0.4–0.8s |
| 5 | **几何遮罩擦除** geometry wipe | 图形化品牌片 | 用形状 SDF/shader 做 mask，给边缘羽化 | 0.3–0.6s |
| 6 | **形变** morph | 同一物体两态 | 两端顶点数必须一致，顶点位置插值 | 0.5–1.0s |
| 7 | **光效闪白** light flash | 能量爆发/时间跳跃 | 曝光冲高再回落，**峰值 ≤1.6× 基准** | 0.15–0.3s |
| 8 | **换焦** rack focus | 注意力转移 | 前景虚→主体实，focus 曲线 | 0.4–0.8s |
| 9 | **粒子消散** particle dissolve | 消解/结束感 | 表面采样成点，按噪声阈值飞散 | 0.6–1.2s |
| 10 | **缩放穿入** dolly-zoom-in | 进入微观/内部 | 推进 + FOV 反向变化，保持主体尺寸 | 0.6–1.0s |
| 11 | **虹膜** iris | 复古/聚焦 | 圆形 mask 半径动画 | 0.4–0.7s |
| 12 | **速度重映射** speed ramp | 节奏强调 | 时间曲线先慢后快再慢 | 0.3–0.6s |

---

## 二、每条转场的必填字段

```json
{
  "id": "TR1",
  "from": "S1", "to": "S2", "at": 18.0,
  "type": "whip-pan",
  "motivation": "顺人流方向甩向下一场",
  "duration": 0.45, "frames": 14,
  "easing": "easeInOutCubic",
  "handles": { "in": 8, "out": 8 },
  "implementation": {
    "angular_velocity": "0→180°/s→0",
    "motion_blur": 0.6,
    "blur_samples": 8
  },
  "audio": "L-cut 提前 0.3s",
  "beat_locked": true
}
```

- **motivation 必填**：写不出动机的转场就是炫技，删掉。
- **handles**：前后各留 ≥6 帧，供剪辑微调切点。
- **audio**：硬切 / L-cut（声音先入）/ J-cut（声音延后）。
- **beat_locked**：无口播节拍片必须落在节拍点上。

---

## 三、Three.js 实现骨架

### 3.1 通用转场权重（确定性）

```js
// 返回 0..1 的转场进度；一切由 t 决定
function transitionWeight(tr, t) {
  const s = tr.at - tr.duration / 2, e = tr.at + tr.duration / 2;
  if (t <= s) return 0;
  if (t >= e) return 1;
  const p = (t - s) / (e - s);
  return easeInOutCubic(p);
}
```

### 3.2 甩镜 whip pan

```js
const w = transitionWeight(tr, t);
const yaw = (w - 0.5) * Math.PI;           // -90° → +90°
camera.rotation.y += yaw * 0.6;
// 运动模糊强度随角速度峰值变化（中间最快）
const speed = Math.sin(w * Math.PI);        // 0→1→0
postStack.motionBlur.amount = 0.6 * speed;
```

### 3.3 穿越遮挡物

```js
// 遮挡物必须是真实 Mesh（墙/柱/车身），相机路径穿过它
const w = transitionWeight(tr, t);
camera.position.lerpVectors(pathA, pathB, w);
// 穿越瞬间画面被物体填满 → 天然遮罩，无需额外 mask
occluder.material.opacity = 1;              // 禁止半透明穿帮
```

### 3.4 形变 morph

```js
// 前提：两端顶点数一致
const w = transitionWeight(tr, t);
const pos = geo.attributes.position;
for (let i = 0; i < pos.count; i++) {
  pos.setXYZ(i,
    a[i*3]   + (b[i*3]   - a[i*3])   * w,
    a[i*3+1] + (b[i*3+1] - a[i*3+1]) * w,
    a[i*3+2] + (b[i*3+2] - a[i*3+2]) * w);
}
pos.needsUpdate = true;
geo.computeVertexNormals();
```

### 3.5 光效闪白（防闪烁）

```js
const w = transitionWeight(tr, t);
const flash = Math.sin(w * Math.PI);        // 单峰，不是逐帧随机
renderer.toneMappingExposure = baseExposure * (1 + 0.6 * flash); // 峰值 ≤1.6×
```

> **红线**：闪白峰值超过 1.6× 基准、或用 `Math.random()` 做噪声，会被 G-MOTION 闪烁检测判死。

---

## 四、与淡入淡出的关系

技能原有 `applyFade`（0.4s）是**兜底**，不是设计。
有了 `transition-plan.json` 后：

- 边界若已设计转场 → 关闭该边界的默认 fade，避免「转场+淡入」双重叠加发灰。
- 未设计转场的边界 → `21-transition-audit.py` 直接判 FAIL。
- 共享材质对象（如人群）必须标 `userData.noFade`，否则 fade 会被多次乘算成透明。

---

## 五、验收（`21-transition-audit.py`）

- [ ] 场景边界覆盖率 100%
- [ ] 每条有类型/动机/时长/缓动/handles/音画关系
- [ ] 每条有可执行实现参数
- [ ] 全片转场类型 ≥3 种
- [ ] 无无动机裸切、无黑场硬跳
- [ ] 闪白峰值 ≤1.6×，不触发 G-MOTION 闪烁失败
