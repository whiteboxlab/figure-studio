<p align="center">
  <img src="docs/assets/logo.svg" width="80" height="80" alt="Figure Studio logo" />
</p>

<h1 align="center">Figure Studio</h1>

<p align="center">
  <strong>给 AI Coding Agent 用的出版级画图 Skill：论文主图、系统架构图、实验数据图、源码逆向出图</strong><br/>
  Four-mode diagram &amp; illustration skill for AI coding agents: editable SVG, 3D hybrid figures, Matplotlib data plots, and source-to-diagram extraction with strict XML &amp; Chromium DOM auditing.
</p>

<p align="center">
  <a href="README.en.md">English README</a> |
  <a href="#快速安装">快速安装</a> |
  <a href="#实图效果">实图效果</a> |
  <a href="#裸画-vs-figure-studio">效果对比</a> |
  <a href="#四种模式">四种模式</a> |
  <a href="#工具链与自检">工具链与自检</a>
</p>

---

## 快速安装

> **直接让 AI 帮你装（推荐）**：把 [docs/ai-install.md](docs/ai-install.md) 或 `whiteboxlab/figure-studio` 发给 **Claude Code / Codex / Antigravity / Cursor / WorkBuddy**，说一句「帮我安装并验证 figure-studio Skill」即可。

手动安装就是复制核心目录到全局 Skills 路径，不需要 `npm install`，也不需要装本地大模型：

```powershell
# Windows (PowerShell)
git clone https://github.com/whiteboxlab/figure-studio.git "$env:TEMP\figure-studio"
$dst = "$env:USERPROFILE\.agents\skills\figure-studio"   # Claude Code 改用 .claude\skills\figure-studio
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Copy-Item "$env:TEMP\figure-studio\SKILL.md","$env:TEMP\figure-studio\LICENSE","$env:TEMP\figure-studio\data","$env:TEMP\figure-studio\references","$env:TEMP\figure-studio\scripts" $dst -Recurse -Force
```

```bash
# macOS / Linux
git clone https://github.com/whiteboxlab/figure-studio.git /tmp/figure-studio
mkdir -p ~/.agents/skills/figure-studio   # Claude Code: ~/.claude/skills/figure-studio
cp -r /tmp/figure-studio/{SKILL.md,LICENSE,data,references,scripts} ~/.agents/skills/figure-studio/
```

装好后直接用自然语言提需求就行，比如「画一张 Kafka 架构图」「照着 `examples/medvision-k8s` 抽一份拓扑并导 `.drawio`」「拿这组实验表画 2×2 论文图」，Agent 会按场景自己切到对应的 Mode。

---

## 为什么做这个 Skill

平时让 AI 画论文主图或系统架构图，来来回回总会踩这几个坑：

- **直接用生图模型画整图**：远看还行，放大全是乱码错字（中文和公式最惨），想改一个服务名只能整张重抽，没法拖进 Figma 或 PPT 接着改。
- **裸写 SVG 框图**：动不动刷刺眼的默认电光蓝、手画丑圆圈冒充官方商标、满屏 9px 小字、箭头压穿文字；有时注释里顺手写个 `--`，导出的 `.svg` 在浏览器和设计软件里干脆直接报错打不开。
- **版式死板**：不管画分布式集群、AI Agent 还是分层平台，十有八九全扣成同一个「左输入、中方块、右输出」三栏格子。
- **配色走极端**：要么大红大紫贴纸满天飞，要么收得太狠洗成一片发白发虚的淡灰线框。
- **看代码画架构爱脑补**：把 K8s YAML、SQL 或 OpenAPI 丢过去，不跑解析就凭感觉连线，漏服务还顺手编延迟和 SLA。

**Figure Studio** 的解法很直接：把画图按实际场景拆成 **4 个渐进加载的 Mode**（总控 `SKILL.md` 只有 68 行，每次只读命中的那 1 份手册，不污染上下文），再配一套本地硬工具链。该拉官方原色 SVG 商标就脚本直拉，需要 3D 物理主体就单独生纯白底无字件再泛洪抠透明底嵌进矢量骨架，画完必过严格 XML 1.0 + 无头 Chrome 真实 DOM 几何检测，最后强制过至少 2 轮 1:1 读图精修才交付。

---

## 实图效果

下面 7 张图都由 AI 按本 Skill 全流程自动生成，脚本审计全部 `0 errors / 0 warnings`，并经过 2–3 轮 1:1 视觉精修，覆盖全部 4 种 Mode 与不同空间布局。

### Mode 1 · 技术架构与系统工作流（打破「左中右下」模板）

#### 1. Apache Kafka 分布式流平台（上下三层水平集群 · `Crisp Sapphire`）
顶层写入与菱形 `Partitioner` 路由，中层横向展开 3-Broker 数据面与实心 `HW/LEO` 分区槽，底部左右拆分 `KRaft` 共识控制面与消费组 / `DLQ` 隔离，嵌入 9 枚真官标与着色图标。

