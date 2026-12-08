---
name: versenotch-audio-preset
description: 制作、校验和打包 VerseNotch 音质预设，调整前级增益及低、中、高频。
---

# 制作音质预设

在 `config.json` 用整数 dB 填写 `preampDb`、`bassDb`、`midDb` 和 `trebleDb`。前级范围为 -12 到 0 dB，各频段范围为 -12 到 +6 dB。例如 `{"preampDb":-3,"bassDb":-1,"midDb":2,"trebleDb":1}`。频段分界约在 220 Hz 和 2.4 kHz。提升频段时预留前级余量，减少触及峰值限制。

在仓库根目录运行 [打包工具](../versenotch-window-style/scripts/pack-preview.py)，填写实际插件 ID、名称、作者和许可证。

```sh
python3 scripts/pack-preview.py audio-preset ./vocals.vnplugin --id app.example.vocals --name 清晰人声 --author Example --license MIT --config config.json
```

在 App 的「共创库 → 文件导入」安装并启用。先用本地音频匹配响度并比较启用与停用的听感，再测试目标流播来源。音质处理适用于播放器能提供音频处理回调的来源。交付 `.vnplugin` 和实际验证结果，公开投稿暂停，作品浏览与官方收录说明见[共创中心](https://versenotch.com/plugins)。
