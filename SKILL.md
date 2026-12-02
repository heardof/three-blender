---
name: three-blender
description: 通用「视觉动画」生成器（Three.js 真 3D + Blender 深化 + 动态图形）。覆盖科普/教学动画、数据可视化动画、品牌 MG 动效宣传片、仿真/流程演示动画；支持口播、无口播（音乐节拍驱动）、无缝循环（simcraft code-loop）三种模式；已整合 simcraft 技能包（vendor/simcraft，MIT）：循环渲染/接缝质检/冻结闪烁检测/爆款拆解/录音清理。渲染管线：Three.js 搭建场景 → **Blender 深化细化（拓扑/雕刻/着色/渲染/仿真/绑定）→ 回灌 Three.js** → Puppeteer 无头逐帧 seek 截帧 → ffmpeg h264+aac。内置 12 部门 40 位专家制作团队（制片人/总导演/视效项目经理/故事总监/领域专家/编剧/艺术总监/角色与场景设计/分镜/动画总监/信息设计/Three.js引擎专家/技术动画TD/素材总监/**3D建模总专家(全类目)**/3D模型搜寻/PBR材质搜寻/资产管线/**置景总监/灯光指导/材质着色/特效仿真/摄影指导/转场设计/绑定动画/实时性能**/**Blender交付总监/重拓扑专家/雕刻细节专家/材质着色专家/灯光渲染专家/特效物理仿真专家/绑定动画深化专家/资产回灌导出专家**/**合成调色**/音频总监/剪辑/字幕/渲染交付/总检验）；画面设计与写代码之间由视效项目经理（visual-pm）单通道沟通：设计→工程交接单 handoff-spec.json，实现→设计差异台账 design-code-diff.json；Three.js 场景完成后由 Blender 交付总监（blender-pm）单通道交接：场景→Blender 深化交接单 blender-handoff.json，深化→回灌差异台账 blender-diff.json。每位专家有提示词+任务+验收标准，由 16-team-dispatch.py 生成任务书、独立子代理派发，无一空座；总导演一票否决创意、总检验一票否决放行；用户只在 6 个节点拍板。触发：喊「three-blender」或说「做个视觉动画/3D动画/科普动画/数据动画/MG动效/流程演示动画」。
version: 6.0.0
license: MIT
---

# three-blender · 视觉动画制作团队（Three.js 真 3D + MG）

把任意主题变成一支**真 3D 场景 + 动态图形 + 专业声音 + 音画严格同步**的视觉动画。
不限科普教学：数据可视化动画、品牌 MG 动效、仿真/流程演示同样适用。
**渲染管线：Three.js 搭建场景 → Blender 深化细化 → 回灌 Three.js → Puppeteer 无头 Chromium 逐帧 seek 截帧 → ffmpeg h264+aac。**
**40 人专业团队 / 12 部门**：视效项目经理打通「画面设计 ↔ 写代码」，
置景·灯光·材质·特效·摄影·转场·绑定·性能·管线·合成十个专业岗位全部到岗，
**Blender 深化部**打通「Three.js 场景 ↔ Blender 拓扑/雕刻/着色/渲染/仿真/绑定 ↔ 回灌」。

## 〇、三种工作模式

| 模式 | 时间轴驱动 | 适用 |
|---|---|---|
| **口播模式**（默认） | edge-tts 逐句配音 → ffprobe 实测 → plan.json | 科普/教学/讲解片 |
| **无口播模式** | 音频总监出 beat-map.json 节拍表 → plan.json（lines 为节拍行，display 为画面提示） | MG 动效/品牌片/数据动画/仿真演示 |
| **循环模式**（simcraft） | 页面契约 window.LOOP/render(ms)，render-loop.mjs 抖动抗锯齿+运动模糊 | 生成艺术/无缝循环背景/shader 视觉 |

无口播模式跳过 04-voice 的 TTS，05-plan 用节拍表重建时间轴；BGM 在 07-export 混入。
仿真数据接入：外部仿真/事件流先转成 `src/sim-events.json`（{t, scene, event, value}），
由信息设计专家映射为节拍行与图表元素，再走同一管线（详见 references/HANDOFF-PROTOCOL.md 附录）。

## 一、团队（单一事实源：`config/production-team.json`，40 人 / 12 部门）

