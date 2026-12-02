# Blender 深化施工规范（Three.js → Blender → 回灌）

> 归属：Blender 深化部（blender-pm / retopologist / sculptor / shader-artist / render-artist / fx-sim / rig-animator / exporter）
> 适用：three-blender v6.0.0 第 6 步「Blender 深化」
> 单一事实源：`config/production-team.json` 的 Blender 深化部 8 位专家

## 〇、为什么需要 Blender 深化

Three.js（WebGL）能把场景搭起来，但拓扑、雕刻、着色节点、Cycles 渲染、物理仿真、骨骼绑定这些
**真 3D 细化能力**是弱项。若让 TD 硬在 Three.js 里做，画面必然「假、塑料、不会动、渲染慢」。

**v6 的解法**：Three.js 场景完成后（第 5 步），把场景 glTF 交接给 Blender 做深度细化，
深化后回灌 Three.js 终渲染。流程：

```
Three.js scenes.mjs / scene-manifest / handoff-spec
        │  blender-pm 生成 blender-handoff.json
        ▼
Blender 深化（第 6 步）
  重拓扑 → 雕刻 → 着色 → 渲染  （并行前段）
  物理仿真 → 绑定动画 → 回灌导出  （并行后段）
        │  blender-exporter 归一导出 blender-refined.glb
        ▼
回灌 Three.js → Puppeteer 逐帧 seek → ffmpeg 终渲染
```

## 一、深化等级（L1–L6）

每个需深化的元素在 `blender-handoff.json` 中标注 `refine_level`，按等级决定深化深度：

| 等级 | 名称 | 负责专家 | 施工要点 |
|---|---|---|---|
| **L1** | 重拓扑 | blender-retopologist | 四边面为主、形变区环线、UV 归一、为细分预留布线 |
| **L2** | 雕刻 | blender-sculptor | 微观纹理、磨损、孔洞、褶皱；近景英雄主体必达 T1 超写实 |
| **L3** | 着色 | blender-shader-artist | Principled 节点树、次表面/清漆/绒感/透射/体积、色彩空间正确 |
| **L4** | 渲染 | blender-render-artist | Cycles/Eevee 灯光 rig、采样降噪、AO、体积、曝光、深化静帧 |
| **L5** | 仿真 | blender-fx-sim | Mantaflow 烟雾/流体、布料/软体、粒子、固定种子可 seek 复现 |
| **L6** | 绑定 | blender-rig-animator | Rigify 骨骼、约束、动画曲线、脚部接地、朝向归一 |

**默认**：背景元素 L1，英雄主体 L2，需要动画的角色/机械 L6。

## 二、交接单 `blender-handoff.json`

blender-pm 从 `scenes.mjs` / `scene-manifest.json` / `handoff-spec.json` 提取需深化元素，
产出 `src/blender-handoff.json`：

```json
{
  "handoff_version": 1,
  "scene": "skyline",
  "elements": [
    {
      "id": "E01",
      "mesh": "广州塔",
      "gltf_src": "public/models/guangzhou-tower.glb",
      "refine_level": "L2",
      "dimensions": ["topology", "sculpt", "shader", "render"],
      "priority": "P0",
      "refine_target": "重拓扑为四边面 + 为形变预留环线；雕刻格构磨损与铆钉孔洞",
      "reingest": "回灌 public/models/blender/refined/guangzhou-tower.refined.glb"
    }
  ]
}
```

**铁律**：
- 交接单必须覆盖 scene-manifest 中全部 L1/L2/L4 元素，无遗漏
- 每个元素有明确深化等级与目标维度，禁止「等/其他/若干」占位
- Blender 部只认交接单，不认口头描述

## 三、重拓扑施工规范（L1 · blender-retopologist）

**核心信条**：拓扑是动画与形变的地基。

1. **四边面优先**：面模式下用极形式/多边形建面，优先四边面，控制边数与密度
2. **形变环线**：为骨骼形变预留环线（眼周、关节、嘴周、颈肩），为细分预留均匀布线
3. **UV 归一**：UV 岛不重叠、无拉伸超 30°，接缝放隐蔽处
4. **高模降面**：雕刻后做重拓扑降面，烘焙 normal/AO/curvature 保留细节法线
5. **产出**：`src/blender-retopology.json`，每元素含顶点/边/面数、四边面占比、UV 检查、形变环线、烘焙贴图路径