![Apache Kafka 分布式流平台核心架构](docs/showcase/01_kafka_cluster_zh.png)

#### 2. AI Agent 自主任务执行工作流（中枢环形闭环 + 周边外挂 · `Crisp Sapphire`）
核心 `ReAct` 四阶段顺时针成环居中，上方装配 `Context Window`，左侧分层记忆，右侧 `HITL` 治理，底部挂载 `MCP` 沙箱与 `OpenTelemetry` 瀑布流，零连线交叉。

![AI Agent 自主任务执行工作流架构](docs/showcase/02_agent_loop_zh.png)

#### 3. AetherGate 云原生多模型网关（开源 README 英文架构 · `Crisp Sapphire`）
自动拉取并注入 8 枚原色官方 SVG 商标（Kubernetes、OpenAI、Anthropic、Gemini、Redis、MySQL、Kafka、OpenTelemetry），配合令牌桶、健康评分、分区日志与瀑布流微视觉。

![AetherGate 开源网关架构图](docs/showcase/03_oss_gateway_en.png)

---

### Mode 1 & Mode 2 · 顶会论文主图（纯矢量 & 3D 抠底混合）

#### 4. NeuroQEC 量子纠错表面码解码器（Mode 1 纯矢量 · `Journal Bright`）
包含 2D 表面码晶格、3D 时空缺陷切片、双流神经解码器、低温 FPGA `<1.1 μs` 实时闭环以及右下角对数阈值微图，全矢量可进 Illustrator / Figma 改字。

![NeuroQEC 量子纠错论文主图](docs/showcase/04_quantum_paper_en.png)

#### 5. HydroVLM 深海热液口声光协同建图（Mode 2 Hybrid 3D 混合 · `Journal Bright`）
生图只画纯白底、零文字的 3D 水下航行器与热液烟囱，经 `prepare_asset.py` 边框泛洪抠透明底（保留机身白色高光）嵌入矢量骨架；所有中文标签、数学公式与因子图保持 100% 锐利可编辑。

![HydroVLM 深海热液口 3D 混合论文图](docs/showcase/05_deepsea_hybrid_zh.png)

---

### Mode 3 · 真实实验数据组合图（300 DPI + 可编辑 SVG）

#### 6. 固态锂电池正极材料筛选 2×2 期刊图（Mode 3 Matplotlib · `Journal Bright`）
循环衰减误差带、帕累托成本气泡前沿、跨 3 个数量级对数电导率分布、6×6 相关系数热力图四联排版，所有原始数据与声明强制写入 `provenance.json` 防造假。

![固态锂电池 2x2 实验数据组合图](docs/showcase/06_battery_plots_en.png)

---

### Mode 4 · 源码逆向抽取与 `.drawio` 双交付

#### 7. 医院影像集群 [`examples/medvision-k8s/`](examples/medvision-k8s/)（K8s YAML + OpenAPI + Mermaid 实跑）
`extract_topology.py` 直接解析目录内 3 份配置文件，自动合并同名服务并报出跨源问题（`POST /v1/alerts/ack` 缺失 Ingress 规则、`INFERENCE_URL=http://` 与 `gRPC` 冲突、Redis 单副本风险）。默认输出出版级 SVG，需要同事鼠标拖改时再按需导出一份 `.drawio`。

![MedVision-K8s 源码逆向出版级 SVG](docs/showcase/07_medvision_k8s_svg.png)

<details>
<summary>展开查看：同一份源码按需导出的 <code>.drawio</code> 渲染预览</summary>

![MedVision-K8s 可编辑 Draw.io 预览](docs/showcase/07_medvision_k8s_drawio.png)

</details>

---

## 裸画 vs Figure Studio

同一模型、同一句提示词（AetherGate 多模型网关）的正面对比：

| 无 Skill 裸画 SVG | 启用 `figure-studio`（Mode 1） |
| :---: | :---: |
| ![无 Skill 裸画对照](docs/showcase/03_baseline_no_skill.png) | ![Figure Studio 成品](docs/showcase/03_oss_gateway_en.png) |
| 默认电光蓝、`9px` 小字、手画假圆圈冒充商标、底栏堆文字列表，还自己编了 `SLA 99.8% / TTFT 310ms` | 8/8 真实官方原色 SVG 商标、3 阶明暗对比、实心微视觉进度条与瀑布流、零编造指标、`0 errors / 0 warnings` |

---

## 四种模式

总控入口 [SKILL.md](SKILL.md) 按需求路由到唯一手册，避免无关规则互踩：

