# VerseNotch 插件制作技能

![歌词浮窗、唱片封面与排版样张](assets/verse-notch-skills-cover.jpg)

把下面这段发给你的 Agent，换成你想要的效果。

```text
帮我使用 https://github.com/MolMind/verse-notch-skills/tree/main/skills/versenotch-lyric-style 制作歌词样式。我想要深蓝夜景和柔和的逐字高亮。请按技能校验，交付源目录和可导入 Mac 客户端的 .vnplugin，并说明实际测试了哪些效果。
```

## 选一个技能

这 8 个技能覆盖 11 类插件。把提示词里的链接和需求换成对应一行即可。制作浮窗、音质、播放顺序或在线补全插件时，请让 Agent 获取完整仓库，以便使用共用打包脚本。

| 技能 | 可以交给 Agent 的需求 |
| --- | --- |
| [歌词样式](skills/versenotch-lyric-style/) | 做一款深蓝夜景歌词，唱过的字保持高亮。 |
| [歌库样式](skills/versenotch-library-style/) | 用我的歌单封面做一面暖色纸质风格的封面墙。 |
| [客户端语言](skills/versenotch-language/) | 把菜单、共创库和更新提示翻译成日语，列出未翻译的词条。 |
| [浮窗、材质、前奏与共振](skills/versenotch-window-style/) | 做一个深色磨砂浮窗，另配一款前奏点阵动画。 |
| [音乐来源](skills/versenotch-music-provider/) | 评估音乐服务的搜索、播放、歌词和账号授权接口，制作送审候选包。 |
| [歌词与封面补全](skills/versenotch-metadata-provider/) | 为缺少歌词的本地曲目启用在线补全，保留手动绑定的歌词。 |
| [播放顺序](skills/versenotch-playback-order/) | 按艺人轮换播放，尽量避开最近听过的五首歌。 |
| [音质调节](skills/versenotch-audio-preset/) | 做一个突出人声、给峰值留出余量的音质预设。 |

## 接入音乐来源

如果只想登录网易云音乐、QQ 音乐或酷狗音乐，先在「共创库」查看对应插件是否已安装并启用，再在 App 内授权。接入其他音乐服务时，可以这样提需求。

```text
请使用 https://github.com/MolMind/verse-notch-skills/tree/main/skills/versenotch-music-provider 评估我提供的音乐服务接口。先核对搜索、播放、歌词、账号与歌单能力，说明哪些需要宿主支持。能实现的部分请按标准契约制作候选包，附上源码、SHA-256 和验证记录。缺少授权或接口资料时，请列出具体缺口。
```

Mac 的标准音乐来源插件使用 `music-provider` API 3。只读网关和免登录 WASM 要求客户端至少为 `0.5.6`，原生来源、带登录的 WASM 和受审 JS 要求至少为 `0.5.5`。已有固定 HTTPS 接口的公开曲库可使用[只读网关模板](skills/versenotch-music-provider/assets/gateway/config.json)。需要转换请求、解析响应或登录时，参见[运行时选择和验收要求](skills/versenotch-music-provider/SKILL.md)。

## 安装和更新

- **本地试用**　除音乐来源外，上表中的插件可在兼容的 Mac 客户端通过「共创库 → 文件导入」安装。修改后重新打包导入。
- **音乐来源**　作者交付送审候选包。带代码的包还需专项审核签章。普通客户端只接受经市场签名验证的音乐来源，不能直接导入作者包。
- **已发布作品**　可从共创中心获取，或在「共创库 → Key 导入」输入分享 Key。启用自动更新后，客户端只检查有市场签名的安装项。各类型的投稿状态以共创中心为准。

[VerseNotch 官网](https://versenotch.com/) · [插件文档](https://versenotch.com/docs) · [共创中心](https://versenotch.com/plugins)
