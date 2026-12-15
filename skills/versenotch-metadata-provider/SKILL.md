---
name: versenotch-metadata-provider
description: 制作、校验和打包 VerseNotch 的歌词或封面补全插件。
---

# 制作歌词或封面补全插件

用于本地与 Navidrome 曲目。接入在线平台的搜索、播放或账号歌单时使用[音乐来源技能](../versenotch-music-provider/SKILL.md)。

一份插件只补全一种资源。在 `config.json` 选择 `{"resource":"lyrics","source":"lrclib"}` 或 `{"resource":"artwork","source":"musicbrainz"}`。两个资源都需要时使用不同 ID 分别打包。更新已发布插件时保持资源类型不变并递增版本。App 会优先使用手工绑定和本地资料。

在仓库根目录运行 [打包工具](../versenotch-window-style/scripts/pack-preview.py)，填写实际插件 ID、名称、作者和许可证。

```sh
python3 scripts/pack-preview.py metadata-provider ./lyrics.vnplugin --id app.example.lyrics --name 在线歌词补全 --author Example --license MIT --config config.json
```

在 App 的「共创库 → 文件导入」安装并启用，检查缺少资料的曲目与已有本地资料的曲目。交付 `.vnplugin` 和实际验证结果。投稿开放情况见[共创中心](https://versenotch.com/plugins)。