| Mode | 适用场景 | 执行手册 | 主要产出 |
|---|---|---|---|
| **Mode 1（默认主力）** | 系统架构、开源 README、技术 RFC、论文方法框图、流水线、状态机 / 时序 / ER 图 | [mode-vector-svg.md](references/mode-vector-svg.md) | 纯矢量 `.svg` + 2× `.png` |
| **Mode 2（混合 / 概念）** | 需要 3D 物理主体的论文图（**Hybrid Composite**）或低字数概念海报（**Full Concept**） | [mode-hybrid-image.md](references/mode-hybrid-image.md) | 透明抠底 3D 嵌件 `.svg` + 2× `.png` / 概念海报 |
| **Mode 3（统计数据图）** | 实验曲线、压测分位、消融对比、帕累托散点、热力图、多面板期刊图 | [mode-data-plots.md](references/mode-data-plots.md) | 300 DPI `.png` + 可编辑 `.svg` + `provenance.json` |
| **Mode 4（源码与旧图）** | 解析 SQL、Kubernetes YAML、Docker Compose、OpenAPI、Mermaid 或旧 `.drawio` 重绘，及按需导 `.drawio` | [mode-source-drawio.md](references/mode-source-drawio.md) | `topology.json` + 出版级 `.svg` / 按需 `.drawio` + 保真核对表 |

---

## 几个关键设计取舍

- **28 套差异化空间原型**：按系统物理结构挑构图。Agent 和控制反馈走中枢环形闭环（`agent-cognitive-loop`），Kafka/K8s 集群走上下水平数据/控制面分层（`eng-cluster-control-data`），平台走纵深分层栈（`eng-layered-platform`），只有真正的单向请求管道才用左中右布局。
- **两套清透色盘 + 3 阶明暗对比**：纯白 `#FFFFFF` 画布、全无衬线字体，靠「白底卡片 + 浅底分区 + 中深扎实边框 + 少量蓝/绿实心锚点与实心微图条」拉出层次，同时在脚本里精准拦截刺眼大红实心砖、重粉/脏肉橙大底卡、4–5 色外栏彩虹墙与默认电光蓝。
  - `Crisp Sapphire`（工程 / RFC / README 默认）：蓝宝 `#1E5AA8`、松绿 `#177A5A`、暖赭 `#C27018`、板岩 `#52657D`、细红信号 `#C2383B`
  - `Journal Bright`（论文 / 数据图 / 演示默认）：蔚蓝 `#1864A8`、植绿 `#16825B`、金盏 `#CC7712`、浅岩 `#566578`、柔红信号 `#CA3E34`
- **真 XML 1.0 + 无头 Chrome DOM 双检**：`audit_vector.mjs` 同时跑 `DOMParser('image/svg+xml')` 语法校验和无头浏览器真实 `getBoundingClientRect()` 测量，拦住非法注释、溢框、文字碰撞、线切文字、真实线段交叉数、过密灰字和失控色块；矢量与代码模式强制至少 2 轮 1:1 读图精修（硬伤零容忍，最多 6 轮）。

---

## 工具链与自检

整套脚本零 `npm install`（需要 Node.js 18+、本机 Chrome 或 Edge、Python 3.10+ 或 `uv`）：

```text
figure-studio/
├── SKILL.md                     # 68 行四模式路由器与通用红线
├── data/archetypes.json         # 28 套中英双语检索空间原型
├── references/                  # 4 份独立的单模式执行手册
├── scripts/
│   ├── select_archetype.py      # 离线 BM25 双语原型检索
│   ├── brand_icons.py           # 多源官方原色 SVG 商标拉取、viewBox 补齐、Lucide 着色与 --inject
│   ├── browser_driver.mjs       # 零依赖无头 Chrome/Edge CDP 驱动
│   ├── audit_vector.mjs         # 严格 XML 1.0 + 2x PNG 渲染 + DOM 几何与配色门禁
│   ├── prepare_asset.py         # 白底泛洪透明抠图（保留内部白色高光）+ 光晕评分 + --inject
│   ├── audit_raster.py          # 栅格图分辨率、留白与亮度审计
│   ├── plot_kit.py              # Crisp Sapphire / Journal Bright Matplotlib 样式与中英字体栈
│   ├── audit_plot.py            # 300 DPI、可编辑 SVG、无衬线、缺字形与 provenance.json 检查
│   ├── extract_topology.py      # SQL / K8s YAML / Compose / OpenAPI / Mermaid / Drawio 抽取与跨源诊断
│   ├── emit_drawio.py           # 分组防重叠原生 .drawio 编译
│   └── audit_drawio.py          # 容器重叠 / 节点遮挡 / 共享端口检测 + 阻塞导出 PNG
├── examples/medvision-k8s/      # 可直接实跑的三源工程配置示例
└── tests/test_suite.py          # 覆盖全部 4 种 Mode 的 5 组端到端测试
```

克隆下来可以直接跑两条命令验货：

```bash
# 跑全部 5 组端到端测试
uv run --no-project --with pillow --with matplotlib --with numpy python tests/test_suite.py

# 对内置医院影像三源配置跑拓扑抽取与跨源诊断
uv run --no-project python scripts/extract_topology.py examples/medvision-k8s
```

---

## License

MIT © [WhiteBox](https://github.com/whiteboxlab)
