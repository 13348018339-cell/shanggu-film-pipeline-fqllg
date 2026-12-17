# 上古影视工作流-FQLLG · 简洁时间轴预览版

横屏真人古装、仙侠、武侠短剧的 Seedance 2.5 视频制作插件，可以装进 Claude Code 和 Codex。

## 包含什么

| skill | 做什么 | 什么时候用 |
|---|---|---|
| `film-pipeline` | 总调度：判断下一步交给哪个 skill，记进度表和交接文件（素材表、接线单） | 按场推进时：说「开这一场」「这场做到哪了」「下一步做什么」 |
| `horizontal-cinematic-prompt-agent-v2` | 把分镜写成可直接生成的 Seedance 提示词，检查、返修；场次记忆；内置《风起玲珑骨》24 集剧本、场次索引和人物表演圣经 | 主线 |
| `blender-greybox-previs` | 按平面图在本机 Blender 搭真实尺寸的灰模，摆人偶、编走位和运镜，导出给 Seedance 当参考的预演视频 | 可选：走位复杂、要锁定站位和运镜时 |
| `video-local-edit` | 在已有视频上局部修改，其余部分锁定不变 | 只在你点名时：说「视频编辑」「局部修改」「二次编辑」。光给视频、说哪里不对，走返修提示词重新生成 |
| `video-rephotography` | 保留已有视频的表演、对白和节奏，换机位重拍 | 只在你点名「换机位重拍」「补拍角度」时 |
| `video-depth-rerender` | 把已有视频转成深度视频（只留远近层次的黑白灰视频），当参考视频重新生成，换人物、换场景 | 只在你点名「深度视频」「转深度」「深度重渲染」时。只说换人物、换场景，走返修提示词重新生成 |

基于 v1.3.0。按场整理分镜和素材，可选灰模预演，交付提示词和素材对应表。生成由用户在外部平台完成，提供结果后可继续返修。

## 本地试用

使用本分支的完整目录，保留隐藏的市场清单。默认分支和上游自动更新脚本不适用于此预览版。如已安装同名插件，请用独立环境试用，以免冲突。

在仓库根目录运行 `python tools/check.py` 检查完整性。进入该目录后，在 Codex 中可直接指定阅读 `plugins/shanggu-film-pipeline-fqllg/skills/horizontal-cinematic-prompt-agent-v2/SKILL.md` 和同目录的 AGENTS.md，再提供分镜。

## 可选依赖
- **灰模**（用到时才要）：Blender 4.2 及以上、Python 3.9 及以上、Pillow、FFmpeg。第一次用时运行灰模的 `setup`，见 [安装与MCP.md](plugins/shanggu-film-pipeline-fqllg/skills/blender-greybox-previs/references/安装与MCP.md)。
- **深度视频**（用到时才要）：转换工具「离线深度视频」，只支持 Windows。它有 800 多 MB，不放在插件里；装完插件后按下面「检查深度视频工具」查一次，电脑上已经有就直接用，没有再装。


### 检查深度视频工具

不做深度重渲染的可以跳过。这一步只是在电脑上找一找转换工具「离线深度视频」，不下载、不安装：以前装过（桌面或开始菜单有它的快捷方式、或装在常见位置）就会找到，并记住位置，以后直接用。

