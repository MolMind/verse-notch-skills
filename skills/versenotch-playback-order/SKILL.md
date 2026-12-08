---
name: versenotch-playback-order
description: 制作、校验和打包 VerseNotch 播放顺序插件，支持顺序、随机和艺人轮换。
---

# 制作播放顺序插件

在 `config.json` 填写 `strategy` 和 `avoidRecent`。策略可选 `sequential`、`shuffle` 或 `artist-rotation`，近期回避曲目数为 0 到 50 的整数。例如 `{"strategy":"artist-rotation","avoidRecent":5}`。

艺人轮换优先选与当前曲目艺人不同的歌曲。回避近期曲目是偏好，当候选都在近期记录中时可继续播放。手动指定的下一首优先。

在仓库根目录运行 [打包工具](../versenotch-window-style/scripts/pack-preview.py)，填写实际插件 ID、名称、作者和许可证。

```sh
python3 scripts/pack-preview.py playback-order ./artist-rotation.vnplugin --id app.example.artist-rotation --name 艺人轮换 --author Example --license MIT --config config.json
```

在 App 的「共创库 → 文件导入」安装并启用，用多位艺人的队列检查选曲、手动指定下一首及停用后的表现。交付 `.vnplugin` 和实际验证结果，公开投稿暂停，作品浏览与官方收录说明见[共创中心](https://versenotch.com/plugins)。