**红线**：禁止直接删面硬切、禁止三角面堆叠、禁止无环线的形变区。
**验收**：四边面占比 ≥85%，UV 无重叠，形变区有环线，烘焙贴图齐全。

## 四、雕刻施工规范（L2 · blender-sculptor）

**核心信条**：细节决定真实感，塑料感来自零微观变化。

1. **分层雕刻**：多级刷（捏/刮/平/填充/抓取/松弛）从大轮廓到微纹理
2. **有机表面**：褶皱、毛孔、磨损、孔洞；硬表面：划痕、铆钉、接缝
3. **动态拓扑**：用动态拓扑或重网格保持布线可控，避免刷爆
4. **烘焙细节**：雕刻后烘焙 normal/curvature/AO，回灌时不丢细节
5. **近景标准**：近景英雄主体必须 T1 超写实，远景可降级

**红线**：禁止在未重拓扑的模型上无脑雕刻、禁止细节与材质逻辑矛盾（如木头雕出金属划痕）。
**产出**：`src/blender-sculpt.json`，每元素含细节清单与烘焙贴图路径。

## 五、着色施工规范（L3 · blender-shader-artist）

**核心信条**：材质是真实感的最后一层，塑料感九成来自着色错误。

1. **节点树**：用 Principled BSDF 节点树搭建材质，次表面用 Subsurface，绒感用 Sheen，透射用 Transmission，体积用 Volume
2. **通道映射**：baseColor 走 sRGB，其余线性；ORM 贴图正确映射（metallic/roughness/ao）
3. **色彩空间**：baseColor=sRGB，其余线性，aoMap 需 uv2
4. **渲染对齐**：与 blender-render-artist 对齐灯光曝光，确保回灌 Three.js 后观感一致
5. **回灌兼容**：节点树确保可回灌为 glTF PBR

**红线**：禁止纯色 Principled、禁止通道错配、禁止忽略色彩空间。
**产出**：`src/blender-shaders.json`，每元素含节点树清单与参数。

## 六、渲染施工规范（L4 · blender-render-artist）

**核心信条**：灯光与渲染决定画面贵不贵。

1. **灯光 rig**：三点光 + HDRI 环境光（IBL），实用光源既发光也照明
2. **渲染引擎**：Cycles 采样、降噪（OIDN/OpenImageDenoise）、AO、体积光、焦散按场景需求启用
3. **曝光与色彩空间**：sRGB 输出，线性工作流，噪点用固定种子保证确定性
4. **深化静帧**：渲染深化静帧供导演/用户审（每场首/中/尾各一张）
5. **回灌定标**：产出渲染参数供回灌 Three.js 定标

**红线**：禁止无环境光纯色打光、禁止随机噪点、禁止曝光与着色脱节。
**产出**：`src/blender-render.json`，含引擎/采样/降噪/AO/体积/曝光/色彩空间/静帧路径。

## 七、物理仿真施工规范（L5 · blender-fx-sim）

**核心信条**：物理仿真必须确定性可复现。

1. **引擎**：烟雾/流体用 Mantaflow，布料/软体用物理布料/软体，粒子用粒子系统，破碎用布尔/单元破碎
2. **固定种子**：仿真缓存用固定种子与固定帧率，禁止随机初速导致不可复现
3. **缓存烘焙**：仿真结果烘焙为网格序列或体积缓存，回灌时用确定性 seek 对齐
4. **风格对齐**：与 fx-artist（Three.js 侧）对齐视觉风格与时序，避免两套 FX 打架
5. **预算控制**：控制仿真时长与缓存体积，预览低精度后终渲高精度

**红线**：禁止随机仿真、禁止缓存不可 seek、禁止与 Three.js FX 风格冲突。
**产出**：`src/blender-fx.json`，每元素含引擎、种子、帧率、缓存路径、确定性标记。

## 八、绑定动画施工规范（L6 · blender-rig-animator）

**核心信条**：绑定是动画的骨架，动画是角色的灵魂。

