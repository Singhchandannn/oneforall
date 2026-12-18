# oneforall

**99 种影片风格 · 15 个类别 · 7 套动效配色**

用一个技能完成选风格、写分镜、制作动画、配音、混音和逐帧渲染。每种风格都有指南、示例代码、海报和制作笔记。打开本地的[风格画廊](gallery/styles.html)，可以用中文、英文或文件夹名搜索。

[风格索引](styles/README.md) · [动效案例](cases/README.md) · [完整安装说明](README.md) · [许可与署名](LICENSE)

![轨道运动示例](docs/orbit.gif)

## 安装

把整个 `oneforall` 文件夹复制到 `~/.agents/skills/`（Codex）或 `~/.claude/skills/`（Claude Code）。确认 `SKILL.md` 位于 `oneforall` 文件夹的第一层。重新加载技能后，可以直接提出需求。

> 用 oneforall 做一条 20 秒的竖屏水彩短片，讲述雨滴落在窗台上的过程。最后一行文字停留两秒。

> 把这些截图做成 15 秒产品演示。让选中的元素贯穿相邻镜头，阅读文字时镜头保持静止。

## 本地试跑

在技能根目录执行 `python scripts/check.py` 检查依赖。该命令不会下载文件。逐帧渲染需要 Node.js 20 以上、Python 3.11 以上、FFmpeg 7 以上及配套浏览器。需要安装时请参阅[安装步骤](README.md#set-up-rendering)。

```sh
node scripts/oneforall.mjs init ../orbit
node scripts/oneforall.mjs render ../orbit --out ../orbit/draft.mp4 --workers 2
node scripts/oneforall.mjs verify ../orbit ../orbit/draft.mp4
```

示例为 3.6 秒的无声动画。创建竖屏项目时加 `--portrait`。在时间轴中用 `window.__meta.cuts` 声明硬切时间，避免跨镜头采样。详见[渲染指南](references/integration.md)。

部分示例需要另外准备字体、原始素材、语音模型、乐器采样或环境贴图。本项目包含非商业授权材料。使用和再发布前请查看[许可说明](LICENSE)及各素材的署名信息。
