---
name: versenotch-music-provider
description: 制作、校验和打包 VerseNotch 支持的音乐平台登录插件。
---

# 制作平台登录插件

每个插件只对应一个 App 支持的平台。在 `config.json` 填写 `provider`，可选 `netease`、`qq` 或 `kugou`。例如 `{"provider":"netease"}`。App 负责登录、会话、凭证和用户授权。插件包中只放声明式配置。

平台接口有变更时，可以按[打包工具](../versenotch-window-style/scripts/pack-preview.py)的操作与域名白名单填入 `endpoints`。QQ 音乐也可填写受支持操作的 `rpc`。只有需求明确要求调整接口且核实了服务方支持时才改这些字段。

在仓库根目录运行以下命令，填写实际插件 ID、名称、作者和许可证。

```sh
python3 scripts/pack-preview.py music-provider ./netease.vnplugin --id app.example.netease --name 网易云音乐登录 --author Example --license MIT --config config.json
```

在 App 的「共创库 → 文件导入」安装，进入账号信息查看对应平台入口。由用户本人授权并检查登录、退出和会话恢复。交付 `.vnplugin` 和实际验证结果，公开投稿暂停，作品浏览与官方收录说明见[共创中心](https://versenotch.com/plugins)。