1. **骨骼绑定**：Rigify 或手工骨骼，约束（IK/FK/Copy Rotation）合理，形变区预留环线
2. **动画曲线**：曲线编辑器细化，缓动自然，避免线性硬动
3. **动作重定向**：重定向到目标骨骼，脚部接地、朝向与单位归一化
4. **回灌兼容**：骨骼命名/朝向/单位与 glTF 规范一致，动画用确定性 seek（mixer.setTime(t+offset)）
5. **规格对齐**：与 rigger-animator（Three.js 侧）对齐骨骼与动画规格

**红线**：禁止胶囊+球角色、禁止无约束乱动、禁止回灌后骨骼错位。
**产出**：`src/blender-rig.json`，每元素含骨骼、约束、形变环线、动画曲线、接地朝向。

## 九、回灌归一规范（blender-exporter）

**核心信条**：深化再好，回灌归一错了就前功尽弃。

1. **三项归一**：导出 glTF/GLB 时做单位/朝向/原点归一（与 asset-pipeline 归一规范一致）
2. **几何压缩**：Draco/meshopt 压缩几何
3. **贴图压缩**：KTX2/Basis 压缩贴图，记录体积对比
4. **贴图打包**：贴图打包进 glb，命名与 scene-manifest 元素 id 对应
5. **许可台账**：CC-BY 署名汇总，NC/ND 拒收
6. **实测解析**：回灌后核对加载路径与文件一致，无死链，实测解析通过

**产出**：`src/blender-export-manifest.json`：

```json
{
  "manifest_version": 1,
  "assets": [
    {
      "id": "E01",
      "gltf": "public/models/blender/refined/guangzhou-tower.refined.glb",
      "unit": "米",
      "orientation": "+Z",
      "origin": "脚底",
      "compress": {"geometry": "Draco", "texture": "KTX2"},
      "textures": ["baseColor", "normal", "ao"],
      "license": "CC0",
      "size_bytes": 0
    }
  ],
  "reingest_ok": true
}
```

**红线**：禁止导出未归一资产、禁止贴图不打包、禁止命名与元素 id 脱节。

## 十、差异台账 `blender-diff.json`

blender-pm 对照交接单与深化产出，产出 `src/blender-diff.json`：

```json
{
  "diffs": [
    {"element": "广州塔", "status": "deepened", "detail": "重拓扑+雕刻完成", "ruling": "accept", "escalated": false},
    {"element": "讲解角色", "status": "reingest", "detail": "绑定回灌成功", "ruling": "accept", "escalated": false},
    {"element": "背景树", "status": "consistent", "detail": "无需深化", "ruling": "n/a", "escalated": false}
  ],
  "verdict": "PASS"
}
```

**status 取值**：`consistent`（无需深化）/ `deepened`（已深化）/ `reingest`（已回灌）/ `missing`（缺失）
**仲裁**：`deepened` 且有未处理偏差 → 必须给 `ruling` 或 `escalated: true`，否则 G-BLENDER 判死。

## 十一、机器闸门 G-BLENDER

`scripts/23-blender-audit.py <项目目录>` 校验：

| 检查 | 标准 |
|---|---|
| handoff 覆盖 | 覆盖 scene-manifest 全部需深化元素，无遗漏 |
| 重拓扑报告 | 四边面占比 ≥85%、UV 无重叠、形变区有环线 |
| 雕刻报告 | 细节清单与烘焙贴图齐全 |
| 着色报告 | 节点树与色彩空间正确 |
| 渲染报告 | 采样/降噪/AO/体积/曝光参数齐全 |
| 仿真报告 | 固定种子、可 seek 复现、确定性标记 |
| 绑定报告 | 骨骼/约束/接地/朝向齐全 |
| 回灌清单 | 单位/朝向/原点归一、Draco/KTX2、贴图、许可齐全 |
| 回灌 glb | 实测存在且非空，无死链 |
| 差异台账 | 无未仲裁深化偏差 |

退出码 0 = PASS，1 = FAIL。FAIL 时 CI 必须 VETO，第 6 步不得签字。

## 十二、降级策略

- **无 Blender**：第 6 步自动降级为 N/A，在 `blender-handoff.json` 标注 `degraded: "no-blender"`，
  跳过 G-BLENDER，不追溯判死；Three.js 侧用原场景继续渲染
- **无 scene-manifest**：老项目无 3D 元素清单，第 6 步自动降级 N/A，不追溯判死
- **部分元素无 Blender 资产**：仅对有 Blender 资产的元素执行深化，缺失元素在 diff 中记 `missing` 并仲裁
