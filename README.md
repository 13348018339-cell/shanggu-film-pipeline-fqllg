# 上古影视工作流-FQLLG

横屏真人古装、仙侠、武侠短剧的 Seedance 2.5 视频制作插件，可以装进 Claude Code 和 Codex。

## 包含什么

| skill | 做什么 | 什么时候用 |
|---|---|---|
| `film-pipeline` | 总调度：判断下一步交给哪个 skill，记进度表和交接文件（素材表、接线单） | 按场推进时：说「开这一场」「这场做到哪了」「下一步做什么」 |
| `horizontal-cinematic-prompt-agent-v2` | 按分镜生成或从剧本自动拆镜，输出五区块提示词，支持场次记忆 | 主线 |
| `blender-greybox-previs` | 按平面图在本机 Blender 搭真实尺寸的灰模，摆人偶、编走位和运镜，导出给 Seedance 当参考的预演视频 | 可选：走位复杂、要锁定站位和运镜时 |
| `video-local-edit` | 在已有视频上局部修改，其余部分锁定不变 | 只在你点名时：说「视频编辑」「局部修改」「二次编辑」。光给视频、说哪里不对，走返修提示词重新生成 |
| `video-rephotography` | 保留已有视频的表演、对白和节奏，换机位重拍 | 只在你点名「换机位重拍」「补拍角度」时 |
| `video-depth-rerender` | 把已有视频转成深度视频（只留远近层次的黑白灰视频），当参考视频重新生成，换人物、换场景 | 只在你点名「深度视频」「转深度」「深度重渲染」时。只说换人物、换场景，走返修提示词重新生成 |

```
剧本或分镜 ─┬─ 不做灰模（默认）──────────┐
      └─ 做灰模 → 灰模预演 ────────┴→ 写生成提示词 → 按需交给外部画布
                                                    ├→ 满意 → 转成片
                                                    ├→ 不满意（默认，给视频让 AI 看也算）→ 返修提示词 → 重新生成
                                                    ├→ 点名「视频编辑」「换机位重拍」→ 局部修改 / 换机位重拍 → 上画布
                                                    └→ 点名「深度视频」「转深度」→ 转深度视频 → 写生成提示词（换人物、换场景）→ 上画布
```

有分镜就沿用，只有剧本时自动拆镜写提示词。单独制作分镜表可用分镜工具。说「开这一场」时，总调度会在当前文件夹建这场的项目文件夹和进度表，之后每一步做完都停下等你确认；提交生成、转成片只在你明确说时才做。示例见 [docs/示例项目/](docs/示例项目/README.md)。

[雨夜守桥 · 仙侠单镜示例](docs/示例项目/仙侠单镜示例.md)

## 安装独立预览版

来源为用户仓库 13348018339-cell/shanggu-film-pipeline-fqllg 的 review/concise-film-prompts 分支。仅含六个技能。写提示词无需画布。需要画布操作时连接画布自带的接口，本仓库不再安装画布服务。

在新的 PowerShell 窗口中进入测试目录，运行以下准备步骤。预览版与原版市场同名，请保持独立配置目录。不要在日常配置中直接更新同名市场。

```powershell
$ErrorActionPreference = 'Stop'
$url = 'https://github.com/13348018339-cell/shanggu-film-pipeline-fqllg.git'
$branch = 'review/concise-film-prompts'
$base = Join-Path $PWD ('film-preview-' + [guid]::NewGuid().ToString('N'))
$src = Join-Path $base 'repo'
git clone --single-branch --branch $branch $url $src
if ($LASTEXITCODE -ne 0) { throw '无法取得预览分支' }
if ((git -C $src remote get-url origin) -ne $url -or (git -C $src branch --show-current) -ne $branch) { throw '来源或分支错误' }
$plugin = Join-Path $src 'plugins/shanggu-film-pipeline-fqllg'
$manifest = Get-Content "$plugin/.codex-plugin/plugin.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if ($manifest.version -ne '1.3.1-preview.6') { throw '版本已变化，请重新核对' }
python -B "$src/tools/check.py"
if ($LASTEXITCODE -ne 0) { throw '预览检查未通过' }
```