| 部门 | 专家（id） | 核心职责 | 步骤 |
|---|---|---|---|
| **制片部** | 制片人 `producer` | 把需求变成可验收的制作需求单（范围/时长/成功标准/返工预算），并兼任制作统筹：排专家任务图、定依赖与并行分组（脚本自动生成，人只确认）。 | 0,1,9 |
|  | 总导演 `director` | 握住全片创意愿景：这个故事为什么值得讲、该怎么讲、每一帧是否服务于它。对创意质量有一票否决。 | 0,1,2,3,5,8,9 |
|  | **视效项目经理 `visual-pm`** | 画面设计与代码实现之间的唯一沟通接口：把设计语言翻译成工程参数（交接单），把实现偏差翻译回设计语言（差异台账），仲裁设计与实现的冲突。设计师不直接改代码… | 3,5,8 |
| **创意部** | 故事总监 `story-supervisor` | 三幕故事骨架、情感曲线、钩子与回扣；兼受众与学习设计：按目标受众定词汇/句长/比喻密度、检查理解点与走神预警。 | 2 |
|  | 领域专家 `domain-expert` | 保证每一个知识点、每一个数字都正确、有出处、口径清楚。 | 2 |
|  | 编剧 `screenwriter` | 在画面文字确认后，把已定稿的画面写成口播：口语、短句、有节奏、与画面逐句对齐。 | 7 |
| **美术部** | 艺术总监 `art-director` | 定义并守住全片视觉风格：风格圣经、色板、字体、材质、色彩脚本、禁忌；兼视觉开发：把「迪士尼水准」量化成对标指标与检查清单（taste-recipe）。 | 3,5 |
|  | 角色与场景设计师 `character-designer` | 统一设计讲解角色与每场场景道具：角色规格（模型来源/标志特征/落地方式）+ 每场 3D 背景/中景/前景/装饰，道具承载信息点。 | 3 |
|  | 分镜师 `storyboard-artist` | 把故事骨架翻译成一格格可拍的镜头：景别、构图、焦点、画面文字、转场、运镜，每格必须说清由什么组成。 | 3 |
|  | 素材总监 `asset-supervisor` | 统筹全片素材：2D 素材亲自找齐实测；3D 模型与 PBR 材质/HDRI 交给 3D素材部两位搜寻专家，汇总审核来源与版权，保证每个素材会被用到。 | 4 |
| **3D素材部** | 3D 模型搜寻专家 `model-scout` | 按 C1-C8 全类目在网络上搜寻真实可用的 GLB/GLTF 资产，超写实优先；只用已验证可下载的源，实测验证、记录许可，全部落地。 | 4 |
|  | PBR 材质与 HDRI 搜寻专家 `texture-scout` | 搜寻现成 PBR 贴图与 HDRI 环境光照（地面/墙面/金属/天空等），让 3D 场景材质真实上档次，避免手调纯色塑料感。 | 4 |
|  | **3D建模总专家 `modeler`** | 覆盖全部 8 大类目的建模总负责人：自然环境与地形植被、载具工业设备、道具静物、生物与奇幻生物、科学可视化、抽象视觉艺术，外加人物与建筑地标。一律先联网… | 3,4,5 |
|  | **资产管线专家 `asset-pipeline`** 🆕 | 把网上下载的各种格式变成引擎能直接吃的规范 GLB：格式转换、压缩、单位与朝向归一、贴图打包、命名与许可台账。 | 4,5 |
| **场景部** | **场景置景总监 `set-dresser`** 🆕 | 把每一场拆成可施工的完整置景清单：从地形到一颗螺丝钉，所有元素逐个写出来，带坐标、尺寸、材质、来源、LOD、接地方式，禁止任何『等/其他/若干』占位。 | 3,5 |
|  | **灯光指导 `lighting-artist`** 🆕 | 决定画面『贵不贵』的第一责任人：真实光照 rig、HDRI 环境光、曝光与阴影、色温与光比、大气与体积光，让场景从塑料玩具变成照片。 | 3,5,8 |
|  | **材质着色专家 `material-artist`** 🆕 | 把真实扫描贴图变成正确的 PBR 材质：通道映射、色彩空间、粗糙度曲线、清漆/绒感/透射/次表面，消灭纯色塑料感。 | 3,5 |
|  | **特效与仿真专家 `fx-artist`** 🆕 | 负责一切会动但没有骨骼的东西：雨雪火花尘埃、烟雾火焰体积、流体、布料软体、拖尾与破碎，全部可 seek 复现。 | 3,5 |
| **动画部** | 动画总监 `animation-director` | P0 过程演示步骤表（每步一句口播/一个节拍）、缓动与焦点规则；兼运镜布局：3D 机位/运镜参数/布局数值/安全区/连续性（camera-plan）。 | 3,5 |
|  | 信息设计专家 `info-designer` | 把数据与关系变成正确的图表/示意图，并有节奏地揭示。 | 3,5 |
|  | **摄影指导 `cinematographer`** 🆕 | 把『镜头推进』写成可执行的摄影方案：焦距、机位路径关键帧、速度曲线、景深与焦点拉动、构图与轴线，逐帧可 seek。 | 3,5,8 |
|  | **转场设计师 `transition-designer`** 🆕 | 每一次场景切换都要有设计：转场类型、动机、时长、缓动、前后 handles、音画 L-cut，杜绝裸切与黑场跳变。 | 3,5,8 |
|  | **绑定与角色动画专家 `rigger-animator`** 🆕 | 让人和动物真的会动且站得住：骨骼复用、动画选段与混合、脚部接地、朝向与单位归一化、群像变异、口型对齐，全部确定性驱动。 | 4,5 |
| **工程部** | 技术动画总监 `technical-director` | 把分镜、角色、环境、动效、图表规格落地为可渲染的 Three.js 代码，并通过全部机器闸门。 | 5 |
|  | Three.js 引擎专家 `three-engineer` | 把分镜与动画规格翻译成可落地的 Three.js 引擎方案：GLTF 管线、PBR 材质与灯光、性能预算、确定性 seek；第5步评审 TD 代码的引擎… | 3,5 |
|  | **实时性能专家 `perf-engineer`** 🆕 | 给全片定死渲染预算并实测：三角面、draw call、纹理内存、实例化与 LOD、单帧耗时与全片渲染时长估算，防止一片渲染几小时。 | 3,5,9 |
| **Blender 深化部** 🆕 | **Blender 交付总监 `blender-pm`** | Three.js ↔ Blender 深化的唯一沟通接口：把 Three.js 场景 glTF 交接成 Blender 深化任务书（blender-handoff.json），把深化产出翻译成回灌验收标准，仲裁深化与设计冲突。 | 6 |
|  | **重拓扑专家 `blender-retopologist`** | 为动画/形变/细分重建干净拓扑：四边面为主、形变环线、UV 归一，消灭三角面乱布线的破面与形变扭曲。 | 6 |
|  | **雕刻细节专家 `blender-sculptor`** | 在高模上雕刻微观细节：纹理/磨损/孔洞/褶皱，消灭塑料感，近景英雄主体达 T1 超写实。 | 6 |
|  | **材质着色专家 `blender-shader-artist`** | 用 Principled 节点树把 PBR 贴图升级为正确材质：次表面/清漆/绒感/透射/体积，通道映射与色彩空间正确。 | 6 |
|  | **灯光渲染专家 `blender-render-artist`** | 用 Cycles/Eevee 渲染深化稿：灯光 rig、采样降噪、AO、体积、曝光，输出可审静帧与回灌定标参数。 | 6 |
|  | **特效物理仿真专家 `blender-fx-sim`** | 用 Blender 物理引擎做确定性仿真：烟雾/流体/布料/软体/粒子，固定种子可 seek 复现，回灌 Three.js。 | 6 |
|  | **绑定动画深化专家 `blender-rig-animator`** | 深化骨骼绑定与动画曲线：约束、形变、动作重定向、脚部接地朝向归一，回灌 Three.js 骨骼不错位。 | 6 |
|  | **资产回灌导出专家 `blender-exporter`** | 把 Blender 深化成果归一导出为 Three.js 可吃的 glb：单位/朝向/原点归一、Draco/KTX2 压缩、贴图打包、许可台账。 | 6 |
| **合成部** | **合成与调色专家 `compositor`** 🆕 | 最后一层质感：后处理栈顺序、辉光/环境光遮蔽/景深/运动模糊、调色与颗粒暗角，让画面从『渲染图』变成『电影帧』。 | 5,8,9 |
| **音频部** | 音频总监 `voice-director` | 统管声音：配音选角/情绪/重音/停顿/多音字 + BGM/SFX Cue 表/混音 -14 LUFS；无口播模式下负责音乐节拍表（beat-map），供… | 7,8 |
| **后期部** | 剪辑师 `editor` | 以实测语音（或节拍表）重建时间轴、节奏/转场/剪辑决策；兼完成片审片：抽帧审全片、音画同步、问题责任归属（finish-report）。 | 8 |
|  | 字幕师 `subtitle-specialist` | 让字幕准确、好读、不抢画面：逐字对应口播、标点正确、每行≤22 字、0 倒挂、字幕带清洁。 | 8 |
| **质检部** | 渲染与交付工程师 `render-engineer` | 稳定、高质量地导出成片，并用机器验证交付物完整、可解码、规格达标。 | 9 |
|  | 总检验专家 `chief-inspector` | 裁判的裁判：每步依据机器闸门 + 独立语义抽查签字或否决，守护全部铁律，直接向用户负责。 | 0,1,2,3,4,5,6,7,8,9 |

