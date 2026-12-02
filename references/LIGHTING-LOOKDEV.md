# 超写实灯光与材质规范（lighting-artist + material-artist + compositor）

**结论先行：决定「像不像照片」的三件事，按影响力排序是 —— 光照 > 材质 > 几何。**
几何再精细，用一盏默认环境光 + 纯色材质，出来还是塑料玩具。

---

## 一、灯光 rig（每场必填）

### 1.1 三点光 + IBL

| 灯 | 作用 | 典型参数（夜景城市） |
|---|---|---|
| **Key 主光** | 定形体与投影方向 | DirectionalLight，intensity 2.4，色温 5200K，高度角 35° |
| **Fill 补光** | 抬暗部，控光比 | intensity 0.7，**光比 key:fill = 3:1** |
| **Rim 轮廓光** | 把主体从背景剥离 | intensity 1.2，从主体后侧 45° 打 |
| **IBL 环境光** | 提供真实反射与间接光 | HDRI 2k，`scene.environment`，`environmentIntensity` 0.6 |

光比参考：2:1 柔和商业感；3:1 自然；4:1–8:1 戏剧硬朗；1:1 平光（证件照，避免）。

### 1.2 阴影（最容易出 bug 的地方）

```js
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 60;
key.shadow.camera.left = -30; key.shadow.camera.right = 30;
key.shadow.camera.top = 30;   key.shadow.camera.bottom = -30;
key.shadow.bias = -0.0005;      // 防阴影痤疮（self-shadow acne）
key.shadow.normalBias = 0.02;   // 防漏光（peter-panning）
```

- 阴影相机范围必须**刚好包住主体**：范围太大 → 分辨率被摊薄，阴影糊成马赛克。
- 必须列 `castShadow` / `receiveShadow` 名单，不是全场景无脑开。
- 软渲染下 2048 是上限；群像用**接触阴影贴片**代替真实投影（见 §4）。

### 1.3 实用光源 practical

场景里看得见的灯（LED / 霓虹 / 路灯 / 屏幕 / 车灯）**必须既发光也照明**：

```js
mesh.material.emissive.setHex(0x74c2ff);
mesh.material.emissiveIntensity = 1.4;
const pl = new THREE.PointLight(0x74c2ff, 3, 12, 2); // 颜色/强度/距离/衰减
pl.position.copy(mesh.position);
```

只给 emissive 不给灯 → 物体自己亮但周围全黑，一眼假。

### 1.4 曝光与色彩链路

```js
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.outputColorSpace = THREE.SRGBColorSpace;
```

**雾的远平面红线**：`Fog(color, near, far)` 的 `far` 必须 **大于最远主体距离**。
实测教训：相机拉到 30m、塔在 33m，而 `far=34` → 整支塔被吞成灰影。改为 `far = 最远距离 × 1.6`。

---

## 二、PBR 材质（material-artist）

### 2.1 通道与色彩空间（错了就全毁）

| 贴图 | colorSpace | 备注 |
|---|---|---|
| `map` (BaseColor) | **SRGBColorSpace** | 唯一需要 sRGB 的 |
| `normalMap` | NoColorSpace | 线性数据 |
| `roughnessMap` | NoColorSpace | |
| `metalnessMap` | NoColorSpace | |
| `aoMap` | NoColorSpace | **需要第二套 UV（uv2）** |
| `emissiveMap` | SRGBColorSpace | |

```js
tex.colorSpace = THREE.SRGBColorSpace;   // 仅 baseColor / emissive
geo.setAttribute('uv2', geo.attributes.uv); // aoMap 必需
```

### 2.2 金属度与粗糙度

- **metalness 非 0 即 1**：金属=1，非金属=0。中间值只用于过渡/污渍/氧化。
- **roughness 必须分区**：禁止全场景统一 0.5。
  - 抛光金属 0.05–0.2；拉丝金属 0.3–0.45；混凝土 0.7–0.9；湿地面 0.15；干地面 0.8。

### 2.3 高级材质选型（MeshPhysicalMaterial）