在仓库根目录运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\plugins\shanggu-film-pipeline-fqllg\skills\video-depth-rerender\scripts\depth-tool.ps1" check
```

显示「未安装」时，把命令末尾的 `check` 换成 `install` 再运行一次：这一次只打印要装什么、多大（下载约 370 MB，装好约 870 MB）、装到哪（默认 `%USERPROFILE%\.shanggu-film-pipeline-fqllg\offline-video-depth`），仍然不下载。确认要装，在末尾再加 ` -Yes` 运行，它会从原作者仓库的发布页下载、核对文件没被改过、解压。想装到别的位置，加 ` -InstallDir "D:\某个文件夹"`。

没提前装也没关系：第一次说「转深度」时，`video-depth-rerender` 会先做同样的检查，没有就先问你。

## 仓库结构

```
.claude-plugin/marketplace.json      Claude Code 插件市场
.agents/plugins/marketplace.json     Codex 插件市场
plugins/shanggu-film-pipeline-fqllg/
├─ .claude-plugin/plugin.json        Claude Code 插件清单
├─ .codex-plugin/plugin.json         Codex 插件清单
├─ skills/                           6 个 skill（总调度 + 5 个工作 skill）
└─ shared/                           几个 skill 共用的 Seedance 平台说明、素材引用写法、信息来源标注
docs/                                示例项目、演示视频、旧仓库的更新记录（不随插件安装）
tools/
├─ check.py                          一致性检查
├─ update-plugin.ps1                 Codex 检查并更新插件
└─ register-auto-update.ps1          注册 / 撤销 Codex 自动更新的定时任务
```

## 给维护者

- 改完任何东西，在仓库根目录运行 `python -B tools/check.py`，全部通过再发布。
- 发新版要改 3 处版本号，必须一致：`.claude-plugin/marketplace.json` 里的插件条目、插件的 `.claude-plugin/plugin.json`、`.codex-plugin/plugin.json`。
- 平台限额、任务类型、引用写法这类几个 skill 都要用的知识，只写在 `shared/` 里，各 skill 指过去，不要再各抄一份。
- 深度视频转换工具的安装包不放进仓库（GitHub 不收超过 100 MB 的单个文件），放在发布页（Releases）`depth-tool-<版本>` 这个标签下。换新版时：重新打包上传，再改 `skills/video-depth-rerender/scripts/depth-tool-package.json` 里的版本、下载地址、大小和 SHA256（文件的校验码，用来确认下载的文件没被改过）。安装包没上传或这几项对不上，别人安装时会下载失败或校验不通过。
- 剧本资料（`references/风起玲珑骨/剧本/`）不要手改；换行规则由 `.gitattributes` 固定，改坏了剧本校验会报错。
- 仓库别放在太深的文件夹里。Windows 默认只认 260 个字符以内的完整路径，最长的剧本 PDF 路径已接近 200 字；超出后剧本校验会报"PDF 找不到"，其实是路径太长。

## 许可与剧本资料

代码和规则文字使用 MIT 许可，见 [LICENSE](LICENSE)。

`plugins/shanggu-film-pipeline-fqllg/skills/horizontal-cinematic-prompt-agent-v2/references/风起玲珑骨/` 下的剧本资料（定稿 PDF、逐集正文、场次索引、人物表演圣经）**不在 MIT 许可范围内**，版权归原权利人。

`plugins/shanggu-film-pipeline-fqllg/skills/video-rephotography/references/scenario-original-prompt.txt` 是第三方公开发布的提示词原文副本，同样不在 MIT 许可范围内，版权归原作者（来源见该 skill 的 README）。

发布页上的深度视频转换工具安装包同样不在 MIT 许可范围内。它带有第三方组件：FFmpeg（GPL v3 许可）、Depth Anything V2 Small 模型（Apache-2.0 许可）、PyTorch 等，许可说明和源码地址在安装包的 `licenses/` 文件夹里。

## 来源

保留的上游组件来源：

- [horizontal-cinematic-prompt-agent-plugin](https://github.com/pencil102411-cell/horizontal-cinematic-prompt-agent-plugin)（`b96e76a`）
- [blender-greybox-previs](https://github.com/pencil102411-cell/blender-greybox-previs)（`8ee5329`）
- [video-local-edit](https://github.com/pencil102411-cell/video-local-edit)（`64feb23`）
- [video-rephotography](https://github.com/pencil102411-cell/video-rephotography)（`b3104da`）

提示词插件以前的更新记录见 [docs/history/](docs/history/horizontal-cinematic-prompt-agent-v2-CHANGELOG.md)。