**v4.0 合并的 8 个岗位**（职责并入，不是删功能）：制作统筹→制片人；视觉开发→艺术总监；
受众顾问→故事总监；场景道具→角色与场景设计师；运镜布局→动画总监；声音设计→音频总监；
完成片→剪辑师；适龄审片员→总导演。

**v5.0 补回的 10 个关键缺口**（🆕 标记）：v4 把「运镜」并进动画总监、「场景道具」并进角色设计师，
导致置景无人逐元素负责、运镜只写四个字；同时灯光/材质/特效/转场/绑定/性能/管线/合成八个专业岗位
**从来没有过人**——这正是画面「假、塑料、不会动、渲染慢」的根因。v5 全部补齐并各配机器闸门。
其中「运镜布局」从动画总监拆出为独立**摄影指导**，「场景道具」从角色设计师拆出为独立**置景总监**。

**v6.0 新增 Blender 深化部（8 人）**：Three.js 能把场景搭起来，但拓扑、雕刻、着色、Cycles 渲染、
物理仿真、骨骼绑定这些「真 3D 细化」能力在 Three.js 里是弱项。v6 把 Three.js 场景完成后的一步
**交给 Blender 做深度细化，再回灌 Three.js 终渲染**，由 8 位专家各管一环：交付总监（blender-pm）
单通道交接、重拓扑、雕刻、着色、灯光渲染、物理仿真、绑定动画、资产回灌导出，并配 **G-BLENDER**
机器闸门（`23-blender-audit.py`）。用户新增第 4 个拍板点「Blender 深化稿」。

