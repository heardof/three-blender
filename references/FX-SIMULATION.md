# 特效与仿真规范（fx-artist）

**核心纪律：一切特效状态必须是时间 t 的纯函数。`pos = f(seed, t)`，不是累积积分。**
渲染器逐帧 `seek(frame)`，任何依赖「上一帧」的实现都会导致同一帧号两次渲染结果不同。

---

## 一、粒子系统（雨/雪/火花/尘埃）

### 1.1 确定性循环公式

```js
// 雨滴：y 方向取模循环，保证无缝且可 seek
const H = 20;                       // 循环高度
for (let i = 0; i < COUNT; i++) {
  const seed = i * 0.6180339887;
  const x0 = (frac(seed * 12.9898) - 0.5) * SPREAD;
  const z0 = (frac(seed * 78.233)  - 0.5) * SPREAD;
  const speed = 8 + frac(seed * 3.7) * 4;
  const phase = frac(seed * 5.1) * H;
  const y = H - ((phase + speed * t) % H);   // ← 纯函数，可 seek
  pos[i*3] = x0; pos[i*3+1] = y; pos[i*3+2] = z0;
}
```

- `frac(x) = x - Math.floor(x)`，**不用 `Math.random()`**。
- 雪花加横向摆动：`x = x0 + 0.3*Math.sin(t*1.2 + seed*6.28)`。
- 火花用弹道解析解：`y = v0*t - 0.5*g*t²`，生命周期取模。

### 1.2 性能

| 项 | 上限（SwiftShader 软渲染） |
|---|---|
| 粒子数 | 6000–20000（Points 单 draw call） |
| 实现 | `Points` + 自定义 shader，或 `InstancedMesh` |
| 禁止 | 每个粒子一个 Mesh（draw call 爆炸） |

---

## 二、体积效果（烟/火/雾/光柱）

| 方案 | 适用 | 参数 |
|---|---|---|
| **分层 billboard 序列帧** | 烟、火、爆炸 | 8–16 层，alpha 混合，帧索引 = `floor(t*fps) % N` |
| **raymarch shader** | 体积云、光柱 | 步进 24–48 步，超出预算降步进 |
| **雾 + 光锥几何** | 丁达尔光柱 | ConeGeometry + 渐变 alpha，配合 Fog |

**禁止**：几个半透明球冒充烟雾。
**禁止**：满屏糊白（密度上限写死，与 lighting-artist 对齐）。

---

## 三、流体（水面/液体）

**Gerstner 波解析解**（禁止真 SPH 求解）：

```js
// 3–5 个波叠加
let y = 0;
for (const w of waves) {           // w = {A, k:[kx,kz], omega, phi}
  const phase = w.k[0]*x + w.k[1]*z - w.omega*t + w.phi;
  y += w.A * Math.sin(phase);
}
```

配套：法线由解析导数求得 → 反射用 envMap → 边缘 foam 用深度差遮罩。

---

## 四、布料与软体

优先级：

1. **顶点 shader 摆动**（推荐）：正弦叠加 + 风场，纯函数可 seek。
   ```glsl
   float sway = sin(uTime*2.0 + position.y*3.0) * 0.06 * smoothstep(0.0, 1.0, uv.y);
   transformed.x += sway;
   ```
2. **预烘焙顶点动画纹理（VAT）**：Blender 烘焙 → 贴图采样，完全确定性。
3. **实时质点弹簧**：仅在必须交互时用，**固定步长 + 可从 t=0 重放**，且要写进性能预算。

---

## 五、拖尾与破碎

- **拖尾**：固定长度环形缓冲的位置采样，位置由主体轨迹纯函数求得（不是累积记录）。
- **破碎**：预切分碎片 + 每片弹道解析解 + 触发时间；禁止实时刚体求解。

---

## 六、与节拍的对应

每个特效必须写：

```json
{ "id": "FX-rain", "trigger": [2.0, 18.0],
  "intensity_curve": "easeInOut", "beat_sync": true,
  "deterministic": "pos=f(seed,t) 取模循环", "seed": 1337 }
```

无口播节拍片：特效强度峰值必须落在节拍点上。

---

## 七、验收

- [ ] 每个特效有确定性公式与固定 seed
- [ ] 同一帧号两次渲染像素一致
- [ ] 粒子/体积有数量与 draw call 上限
- [ ] 布料/流体用解析或预烘焙，无不可控实时求解
- [ ] 特效与触发时间/节拍对齐
- [ ] 不造成 G-MOTION 闪烁失败
