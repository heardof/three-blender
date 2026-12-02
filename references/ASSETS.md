# 素材采购规则（审美闸门）

## ★ 素材收集专家团（爸爸定制）

素材**不是随便下载**，而是由**素材收集专家团**执行：
1. **输入**：内容专家团的口播 + 分镜专家团每场景的元素清单（背景/主体图形/图标/音效/纹理）
2. **寻找**：按清单逐场找最贴切的素材，实测亮度/色相/宽高比/主题相关性
3. **审核**：审美专家团审核 → **总导演再次审核**（最终把关）→ 驳回则重新找
4. **元素丰富度硬要求**：每个场景至少 3 类视觉元素（背景 + 主体图形 + 强调标注），数据场景必须配图表元素，**不能只有文字**

## ★ 素材优先规则（爸爸定制：凡能用素材表达的一律用素材）

**禁止把语义直接用文字写在画面上；能用素材表达的必须用素材。**

| 要表达的意思 | ❌ 错误做法 | ✅ 正确做法 |
|---|---|---|
| 凌晨两点半 | 画面写"02:30"文字 | 深夜机房/夜景/时钟**素材图片** |
| 危险/攻击 | 画面写"ATTACK" | 警示可视化/代码/网络**素材** |
| 警报响起 | 写"CRITICAL" | 红色警示灯/警报界面**素材** |
| 数据增长 | 纯数字标签 | 真实图表**素材**或动态图表组件 |

**只有字幕条（口播转来）和数据数值本身允许用文字。** 其他语义文字化 → 审美专家团驳回。

## ★ 3D 动画人物素材规则（爸爸定制）

**讲解人物/主角必须使用网络上的 3D 动画人物素材，禁止手画 SVG 简笔画角色。**

- 搜索关键词：`3d character render`、`3d avatar cartoon`、`3d illustration person`
- 来源：Pexels / Unsplash（免费商用）、Pixabay（注意防盗链）
- 要求：透明背景 PNG 优先；多角度/多表情更好
- 每个讲解角色至少 1 张 3D 人物素材；总导演审核角色是否真实好看
- **只有找不到可用 3D 素材时才允许程序化绘制**，且必须在审核记录注明原因

## 可直链下载的专业素材站（已实测）

| 类型 | 站点 | CDN 直链格式 | 授权 |
|---|---|---|---|
| 背景图 | Pexels | `https://images.pexels.com/photos/<ID>/pexels-photo-<ID>.jpeg?w=1920` | Pexels License 免费商用 |
| 背景图 | Unsplash | `https://images.unsplash.com/photo-<ID>?w=1920&q=80` | Unsplash License 免费商用 |
| 音效 | Mixkit | `https://assets.mixkit.co/active_storage/sfx/<ID>/<ID>-preview.mp3` | Mixkit Free License |
| 图标 | Tabler | `https://cdn.jsdelivr.net/npm/@tabler/icons@3.17.0/icons/outline/<name>.svg` | MIT |

## ★ 素材多元化规则（爸爸定制：不要只在一个网站找）

**每个场景至少跨 2 个不同素材站寻找候选，全片素材至少覆盖 3 个不同站点。**
只从单一站点取材 → 素材收集专家团驳回。

### 站点矩阵（按元素类型选源）

| 元素类型 | 候选站点 | 备注 |
|---|---|---|
| 背景图 | Pexels / Unsplash / Pixabay | 三站都要看，Pixabay 先测防盗链 |
| 3D角色 | Pexels(3D render) / Unsplash(3D illustration) / Pixabay(3D avatar) | 必须多站比选 |
| 音效 | Mixkit / Pixabay Audio | 混用 |
| 图标 | Tabler(jsDelivr) / Lucide(jsDelivr) | 风格统一前提下混用 |
| 插画/纹理 | Pexels / Unsplash / Pixabay | 按主题挑 |

### 直链补充