完整提示词与任务见 `references/TEAM-ROSTER.md`（由 `16-team-dispatch.py roster` 生成）。
**施工规范索引**（每份都是可执行细则，不是泛泛而谈）：

| 文档 | 归属专家 | 内容 |
|---|---|---|
| `references/MODELING.md` | modeler | C1–C8 全类目建模矩阵、真实度分级、人物五项数值修正 |
| `references/ASSET-SOURCES.md` | model-scout | 已实测核验的真实资产源与直链模式 |
| `references/SCENE-CONSTRUCTION.md` | set-dresser | 八层置景分解、每元素 12 字段、密度/遮挡/留白量化 |
| `references/CAMERA-MOTION.md` | cinematographer | 推进三段式、关键帧表、缓动库、焦距换算、景深与轴线 |
| `references/TRANSITIONS.md` | transition-designer | 12 类转场实现方案与参数、防闪烁红线 |
| `references/LIGHTING-LOOKDEV.md` | lighting/material/compositor | 三点光+IBL、阴影参数、PBR 通道、后处理栈顺序 |
| `references/FX-SIMULATION.md` | fx-artist | 粒子/体积/流体/布料/软体的确定性实现 |
| `references/BLENDER-REFINEMENT.md` | blender 深化部 | Three.js→Blender 深化交接、L1–L6 深化等级、拓扑/雕刻/着色/渲染/仿真/绑定施工规范、回灌归一 |

## 二、★ 视效项目经理协议（设计 ↔ 代码的单通道沟通）

**痛点**：设计师说「塔要更通透」，TD 听不懂；TD 说「面数超预算」，设计师听不懂。
**解法**：所有跨域沟通必须经 `visual-pm` 翻译并落盘，禁止口头传话、禁止越界直改。

1. **第3步末 · 交接单** `src/handoff-spec.json`：visual-pm 把 style-bible/storyboard/animation-spec/camera-plan
   翻译成逐元素工程参数：Mesh 名/几何/坐标/尺寸/色值 HEX/材质参数/缓动/时长/焦点句 index，
   每项附一句「设计意图」人话备注。**TD 只认交接单，不认口头描述。**
2. **第5步 · 差异台账** `src/design-code-diff.json`：visual-pm 对照交接单与实际 scenes.mjs，
   逐项标 一致/偏差/缺失；偏差给两个选项（改代码回归设计 / 改设计接受实现）并仲裁；
   创意级冲突升级 director，合规级问题升级 chief-inspector。
3. **双向翻译纪律**：设计师的修改意见 → visual-pm 转成工程参数 → TD；
   TD 的实现困难 → visual-pm 转成设计影响（哪个元素/什么观感损失）→ 设计师。
