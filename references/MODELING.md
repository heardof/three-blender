# 全类目建模规范（3D建模总专家 modeler）

**信条：先搜真实资产，再谈建模；要么真实，要么不做。**
覆盖 8 大类目，每类都必须有覆盖策略，不许留空。资产源见 `ASSET-SOURCES.md`。

---

## 一、类目矩阵（C1–C8）

### C1 自然环境与地形植被

| 子类 | 首选真实资产 | 程序化方案（兜底） |
|---|---|---|
| 地形/山地/悬崖 | Poly Haven `coastal_cliff_01/02`、`coast_line_01/02` | 高度图 + PlaneGeometry 位移；真实 DEM 数据 |
| 岩石/山石 | Poly Haven `boulder_01`、`coast_rocks_01..05`（37 个） | IcosahedronGeometry + 噪声位移 |
| 树木/花草 | Poly Haven plants 57 个（`anthurium_botany_01` 等） | 分形枝干 + alpha 贴图叶片 |
| 水面/海洋 | — | **Gerstner 波**顶点位移 + 法线扰动 + 反射 |
| 云/星空/天体 | NASA 行星模型 | 球体 + 真实行星贴图；星空用 Points |
| 冰川 | Poly Haven nature 类 | 半透 transmission + 次表面近似 |

**水面铁律**：禁止真 SPH 流体求解（软渲染必死）。用解析 Gerstner 波：
`y = Σ A_i * sin(k_i·(x,z) - ω_i*t + φ_i)`，3–5 个波叠加即可。

### C2 载具、工业、设备

| 子类 | 首选真实资产 |
|---|---|
| 汽车 | **three.js `ferrari.glb`**（1.68MB，完整车漆 PBR）；Khronos `ToyCar`（5.4MB） |
| 飞机/飞船/航天器 | NASA-3D-Resources（Apollo Lunar Module、各类卫星，免费无版权） |
| 工业零件/工具 | Poly Haven industrial 98 个（`bench_vice_01`、`adjustable_wrench`、`bolt_cutters_01`） |
| 容器/管道 | Poly Haven containers 68 个（`Barrel_01/02/03`、`ammo_box`） |
| 机器人 | three.js `RobotExpressive.glb`（多段动画）；Khronos `BrainStem` |
| 数字孪生/钢结构 | 程序化参数化（梁柱截面 + 阵列），按真实图纸尺寸 |

**车漆必须用清漆**：`clearcoat: 1, clearcoatRoughness: 0.06`，否则像塑料玩具车。

### C3 道具静物

Poly Haven props 176 + furniture 85 + electronics 32，全部真实扫描。
Khronos 补充：`DamagedHelmet`（PBR 标杆）、`SheenChair`（绒感）、`Avocado`/`MandarinOrange`（食物）、
`Corset`（织物）、`Lantern`（玻璃+金属）、`IridescenceAbalone`（虹彩）。

**食物/器皿是超写实试金石**：优先真实扫描，程序化几乎不可能像。

### C4 生物与奇幻生物

| 子类 | 首选 |
|---|---|
| 带动画动物 | three.js `Horse.glb`/`Flamingo.glb`/`Parrot.glb`/`Stork.glb`；Khronos `Fox`（Survey/Walk/Run） |
| 昆虫/鱼类/恐龙 | gobkit `insect001/002`（60）、`dino`（10）、`animal*`（约 110）— **T2 低模，仅远景** |
| 怪物/神兽 | gobkit `minion`、`human006/010` 兽人系列 — T2 |
| 写实生物近景 | 需真实扫描源；找不到必须书面说明，不得用低模冒充 |

### C5 科学可视化

| 子类 | 方案 |
|---|---|
| 分子/晶体 | 真实结构数据（PDB/CIF）→ 球棍/空间填充；数据驱动，**这是 T3 的正当用途** |
| 解剖/器官 | NIH 3D（`3d.nih.gov`）真实医学模型 |
| 网络图/节点连线 | 程序化：力导向布局或固定坐标 + InstancedMesh 节点 + LineSegments 边 |
| 图表/等高线 | 程序化，**必须标注数据来源**（info-designer 负责） |
| 地球/地图 | 真实卫星贴图 + 球体；GeoJSON → 挤压几何 |
| 数学曲面/扭结/分形 | 程序化参数方程（TorusKnot / ParametricGeometry），**T3 正当用途** |

