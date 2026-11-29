# AI Agent 自动安装指南 / AI-Assisted Installation Guide

把本文件（或本仓库地址 `whiteboxlab/figure-studio`）直接交给 **Claude Code / Codex / Antigravity / Cursor / WorkBuddy**，说一句「帮我安装并验证 figure-studio Skill」即可。下面步骤供 AI Agent 照单执行。

---

## 1. 确认目标 Skills 目录

按当前宿主环境选择安装路径（若同时使用多个 Agent，可复制到对应全局 Skills 目录）：

- **Antigravity / Codex / 通用 `~/.agents`**：
  - Windows：`%USERPROFILE%\.agents\skills\figure-studio`
  - macOS / Linux：`~/.agents/skills/figure-studio`
- **Claude Code**：
  - Windows：`%USERPROFILE%\.claude\skills\figure-studio`
  - macOS / Linux：`~/.claude/skills/figure-studio`

## 2. 克隆并安装 Skill 文件

```bash
git clone https://github.com/whiteboxlab/figure-studio.git /tmp/figure-studio
mkdir -p ~/.agents/skills/figure-studio
cp -r /tmp/figure-studio/SKILL.md /tmp/figure-studio/LICENSE /tmp/figure-studio/data /tmp/figure-studio/references /tmp/figure-studio/scripts ~/.agents/skills/figure-studio/
```

Windows PowerShell：

```powershell
git clone https://github.com/whiteboxlab/figure-studio.git "$env:TEMP\figure-studio"
$dst = "$env:USERPROFILE\.agents\skills\figure-studio"
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Copy-Item "$env:TEMP\figure-studio\SKILL.md","$env:TEMP\figure-studio\LICENSE","$env:TEMP\figure-studio\data","$env:TEMP\figure-studio\references","$env:TEMP\figure-studio\scripts" $dst -Recurse -Force
```

## 3. 检查运行环境（零 `npm install` 依赖）

1. **Node.js `>= 18`**（`node -v`）：用于 `scripts/audit_vector.mjs` 和 `scripts/browser_driver.mjs`（零第三方 npm 包）。
2. **本地 Chrome / Edge / Chromium**：`browser_driver.mjs` 自动探测本机浏览器无头运行；若安装在自定义路径，可设置环境变量 `CHROME_BIN`。
3. **Python 3.10+ 或 `uv`**（`uv --version` / `python --version`）：用于原型检索、品牌图标拉取、抠图、Matplotlib 绘图和源码拓扑抽取。
4. **（可选）Draw.io 桌面端**：仅当你需要 Mode 4 导出 `.drawio` 并本地转 PNG 验收时才需要；若不在默认安装目录，可设环境变量 `DRAWIO_BIN`。

## 4. 跑一遍端到端自检

在克隆目录中运行完整测试集（5 组测试覆盖全部 4 种 Mode）：

```bash
uv run --no-project --with pillow --with matplotlib --with numpy python tests/test_suite.py
```

看到 `ALL 5 SUITE GROUPS PASSED.` 即安装完成，不需要额外配置 API Key（Mode 1 / 3 / 4 全程本地执行，品牌图标拉取自动遵循系统代理或 `HTTPS_PROXY`）。