4. **分权**：visual-pm 不做创意判断（导演的权）、不签闸门（CI 的权），只翻译、对齐、仲裁。
5. 详细格式与仿真数据接入见 `references/HANDOFF-PROTOCOL.md`。

## 二b、★ Blender 深化协议（Three.js 场景 ↔ Blender 细化 ↔ 回灌）

**痛点**：Three.js 能把场景搭起来，但拓扑、雕刻、着色、Cycles 渲染、物理仿真、骨骼绑定这些
真 3D 细化能力弱；若让 TD 硬在 Three.js 里做，画面必然「假、塑料、不会动、渲染慢」。
**解法**：Three.js 场景完成后，由 `blender-pm` 单通道把场景交接给 Blender 深化，深化后回灌 Three.js，
所有跨域沟通必须经 `blender-pm` 翻译并落盘，禁止口头传话、禁止越界直改。

1. **第5步末 · Blender 深化交接单** `src/blender-handoff.json`：blender-pm 从 scenes.mjs /
   scene-manifest / handoff-spec 提取需深化的 3D 元素，每元素写明 glTF 来源、深化等级
   （**L1 重拓扑 / L2 雕刻 / L3 着色 / L4 渲染 / L5 仿真 / L6 绑定**）、目标维度、回灌要求。
   **Blender 部只认交接单，不认口头描述。**
2. **第6步 · Blender 深化差异台账** `src/blender-diff.json`：blender-pm 对照交接单与深化产出，
   逐项标 一致/深化/回灌/缺失；深化偏差给仲裁结论；工程级偏差 blender-pm 仲裁，
   创意级升级 director，合规级升级 chief-inspector。
3. **回灌归一**：深化后的 glb 由 `blender-exporter` 做单位/朝向/原点归一 + Draco/KTX2 压缩 +
   贴图打包，落盘 `public/models/blender/refined/`，命名对应 scene-manifest 元素 id。
4. **分权**：blender-pm 不做拓扑/雕刻/着色等专业判断（各专家的权）、不签闸门（CI 的权），
   只翻译、分派、对齐、仲裁。
5. 详细施工规范与 L1–L6 深化等级见 `references/BLENDER-REFINEMENT.md`。

## 三、专家调度协议（强制）

1. **主线程只扮演制片人**：调度、汇总、向用户汇报；不替专家做专业判断，禁止一人分饰多角。
2. **每位专家用独立子代理执行**，任务书由脚本生成：
   ```bash
   python scripts/16-team-dispatch.py step 3            # 第3步任务书 + 并行分组
   python scripts/16-team-dispatch.py brief visual-pm   # 单个专家完整任务书
   mkdir -p src/team-briefs && python scripts/16-team-dispatch.py brief <id> --max-chars 2500 > src/team-briefs/<id>.md
   ```
   子代理 prompt 只需：你是 three-blender 团队专家，工作目录 `<项目目录>`，先读 `src/team-briefs/<id>.md`，
   按任务逐项完成、按格式写文件、写 `src/team-reports/<id>.json` 报告，返回 ≤200 字摘要。
3. **按并行分组派发**；`director` 与 `chief-inspector` 固定最后一组。
4. **无一空座**：某步任一 active 专家缺报告 → CI 不得签字。
5. **分权**：导演管「好不好」，CI 管「过不过」，不得同一子代理兼任。
6. **实事求是**：输入缺失/素材找不到 → 报告写 BLOCKED，禁止编造。

## 四、铁律：分镜写了 ≠ 代码实现了

- **G-ASSET-USE**：素材引用率 100%（`12-asset-usage-audit.py`，含 .glb/.gltf/.hdr）
- **G-ELEM-LAND**：每场元素落地率 ≥80%（`11-landing-audit.py`，解析 scenes.mjs）
- **G-TRANS**：场景边界淡入淡出（main.mjs applyFade）、camera 运镜被消费，禁止裸切
- **G-ALIGN**：导出前 landing-report 全绿 + audit-truth 通过（`13-audit-truth.py`）
- **G-CLOCK**：步骤由当前口播句/节拍 `ctx.step` 驱动，禁止 `Math.floor(ctx.lp*N)`；
  禁止 Date.now()/performance.now()/requestAnimationFrame——一切由 seek(frame) 确定性驱动（`14-clock-audit.py`）
- **G-HANDOFF**：第5步签字前 design-code-diff.json 必须无未仲裁偏差（visual-pm 负责，CI 复核）
- **G-BLENDER** 🆕：第6步签字前 blender-diff.json 必须无未仲裁深化偏差、回灌清单归一齐全（blender-pm 负责，CI 复核，`23-blender-audit.py`）

