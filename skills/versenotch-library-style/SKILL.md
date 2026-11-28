---
name: versenotch-library-style
description: Create, validate, and package VerseNotch 0.3.0 library-style plugins for playlist browsing and track details. Use for cover-wall layouts, poster layouts, and two-stage illustrated library scenes.
---

# VerseNotch 歌库样式

制作一个声明式 `.vnplugin`，由宿主提供歌单、真实封面、曲目列表和播放操作。先选宿主支持的布局，再配置颜色和素材。

| layout | motion | 附带素材 |
| --- | --- | --- |
| `cover-wall` | `cover-focus` | 无，使用宿主的歌单封面 |
| `poster-split` | `paper-sweep` | `assets/illustration.png` |
| `ocean-stages` | `dive` | `assets/surface.png`、`assets/underwater.png` |

在包根目录填写 `manifest.json`，包括 `id`、`name`、`version`、`author`、`license`，以及以下固定字段。

```json
{
  "manifestVersion": 1,
  "type": "library-style",
  "minAppVersion": "0.3.0",
  "pluginAPIVersion": 1,
  "entry": "library.json",
  "permissions": []
}
```

使用自己控制的反向域名 ID。更新同一插件时保留 ID 并递增版本。`library.json` 只允许六个字段，例如：

```json
{
  "layout": "cover-wall",
  "motion": "cover-focus",
  "paper": "#F4F0E8",
  "ink": "#25242A",
  "blue": "#273E55",
  "accent": "#EA82B6"
}
```

带插画的布局每张图用单帧含 Alpha 通道的 PNG，长宽各不超过 2048 像素，每张不超过 5 MiB。整个 ZIP 不超过 10 MiB。将清单、配置和所需素材从根目录打包，去掉额外文件、目录条目和 macOS 元数据。只使用有权随包分发的素材。

在 VerseNotch 0.3.0 的「插件库 → 文件导入」验证，启用后查看歌单浏览、歌曲列表、播放和恢复默认。也可向内测版的 `VerseNotchHost --validate-plugin` 传入包路径，用宿主检查安装和恢复。市场规则见 [歌库样式文档](https://versenotch.com/docs/plugins/library-style)。