```
# Lucide 图标（Tabler 之外的第二图标源）
https://cdn.jsdelivr.net/npm/lucide-static@latest/icons/<name>.svg
# Pixabay 音频（Mixkit 之外）
https://cdn.pixabay.com/download/audio/<path>.mp3
```

每个素材在 `asset-review.json` 记录来源站点，总检验专家检查站点覆盖数。

## 排除清单

- **Pixabay CDN**：`cdn.pixabay.com` 实测 403 防盗链
- **Freesound**：单条下载需登录
- **Cloudflare 防护站**：按配置 `noCloudflareUrls: true` 时用 `curl -sI` 检查 `Server: cloudflare`，发现就换源

## 下载后必做：实测三指标

用 Python + PIL 检查每张图：
```python
from PIL import Image
im = Image.open(f).convert('RGB')
print(im.size)   # 宽高比必须 >1（横图），竖图会被 objectFit:cover 裁掉大部分
avg = ...        # 平均亮度：<60 理想（深蓝科技风），>110 淘汰（白字看不清）
hue = ...        # 色相：冷蓝(200-260)优先，紫(>247)偏色淘汰
```

## 审美专家审查要点

1. 素材是否与主题强相关（不是泛科技图凑数）
2. 明暗/色调是否适合白字叠加
3. 有无竖图当横图、亮图压不住、偏色
4. 驳回项给具体替换 URL

## 本地化

所有素材下到 `public/backgrounds/`、`public/audio/`、`public/icons/`。**动画运行零外网依赖**。

## ★ 3D 资产专章（3D素材部：model-scout / texture-scout 专职）

**信条：现成资产优先，绝不重复造轮子。** 城市/建筑群/车辆/角色/道具这类复杂元素，
必须先跨站搜寻现成 GLB/GLTF，程序化生成只是最后兜底，且要书面说明搜过哪些站、为何不合格。

### 3D 模型站点清单（model-scout，按优先级）

| 站点 | 特点 | 许可 |
|---|---|---|
| Poly Pizza | 低多边形模型库，搜索方便，GLB 直下 | CC0 / CC-BY |
| Kenney.nl | 高质量主题资产包（城市/太空/载具等） | CC0 |
| Quaternius | 风格化主题包（角色/建筑/自然） | CC0 |
| Sketchfab | 海量模型，筛选 Downloadable + CC 许可 | CC0 / CC-BY（NC/ND 拒收） |
| Fab / CGTrader 免费区 | 商业级免费资产 | 逐条核对许可 |
| Smithsonian 3D | 文物/标本扫描模型 | CC0 |
| NASA 3D Resources | 航天器/星球模型 | 公有领域 |

检索关键词用英文：`low poly city`、`buildings pack`、`cartoon car`、`robot character`…
每条需求至少跨 2 站；下载后实测：可解析、三角面数、贴图内嵌、尺寸归一，写入 `model-review.json`。

### PBR 贴图与 HDRI 站点清单（texture-scout）

| 站点 | 内容 | 许可 |
|---|---|---|
| ambientCG | PBR 三件套（color/normal/roughness） | CC0 |
| Poly Haven | PBR 贴图 + HDRI 环境光照 | CC0 |
| TextureCan / 3D Textures | 补充材质 | 逐条核对 |

分辨率 1k–2k（软渲染性能预算）；HDRI 用于 `scene.environment`，标注推荐曝光。

### 许可红线

- CC0：直接用；CC-BY：必须在 `src/credits.json` 署名并在成片尾帧致谢
- NC（非商用）/ ND（禁止演绎）：一律拒收
- 不复制受版权保护的具体角色形象，只借鉴「类型」

### 与引擎专家的协作

`three-engineer` 在第 3 步产出 `engine-spec.json`，其中 `model_requests` 列出每场需要现成模型的
元素与关键词；两位搜寻专家在第 4 步按此清单并行检索，素材总监汇总复核后交 TD 用 GLTFLoader 落地。