**v5.0 新增四道闸门**（老项目无 scene-manifest 时自动降级 N/A，不追溯判死）：

| 闸门 | 脚本 | 卡什么 |
|---|---|---|
| **G-REAL** | `19-asset-realism.py <项目目录>` | 解析 GLB 实测面数/贴图分辨率/PBR/动画；英雄主体不得用低模或来源不明资产冒充写实 |
| **G-SCENE** | `20-scene-audit.py <项目目录>` | 八层 L0–L7 齐全、每元素 12 字段、零占位词、密度/留白量化、落地率 ≥90% |
| **G-TRANSITION** | `21-transition-audit.py <项目目录>` | 场景边界覆盖率 100%、动机/时长/handles 齐全、类型 ≥3 种、闪白 ≤1.6× |
| **G-LOOKDEV** | `22-lookdev-audit.py <项目目录>` | 三点光+IBL+阴影参数、雾 far > 最远主体距离、色彩空间/uv2、后处理顺序与确定性 grain |

**v6.0 新增 Blender 深化闸门**：

| 闸门 | 脚本 | 卡什么 |
|---|---|---|
| **G-BLENDER** | `23-blender-audit.py <项目目录>` | handoff 覆盖、各专家报告字段、回灌清单归一（单位/朝向/原点/Draco/KTX2/贴图/许可）、回灌 glb 实测存在、blender-diff 无未仲裁偏差 |

## 五、讲解焦点铁律（讲到哪高亮哪）

- `FOCUS_MAP[全局句/节拍index] = Mesh.name`，确定、可 seek
- 焦点：scale ×1.08 + emissive 提亮；非焦点：opacity ×0.42、动画冻结
- main.mjs 每帧先复位材质/缩放基线，再 update，再施加焦点与转场（防逐帧累加）
- 详见 `references/FOCUS-DIRECTING.md`

## 六、画面优先规则（顺序不可颠倒）

1. 先出 3D 画面静态稿（单帧验证 `node render.mjs --start=N --end=N+1`）
2. 提取所有画面文字 → `screen-text.json`
3. **停下给用户过目**（数据/文案）
4. 按意见改画面
5. 然后才写口播（或节拍表）、配音、字幕
6. 绑定时间轴（plan.json）

## 七、第 0 步：项目隔离

`python scripts/00-init.py <主题名> [--audience <受众>] [--duration <秒>] [--title <片名>]`
- 建 `videos/<时间戳-主题名>/`，物化 index.html / render.mjs / src/main.mjs / src/scenes.mjs / package.json
- 首次 `npm install`（three + puppeteer）；每视频独立目录零共享

## 八、0-9 步工作流

| 步骤 | 到岗专家（并行组顺序） | 产出 | 用户拍板 |
|---|---|---|---|
| **0 需求** | producer（含统筹）→ director → CI | production-brief / pipeline-plan / creative-vision | — |
| **1 定主题** | producer → director → CI | 需求单定稿（含模式选择：口播/无口播） | **① 主题** |
| **2 内容** | story-supervisor（含受众）→ domain-expert → director → CI | story-spine / outline / evidence-ledger / learning-design | **② 内容大纲** |
| **3 分镜与视觉** | art-director → character-designer → storyboard-artist → **set-dresser 置景清单** → (**lighting-artist** ∥ **material-artist** ∥ **cinematographer** ∥ **transition-designer** ∥ **fx-artist** ∥ animation-director ∥ info-designer ∥ three-engineer ∥ **perf-engineer** ∥ modeler) → **visual-pm 交接单** → director → CI | style-bible / storyboard / **scene-manifest** / **light-plan** / **material-spec** / **camera-plan** / **transition-plan** / **fx-spec** / **perf-budget** / geometry-spec / engine-spec / **handoff-spec** | — |
| **4 素材** | (model-scout ∥ texture-scout ∥ modeler 选型) → **asset-pipeline 归一压缩** ∥ **rigger-animator 骨骼体检** → asset-supervisor → CI | model-review / texture-review / **asset-manifest** / **rig-audit** / credits / asset-review + public/ | — |
| **5 画面与文字** | three-engineer 评审 → technical-director 实现 → (**set-dresser** ∥ **lighting-artist** ∥ **material-artist** ∥ **cinematographer** ∥ **transition-designer** ∥ **rigger-animator** ∥ **fx-artist** ∥ **perf-engineer** ∥ **compositor** 逐项核对) → **visual-pm 差异仲裁** → (art-director ∥ animation-director ∥ info-designer) 审 → director → CI | main.mjs / scenes.mjs / **post-stack** / **design-code-diff** / landing-report / screen-text | **③ 关键帧 ④ 画面文字** |
| **6 Blender 深化** | **blender-pm 交接单** → (**blender-retopologist** ∥ **blender-sculptor** ∥ **blender-shader-artist**) → (**blender-render-artist** ∥ **blender-fx-sim** ∥ **blender-rig-animator**) → **blender-exporter 回灌归一** → **blender-pm 差异台账** → director → CI | **blender-handoff** / retopology / sculpt / shaders / render / fx / rig / **blender-export-manifest** / **blender-diff** / refined glb | **④b Blender 深化稿** |
| **7 声音** | screenwriter（口播模式）→ voice-director（含声音设计/节拍表）→ director → CI | voice-lines / casting / narration-full.mp3 或 beat-map / sound-plan | — |
| **8 剪辑字幕** | (editor ∥ subtitle-specialist ∥ voice-director 混音 ∥ **compositor 调色** ∥ **cinematographer 连续性** ∥ **transition-designer 切点**) → visual-pm 复核 → director → CI | plan / edit-decision-list / subtitles / **grade-spec** / finish-report | — |
| **9 导出交付** | **perf-engineer 并行方案** → render-engineer → **compositor 终检** → director 试片 → producer → CI | out/final.mp4 / render-report / audience-test / inspection-log | **⑤ 成片** |