### Codex CLI

继续在同一窗口执行。独立目录不会自动继承日常画布配置，需要测试画布时在此环境单独连接画布自带接口。独立目录可能需要重新登录，关闭窗口后日常配置保持原样。

```powershell
$env:CODEX_HOME = (New-Item -ItemType Directory -Path "$base/codex").FullName
codex plugin marketplace add $src
if ($LASTEXITCODE -ne 0) { throw '未能登记预览市场' }
codex plugin add shanggu-film-pipeline-fqllg@shanggu-film
if ($LASTEXITCODE -ne 0) { throw '安装失败' }
codex
```

### Claude Code

在完成准备步骤的窗口中按会话加载本地插件。

```powershell
$env:CLAUDE_CONFIG_DIR = (New-Item -ItemType Directory -Path "$base/claude").FullName
claude --plugin-dir $plugin
```

## 更新与自检

预览更新请重新执行准备步骤，使用新的测试目录。无需覆盖原版、注册更新任务或编辑日常 MCP 配置。分支不附带自动更新脚本。需要灰模时参阅 [安装与 MCP](plugins/shanggu-film-pipeline-fqllg/skills/blender-greybox-previs/references/安装与MCP.md)。深度视频工具按 [深度重渲染说明](plugins/shanggu-film-pipeline-fqllg/skills/video-depth-rerender/README.md) 单独检查。

## 给维护者

- 改完任何东西，在仓库根目录运行 `python -B tools/check.py`，全部通过再发布。检查单条实际成稿可运行 `python -B tools/check.py 提示词.md 简单,普通`，按镜头顺序填类型（简单、普通、情绪、动作、特效），一镜一个，逗号分隔。
- 发新版要改 3 处版本号，必须一致：`.claude-plugin/marketplace.json` 里的插件条目、插件的 `.claude-plugin/plugin.json`、`.codex-plugin/plugin.json`。
- 平台限额、任务类型、引用写法这类几个 skill 都要用的知识，只写在 `shared/` 里，各 skill 指过去，不要再各抄一份。
- 深度视频转换工具的安装包不放进仓库（GitHub 不收超过 100 MB 的单个文件），放在发布页（Releases）`depth-tool-<版本>` 这个标签下。换新版时：重新打包上传，再改 `skills/video-depth-rerender/scripts/depth-tool-package.json` 里的版本、下载地址、大小和 SHA256（文件的校验码，用来确认下载的文件没被改过）。安装包没上传或这几项对不上，别人安装时会下载失败或校验不通过。

## 许可说明

代码和规则文字使用 MIT 许可，见 [LICENSE](LICENSE)。


`plugins/shanggu-film-pipeline-fqllg/skills/video-rephotography/references/scenario-original-prompt.txt` 是第三方公开发布的提示词原文副本，同样不在 MIT 许可范围内，版权归原作者（来源见该 skill 的 README）。

发布页上的深度视频转换工具安装包同样不在 MIT 许可范围内。它带有第三方组件：FFmpeg（GPL v3 许可）、Depth Anything V2 Small 模型（Apache-2.0 许可）、PyTorch 等，许可说明和源码地址在安装包的 `licenses/` 文件夹里。

## 来源

本仓库由下面 5 个仓库合并而来，括号里是合并时的版本：

- [horizontal-cinematic-prompt-agent-plugin](https://github.com/pencil102411-cell/horizontal-cinematic-prompt-agent-plugin)（`b96e76a`）
- [xuanshang-canvas](https://github.com/pencil102411-cell/xuanshang-canvas)（`2e82965`）
- [blender-greybox-previs](https://github.com/pencil102411-cell/blender-greybox-previs)（`8ee5329`）
- [video-local-edit](https://github.com/pencil102411-cell/video-local-edit)（`64feb23`）
- [video-rephotography](https://github.com/pencil102411-cell/video-rephotography)（`b3104da`）

提示词插件以前的更新记录见 [docs/history/](docs/history/horizontal-cinematic-prompt-agent-v2-CHANGELOG.md)。
