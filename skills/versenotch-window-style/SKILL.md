---
name: versenotch-window-style
description: 制作、校验和打包 VerseNotch 浮窗样式、浮窗材质、前奏等待和音乐共振插件。
---

# 制作浮窗插件

按用户要调整的效果选择包类型。浮窗样式组合设置尺寸、材质和共振，另三类分别控制独立槽位。

| 类型 | config.json |
| --- | --- |
| `window-style` | `width` 为 520、640 或 740 pt，`height` 为 `menu-bar` 或 `extended`，`material` 为 `graphite`、`ocean`、`pine`、`bronze`、`transparent` 或 `black`，`resonance` 为 `off`、`diaphragm`、`contour`、`grain` 或 `bloom`。 |
| `material` | `operation` 为 `solid`、`frost`、`graphite`、`ocean`、`pine`、`bronze`、`paper`、`transparent` 或 `black`，`color` 为 `#RRGGBB`。 |
| `prelude-style` | `operation` 为 `dots`、`pulse`、`seven-dots` 或 `lifeline`，`color` 为 `#RRGGBB`。 |
| `resonance-style` | `operation` 为 `bars`、`glow`、`diaphragm`、`contour`、`grain` 或 `bloom`，`color` 为 `#RRGGBB`。 |

`menu-bar` 只显示菜单栏浮窗的播放区，`extended` 为歌词留出空间。组合样式启用期间使用其中的材质和共振，停用后恢复原来的独立槽位。前奏在首句歌词前出现。内建材质和共振使用各自的原生绘制颜色。

保存自定义 `config.json`，在仓库根目录运行 [打包工具](scripts/pack-preview.py)。把命令中的类型、文件名和作者信息换成成品值。

```sh
python3 scripts/pack-preview.py window-style ./night.vnplugin --id app.example.night --name 夜间浮窗 --author Example --license MIT --config config.json
```

在 App 的「共创库 → 文件导入」验证。组合样式在共创库启用，独立槽位也可在「外观」切换。检查宽度、歌词区域、播放控件、减少动态效果和停用后恢复。交付验证通过的 `.vnplugin`，公开投稿暂停，作品浏览与官方收录说明见[共创中心](https://versenotch.com/plugins)。