返工：单步≤3 轮、全局≤9 轮，超限升级用户。

## 九、素材铁律

- **真实资产优先，超写实分级**（model-scout + modeler）：英雄主体与近景必须 **T1 超写实**
  （Poly Haven 522 个真实光扫描 / Khronos 影视级 PBR / three.js 官方高模，均已实测可下载）；
  **T2 低模只许进远景群像**；T3 程序化仅用于数学曲面、数据可视化、抽象图形或书面兜底。
  禁止一上来程序化生成，禁止用低模冒充写实。已验证源与直链模式见 `references/ASSET-SOURCES.md`。
- **真实材质**（texture-scout）：ambientCG/Poly Haven CC0 PBR 三件套（1k–2k）+ HDRI。
- 许可红线：CC0 直接用；CC-BY 署名进 credits.json；NC/ND 拒收。
- 每场 ≥3 类视觉元素；数据场景必须配图表。

## 九c、全类目建模与超写实铁律（v5.0.0）

`modeler` 升级为**3D建模总专家**，覆盖 C1–C8 八大类目，每类都必须有覆盖策略、不许留空：

| 类目 | 内容 | 首选真实源 |
|---|---|---|
| C1 | 自然环境·地形植被 | Poly Haven nature 110 / plants 57 / rocks 37 |
| C2 | 载具·工业·设备 | three.js `ferrari.glb`、Khronos `ToyCar`、NASA 航天器、Poly Haven industrial 98 |
| C3 | 道具·静物 | Poly Haven props 176 / furniture 85、Khronos `DamagedHelmet`/`SheenChair` |
| C4 | 生物·奇幻生物 | three.js `Horse`/`Flamingo`、Khronos `Fox`（带动画）；gobkit 昆虫恐龙（仅远景） |
| C5 | 科学可视化 | NIH 3D 医学模型、真实结构数据；网络图/图表/数学曲面为 T3 正当用途 |
| C6 | 抽象视觉艺术 | T3 程序化正当用途，必须确定性 |
| C7 | 人物 | 必须有脸有衣有骨骼动画，**禁止胶囊+球** |
| C8 | 建筑地标 | Khronos `Sponza`、three.js `LittlestTokyo`；自建须按真实结构+裙楼接地 |

**人物五项数值修正**（漏一个画面就废）：单位归一化 `1.72/bbox高` → 脚底落地 `y -= bbox.min.y`
→ 朝向默认 **+Z 不要再加 PI** → 站立场景用 `Walk`/`Special`（部分 Idle 是卧姿）→ `mixer.setTime(t+offset)`。

**场景级三条**：雾 `far` > 最远主体距离；群像用 InstancedMesh 接触阴影；留白率 ≥0.25 防「玩偶堆」。

## 九d、置景·运镜·转场施工铁律（v5.0.0）