### C6 抽象视觉艺术

全部 T3 程序化正当用途：几何抽象、光带、网格、流动曲面、环结、体积光结构。
布料/软体见 `FX-SIMULATION.md`。**必须确定性**：相位纯函数，禁随机逐帧。

### C7 人物

**禁止胶囊 + 球。** 必须有脸、有衣着、有骨骼动画。

- 风格化人群：gobkit 纯市民 14 款（见 ASSET-SOURCES.md 选片纪律）
- 写实近景：需真实扫描人物资产；找不到必须书面说明并降级方案

### C8 建筑地标

- 现成：Khronos `Sponza`；three.js `LittlestTokyo.glb`（真实街区）
- 自建：按真实结构参数化。广州塔模板：
  - 24–28 根钢柱**抗扭双曲面格构**（奇偶柱扭向相反 → 斜交网格）
  - 轮廓双段 smoothstep：底宽 → 腰最细（t≈0.46）→ 顶部略外扩
  - **腰宽:总高 ≈ 1:20～1:24**（更细像竹竿/编织篮）
  - 两处观景平台环舱 + 锥形天线（≤总高 1/6）+ 航空障碍灯
  - **底部必须有裙楼基座接地**，否则悬空

---

## 二、人物接入五个必做数值修正（漏一个画面就废）

1. **单位归一化**：gobkit 模型高仅 0.13–0.18。`unitScale = 1.72 / bboxHeight`。
   不换算 → 人只有十几像素，像彩色小点。
2. **脚底落地**：模型原点多在**身体中心**。`updateMatrixWorld(true)` 后算 Box3，
   `position.y -= bbox.min.y`。不做 → 人一半埋进地里，看起来像躺着的玩偶堆。
3. **朝向**：多数 GLB 默认朝 **+Z**（正对镜头）。**不要再加 `Math.PI`**。
   加了 → 全员背对镜头，用户直接反馈「没有脸」。只有走路者转 `±PI/2` 朝行进方向。
4. **动画选段**：同库 Idle 姿态不一致（部分卧姿/蹲姿）。
   人群站立场景优先 `Walk` + `Special`，避免「一片躺倒」。
5. **确定性**：`mixer.setTime(t + offset)`，禁 `update(delta)` 累积、禁 `Date.now`/`rAF`。

诊断方法：单独渲染一个模型正面平视特写（不加动画），一眼看出是模型问题还是摆姿势问题。

---

## 三、场景级联调三条

1. **雾 far** 必须 > 最远主体距离（建议 ×1.6），否则地标被吞成灰影。
2. **接触阴影**：群像用 InstancedMesh 贴片（一次 draw call），见 LIGHTING-LOOKDEV.md §4。
3. **景深分层**：人群沿 -Z 铺 8–13m，近景允许裁掉下半身；中景完整人物 160–240px 高才有现场感。
   留白率 ≥0.25，否则糊成「玩偶堆」。

---

## 四、交付物

| 文件 | 内容 |
|---|---|
| `src/category-coverage.json` | C1–C8 每类的元素清单与覆盖策略（真实 URL / 程序化理由） |
| `src/geometry-spec.json` | 每主体尺寸/坐标/分段/材质槽/UV/LOD 三档/面数 |
| `src/modeler-report.json` | 面数与 draw call 汇总、超预算减面方案 |

---

## 五、验收

- [ ] C1–C8 全部有覆盖策略，无空类目
- [ ] 英雄主体 T1 真实资产或按真实结构建模，禁止纯色 primitive
- [ ] T2 低模只用于远景，近景不得冒充写实
- [ ] 每主体 LOD 三档 + 面数/draw call 预算
- [ ] 单位米制 / 朝向 +Z / 原点落底面
- [ ] 人物五项数值修正全部落实
- [ ] `19-asset-realism.py` 通过
