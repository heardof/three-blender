# 真实资产源目录（已实测核验）

核验时间：2026-12-01 ｜ 核验方式：HTTP 状态码 + 实际下载字节数 + glTF 头解析
**纪律：URL 必须来自站点 API 返回或实测 200，禁止自行拼接猜测路径。**

---

## 一、真实度分级（决定用在哪）

| 级别 | 定义 | 允许用途 | 禁止用途 |
|---|---|---|---|
| **T1 超写实** | 真实摄影测量扫描 / 影视级 PBR，贴图 ≥2k | 英雄主体、近景、特写 | — |
| **T2 风格化** | 低模卡通，贴图烘焙，2k–5k 面 | 远景群像、批量替身、风格化片 | **近景冒充写实** |
| **T3 程序化** | 代码生成几何 | 数学曲面、数据可视化、抽象图形、搜不到时的兜底 | 冒充真实扫描资产 |

---

## 二、T1 超写实源（全部实测 200）

### 2.1 Poly Haven —— 主力，真实摄影测量扫描

- 清单 API：`https://api.polyhaven.com/assets?t=models` → **522 个模型，CC0**
- 直链 API：`https://api.polyhaven.com/files/<asset_id>` → `gltf.<1k|2k|4k|8k>.gltf.url`
- 贴图清单：`https://api.polyhaven.com/assets?t=textures`
- HDRI 清单：`https://api.polyhaven.com/assets?t=hdris`
- 实测：`potted_plant_01` 1k gltf 下载成功（7969 B + 贴图 include 列表）

类目分布（实测统计）：

| 类目 | 数量 | 示例 asset_id |
|---|---|---|
| props 道具 | 176 | `Camera_01`、`CashRegister_01` |
| nature 自然 | 110 | `coastal_cliff_01`、`coast_line_01`、`boulder_01` |
| industrial 工业 | 98 | `Barrel_01`、`bench_vice_01`、`adjustable_wrench` |
| furniture 家具 | 85 | `ArmChair_01`、`ClassicNightstand_01` |
| plants 植物 | 57 | `anthurium_botany_01`、`calathea_orbifolia_01` |
| rocks 岩石 | 37 | `coast_rocks_01`…`05` |
| electronics 电子 | 32 | — |
| containers 容器 | 68 | — |

> **注意**：Poly Haven 是 `.gltf + .bin + textures/` 分离式，必须把 `include` 里的文件一起下载，
> 或交 `asset-pipeline` 打包成单文件 GLB。

### 2.2 Khronos glTF-Sample-Assets —— 影视级 PBR 参考

直链模式（实测 200）：
```
https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/<Name>/glTF-Binary/<Name>.glb
```

| 模型 | 实测大小 | 类目 |
|---|---|---|
| `DamagedHelmet` | 200 OK | C3 道具（PBR 标杆） |
| `ToyCar` | 5,422,412 B | C2 载具（车漆清漆） |
| `SheenChair` | 4,125,648 B | C3 家具（绒感 sheen） |
| `Fox` | 162,852 B | C4 动物（**带动画**） |
| `Sponza` | 167,176 B (gltf) | C8 建筑（经典测试场景） |

其他可用：`Avocado`、`Corset`、`Lantern`、`MandarinOrange`、`IridescenceAbalone`、
`MosquitoInAmber`、`DragonAttenuation`、`PotOfCoals`、`Skull`、`BrainStem`（动画）。
完整清单：`.../main/Models/Models.md`

### 2.3 three.js 官方示例模型 —— 高完成度现成资产

直链模式（实测 200）：
```
https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/<file>
```

| 文件 | 实测大小 | 说明 |
|---|---|---|
| `ferrari.glb` | 1,681,572 B | **真实跑车**，完整 PBR 车漆/玻璃/轮毂 |
| `LittlestTokyo.glb` | 4,133,072 B | **真实东京街区 diorama**，带漫游动画 |
| `Horse.glb` | 181,808 B | 马，带奔跑动画 |
| `RobotExpressive/RobotExpressive.glb` | 463,988 B | 机器人，多段表情动画 |

同目录还有 `Flamingo.glb`、`Parrot.glb`、`Stork.glb`（飞行动画）、`Soldier.glb`（人物，戴面罩）。

---

## 三、T2 风格化源（批量群像）

### gobkit —— CC0，含完整面部贴图

- 清单 API：`https://gobkit.com/api/free` → `glbs[]` **445 个 URL，CC0，无需登录**
- 实测人物：14 款城市市民，2.1k–3.7k 面，贴图含大眼/嘴/鼻完整五官
- 覆盖：`human001`–`human027`（216 个人物）、`animal*`（约 110）、`insect001/002`（60）、`birds`、`dino`、`minion`
- 人物原始高度仅 **0.133–0.176 单位**，必须归一化（见 MODELING.md）

**选片纪律**：人群场景选**纯市民**（`OfficeWorker`/`Student`/`Cashier`/`OfficeLady`/`Schoolboy`/`Schoolgirl`），
避开职业道具型（`BlueCampaignManager` 举牌、`HotDogVendor` 拿喇叭），否则几十人同屏像举牌游行。

> 实测注意：该站偶发 503 限流，需退避重试；已下载文件建议缓存到 `videos/model-cache/`。

其他 T2：Kenney.nl（CC0 资产包）、Quaternius（CC0 主题包）。
Poly Pizza API 需 key（实测 401），不可匿名批量拉取。

---

## 四、科学与航天源

| 源 | 地址 | 状态 |
|---|---|---|
| NASA 3D Resources | `github.com/nasa/NASA-3D-Resources` | 仓库存在，**免费无版权**；含 Apollo Lunar Module、1999 RQ36 小行星、70-meter Dish、Astronaut 等真实航天器 |
| NASA 官方浏览站 | `nasa3d.arc.nasa.gov` | 人工浏览取直链 |
| NIH 3D | `3d.nih.gov` | 实测 200，医学/解剖模型 |
| RCSB PDB | `files.rcsb.org/download/<id>.pdb` | 本环境实测 503，需换网络环境 |

> **诚实标注**：本环境 GitHub API 返回 403（限流），无法批量列出 NASA 仓库文件树；
> `raw.githubusercontent.com` 可正常下载。使用 NASA 资产时**必须逐个确认直链**，
> 不要凭目录名拼接 `.glb` 路径。

---

## 五、材质与 HDRI

| 源 | API | 状态 |
|---|---|---|
| ambientCG | `https://ambientcg.com/api/v2/full_json?type=Material&limit=N` | 实测 200，CC0 PBR |
| Poly Haven 贴图 | `https://api.polyhaven.com/assets?t=textures` | 实测 200，CC0 |
| Poly Haven HDRI | `https://api.polyhaven.com/assets?t=hdris` | 实测 200，CC0 |

分辨率纪律：英雄 2k、中景 1k、远景 512；HDRI 1k–2k（软渲染预算）。

---

## 六、许可红线

- **CC0**：直接用，无需署名（仍建议记台账）。
- **CC-BY**：必须进 `credits.json` 并在成片署名。
- **NC（非商业）/ ND（禁演绎）**：一律拒收。
- 每个资产记录：来源站 / 作者 / 许可 / 原始 URL / 下载时间 / 是否需署名。