**置景（set-dresser）**：每场按 **L0 地形 / L1 英雄主体 / L2 中景 / L3 远景 / L4 道具 /
L5 生活痕迹 / L6 大气 / L7 比例参照** 八层分解，一层不能空。每元素写满 12 字段
（id/名称/层级/来源/坐标/旋转/缩放/bbox/材质/LOD/接地/入出画）。
**禁止「等/其他/若干/一些」**，数量必须写死。L5 生活痕迹是超写实分水岭——真实世界没有一尘不染的物体。

**运镜（cinematographer）**：禁止只写「镜头推进」四个字。必须给
**推进三段式**（建立→接近→沉浸）+ **关键帧表** `[{t,pos,lookAt,fov,focus}]` + 缓动函数名
+ 速度上限（≤25% 画宽/秒）+ 景深与焦点拉动 + 构图与 180° 轴线。
相机高度从俯瞰降到 **1.78m 人眼高度**，观众才会从「看模型」变成「在现场」。

**转场（transition-designer）**：每个场景边界一条记录，含**类型/动机/时长/缓动/handles/音画关系/实现参数**。
12 类转场库（匹配剪辑·甩镜·穿越遮挡物·形变·闪白·换焦·粒子消散·缩放穿入·虹膜·速度重映射等），
全片 ≥3 种。**写不出动机的转场就删掉**；闪白峰值 ≤1.6×，否则触发 G-MOTION 闪烁失败。

**灯光材质合成**：三点光 + HDRI IBL + 阴影参数（bias/normalBias）+ 实用光源既发光也照明；
PBR 色彩空间（baseColor=sRGB，其余线性，aoMap 需 uv2）；后处理栈
`Render → GTAO → Bloom → DOF → MotionBlur → Grade → Grain → AA → OutputPass`，顺序不可乱。

详见 `references/SCENE-CONSTRUCTION.md`、`CAMERA-MOTION.md`、`TRANSITIONS.md`、`LIGHTING-LOOKDEV.md`。

## 九b、simcraft 整合（v4.1.0）

完整 vendored 技能包在 `vendor/simcraft/`（24 技能，MIT），同时安装为独立技能 `simcraft`。
- **循环渲染**：`node scripts/render-loop.mjs <page.html> out/loop.mp4 [--preview] [--gif]`（puppeteer 移植版，接缝帧自动落盘）
- **G-LOOP**（循环模式）：`python3 scripts/17-loop-check.py out/loop.mp4` 接缝/冻结/闪烁三检
- **G-MOTION**（所有成片）：`python3 scripts/18-motion-audit.py out/final.mp4` >0.5s 冻结判死 + 闪烁热力图
- art-director 用 reverse-engineer-video 拆解对标片；voice-director 用 clean-audio 清理真人录音
- 详见 `references/SIMCRAFT.md`

## 十、总检验（一票否决）

`scripts/15-chief-inspector.py all|check <n>|sign <n> PASS "备注"`
- 每步 6+ 项检查（机器 + 语义抽查≥3 样本）；先核对 team-reports 齐备
- 机器闸门 FAIL → 必须 VETO；G-HANDOFF 复核差异台账；G-BLENDER 复核 Blender 深化回灌；第9步 G-MOTION 必过、循环模式加 G-LOOP
- v5 项目（存在 scene-manifest.json）追加 G-REAL / G-SCENE / G-TRANSITION / G-LOOKDEV 四闸门；
  v6 项目（存在 blender-export-manifest.json）追加 G-BLENDER 闸门；老项目自动降级 N/A，不追溯判死
- 签字链 SHA256；字幕带清洁（带内无其他文字，间距≥40px）

## 十一、一键编排

- `scripts/run.py all|check|team`；`16-team-dispatch.py list|step|brief|board|verify|roster`
- 新增审计：`19-asset-realism.py` / `20-scene-audit.py` / `21-transition-audit.py` / `22-lookdev-audit.py` / `23-blender-audit.py`（均传项目目录）
- `09-review-log.py` 导演日志；`10-package.py` 打包/回滚
- 导出 `python scripts/07-export.py`（内部 node render.mjs，SwiftShader 软渲染无需显卡）

## 依赖

- Node 20+：项目内 npm install（three ^0.170、puppeteer ^23）
- Python 3.9+：edge-tts imageio-ffmpeg pymupdf pillow；系统 ffmpeg
- **Blender 4.x**（可选但强烈推荐）：第6步 Blender 深化需要；无 Blender 时该步自动降级为 N/A 并在 blender-handoff.json 标注，不追溯判死
- 无需 API key；专家执行依赖编排层可派发子代理

完整引导 `references/GUIDE.md`；设计↔代码协议 `references/HANDOFF-PROTOCOL.md`；名册 `references/TEAM-ROSTER.md`。