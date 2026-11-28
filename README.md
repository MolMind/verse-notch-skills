# VerseNotch 插件技能

![VerseNotch 插件技能封面：叠放的歌词浮窗、唱片封面与排版样张](assets/verse-notch-skills-cover.jpg)

为 VerseNotch 制作歌词样式和客户端语言插件，或设计其他类别的插件。每个技能目录包含独立的 `SKILL.md` 和运行所需的文件。

[VerseNotch 官网](https://versenotch.com/) · [插件文档](https://versenotch.com/docs) · [插件广场](https://versenotch.com/plugins)

| 技能 | 交付内容 | 当前阶段 |
| --- | --- | --- |
| [歌词样式制作](skills/versenotch-lyric-style/SKILL.md) | 静态或动态背景、字体、高亮、离线验证和 `.vnplugin` 打包 | v1 适用于 0.2.0 起的客户端，v2 需要 0.2.2 起的客户端，v3 场景歌词需要 0.2.3；v4 舞台、相邻句、字形动效、桌面粒子与整句散布可用于 0.3.0 开发宿主 |
| [客户端语言制作](skills/versenotch-language/SKILL.md) | 翻译客户端界面，离线校验并打包为 `.vnplugin` | 最低 0.2.5。按 minAppVersion 选择 0.2.5 或 0.3.0 文案目录 |
| [平台登录设计](skills/versenotch-music-provider/SKILL.md) | 单平台的授权、会话和宿主适配提案 | 设计 |
| [歌词与封面获取设计](skills/versenotch-metadata-provider/SKILL.md) | 独立的歌词或封面来源、匹配和缓存提案 | 设计 |
| [浮窗样式设计](skills/versenotch-window-style/SKILL.md) | 材质、前奏、共振分别校验和打包 | 三类独立插件可在 0.3.0 开发宿主启用，window-style 组合预设仍在设计中 |
| [播放顺序设计](skills/versenotch-playback-order/SKILL.md) | 排序规则、回退和可复现队列样例 | 设计 |
| [音质调节设计](skills/versenotch-audio-preset/SKILL.md) | 音频信号链、参数和试听验收计划 | 设计 |

## 0.3.0 联合升级

公开技能随客户端 0.3.0 同期交付。上表记录目前能使用的能力。完整主题的作者规则已进入[主题制作与实窗验收指引](skills/versenotch-lyric-style/references/themes-0.3.0.md)。各类型在客户端执行、上传校验与安装校验通过同一套契约样例后更新交付状态。

## 使用设计技能

从 [design-skills-v0.1.0](https://github.com/MolMind/verse-notch-skills/tree/design-skills-v0.1.0/skills) 选择一个完整技能目录，复制到所用 Agent 的技能目录。设计技能交付 Markdown 提案与针对该类型的验收用例，对应的安装与投稿契约尚未开放。

例如：

> $versenotch-playback-order 设计一个按艺人轮换的播放顺序，保留手动指定下一首，并给出队列样例。

## 歌词样式快速开始

将本项目的整个 [`skills/versenotch-lyric-style`](skills/versenotch-lyric-style/) 目录复制到所用 Agent 的技能目录。固定使用旧版时可取 [`lyric-style-v1.0.0`](https://github.com/MolMind/verse-notch-skills/tree/lyric-style-v1.0.0/skills/versenotch-lyric-style)。在支持项目技能的工作区，也可以将它放在 `.agents/skills/` 下。目录内的模板、校验器与规范应一起保留。

在 Agent 中调用：

> $versenotch-lyric-style 给支持 v2 的 VerseNotch 做一个从左到右循环的纸面长卷，用深墨色衬线字体和逐字高亮，校验并打包。

需要做动态背景时，可参考可导入的[星海游鱼和纸上行旅示例](skills/versenotch-lyric-style/references/examples.md)。

也可以用 Python 3.10 或以上版本直接运行校验打包。以下命令在本仓库根目录执行，将示例包保存到临时目录。

```sh
demo_dir=$(mktemp -d)
skill_dir=skills/versenotch-lyric-style
python3 "$skill_dir/scripts/vnplugin.py" pack "$skill_dir/assets/examples/paper-journey" "$demo_dir/paper-journey.vnplugin" --host-version 0.2.2
python3 "$skill_dir/scripts/vnplugin.py" validate "$demo_dir/paper-journey.vnplugin" --host-version 0.2.2
```

打开兼容的 VerseNotch，在「插件库 → 从文件导入」选择生成的包，预览后应用。v2 和 v3 样式支持本地导入。投稿 v1 样式时，按 [歌词样式文档](https://versenotch.com/docs/plugins/lyric-style) 检查兼容性和投稿要求。

## 生成测试市场安装包

开发与测试环境开放预览类型时，可用 Python 3.10 或以上版本生成测试包。预览包用于验证投稿、审核和安装登记，安装后仅可查看配置。

```sh
demo_dir=$(mktemp -d)
python3 scripts/pack-preview.py window-style "$demo_dir/window.vnplugin" \
  --id app.example.window-preview --name "浮窗示例" --author Example --license UNLICENSED
```

命令支持五种预览类型。默认使用对应示例配置，可用 `--config` 指定其他 JSON 配置。投稿时按清单填写相同的类型、ID、名称、版本和许可证。服务器和客户端分别校验契约。

- [歌库样式制作（0.3.0）](skills/versenotch-library-style/SKILL.md)