| 效果 | 参数 | 用于 |
|---|---|---|
| 清漆 | `clearcoat: 1, clearcoatRoughness: 0.06` | 车漆、漆器、钢琴烤漆 |
| 绒感 | `sheen: 1, sheenRoughness: 0.4, sheenColor` | 布料、天鹅绒沙发 |
| 透射 | `transmission: 1, ior: 1.5, thickness: 0.5` | 玻璃、水、宝石 |
| 虹彩 | `iridescence: 1, iridescenceIOR: 1.3` | 贝壳、油膜、肥皂泡 |
| 各向异性 | `anisotropy: 0.8` | 拉丝金属、头发 |

### 2.4 真实感细节

1. **贴图必须真实扫描**（ambientCG / Poly Haven），英雄资产 ≥2k。
2. **tiling 防重复**：给 `repeat` + 随机 `offset`，大面积用 triplanar 或多层混合。
3. **做旧两档**：同一材质至少给 dry/wet 或 clean/worn 两档，用顶点色或遮罩混合。
4. **不要一尘不染**：边缘磨损、底部积灰、水渍痕迹，是「超写实」的分水岭。

---

## 三、后处理栈（compositor）

**顺序不可乱**：

```
RenderPass
  → GTAOPass / SSAOPass      环境光遮蔽，增强接触与体积
  → UnrealBloomPass          辉光（threshold 0.85 / strength 0.35 / radius 0.4）
  → BokehPass                景深（fstop / focus 世界距离）
  → MotionBlur               运动模糊（配合甩镜）
  → ColorGrade / LUT         调色
  → Vignette / Grain / CA    暗角、颗粒、色差
  → SMAAPass / FXAA          抗锯齿
  → OutputPass               色调映射 + 色彩空间（必须最后）
```

红线：

- **Bloom threshold 必须高于场景平均亮度**，否则整屏糊光。
- **Grain 用帧号做 seed**：`noise(uv, frameIndex)`，禁止 `Math.random()` 逐帧跳变 → 会触发 G-MOTION 闪烁失败。
- 暗角 ≤0.25、色差 ≤0.002，超了就是廉价滤镜感。
- pass 数受 `perf-engineer` 预算约束，软渲染下每个 pass 都是真金白银的秒数。

---

## 四、群像接触阴影（性能友好的真实感）

320 个 skinned mesh 全开真实阴影会直接拖垮软渲染。用一张径向渐变贴片 + InstancedMesh：

```js
const c = document.createElement('canvas'); c.width = c.height = 64;
const g = c.getContext('2d');
const grd = g.createRadialGradient(32, 32, 2, 32, 32, 30);
grd.addColorStop(0, 'rgba(0,0,0,0.85)');
grd.addColorStop(0.55, 'rgba(0,0,0,0.35)');
grd.addColorStop(1, 'rgba(0,0,0,0)');
g.fillStyle = grd; g.fillRect(0, 0, 64, 64);

const blobs = new THREE.InstancedMesh(
  new THREE.PlaneGeometry(0.95, 0.95),
  new THREE.MeshBasicMaterial({
    map: new THREE.CanvasTexture(c),
    transparent: true, opacity: 0.55, depthWrite: false,
  }),
  crowdCount
);
// 每帧把 dummy 放到每个人脚下 y=0.012，rotation.x = -PI/2
```

**一次 draw call 解决全部接地感**。opacity 0.5–0.6，别压太黑。

---

## 五、验收（`22-lookdev-audit.py`）

- [ ] 每场 key/fill/rim/IBL 齐全，光比与色温写死
- [ ] 阴影参数完整，有投影/接收名单
- [ ] 每个可见灯具既发光也照明
- [ ] 雾 far > 最远主体距离
- [ ] 材质色彩空间正确，aoMap 有 uv2
- [ ] 英雄资产真实扫描贴图 ≥2k，粗糙度分区
- [ ] 后处理顺序正确，OutputPass 最后
- [ ] Grain 确定性，不触发闪烁
