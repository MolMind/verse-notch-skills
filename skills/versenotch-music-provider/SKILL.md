---
name: versenotch-music-provider
description: 评估或接入 VerseNotch Mac 音乐来源，制作和校验 music-provider API 3 送审候选包，涵盖搜索、播放解析、歌词、账号授权和歌单同步。
---

# 制作音乐来源插件

先确认用户要连接已有平台，还是要制作或更新插件。仅登录网易云音乐、QQ 音乐或酷狗音乐时，先检查「共创库」中的来源并由用户在 App 内授权。给本地或 Navidrome 曲目补歌词、封面时使用 [metadata-provider](../versenotch-metadata-provider/SKILL.md)。

## 选择实现

Mac 客户端和市场要求 `type` 与 `config.contract` 均为 `music-provider`，`pluginAPIVersion` 为 `3`。只读网关和免登录 WASM 要求客户端至少为 `0.5.6`，原生来源、带登录的 WASM 和受审 JS 要求至少为 `0.5.5`。旧的 `provider/endpoints/rpc`、v2 网关、`actions/1` 和 `actions/2` 不能直接送审，迁移时重新核对能力、身份和授权范围。

| `runtime` | 适用情况 | 当前交付边界 |
| --- | --- | --- |
| `host` | 复用 `netease`、`qq`、`kugou` 的原生后端。见 [网易云配置](assets/host/config.json) | 仅清单和配置。账号会话由原生流程处理，不能用改域名的方式新增平台。 |
| `wasm` | [WASI 适配器](assets/wasm/) 负责请求和响应映射，登录时另编译凭证模块 | 需要独立审核和客户端的 WASI 解释器。公开来源只需协议模块，登录来源还要 `credential.wasm`。 |
| `reviewed-js` | 需要复杂账号交互的服务，使用[账号模块骨架](assets/reviewed-js/) | 需要独立审核和带 `VerseJS` 且启用受审模块的客户端。示例只实现身份探测。 |
| `gateway` | [纯配置只读网关](assets/gateway/config.json) | 公开搜索和播放解析，可选歌词。每个操作对应一个固定 HTTPS GET 地址。仅清单和配置，仍需市场签名。 |

先核实获准使用的接口、接收域名、授权方式和试听限制。按[配置和动作协议](references/contract.md)实现真实能力。缺少必要接口、授权或宿主支持时，列出缺口、可验证的部分和所需改动，避免虚构服务端点、登录成功或可播放链接。

## 构建候选包

在本技能目录运行以下示例。使用 Python 3.9+，WASM 还需与 `go.mod` 匹配的 Go 工具链。将示例复制到独立目录修改，正式制作时换成自己的 ID、作者、名称、许可证和版本。脚本读取源目录中的 `config.json`，生成清单，按运行时选择入包文件，输出 SHA-256，已有输出文件会保留。

```sh
python3 scripts/pack-provider-v3.py assets/host netease.vnplugin --id app.example.netease --name 网易云音乐 --author Example --license MIT --version 1.0.0
python3 scripts/pack-provider-v3.py assets/gateway gateway.vnplugin --id app.example.gateway --name Gateway --author Example --license MIT --version 1.0.0
python3 scripts/pack-provider-v3.py assets/wasm sample.vnplugin --id app.example.sample --name Sample --author Example --license MIT --version 1.0.0
python3 scripts/pack-provider-v3.py assets/reviewed-js account.vnplugin --id app.example.account --name Account --author Example --license MIT --version 1.0.0
```

打包器根据运行时和登录能力填写 `minAppVersion`。如需更高版本，传 `--min-app`。低于对应最低版本时，打包器会拒绝生成候选包。随附 JS 模板的 `__VN_MANIFEST_ID__` 会替换为 `--id` 的值。自有模块的 `probe` 也要与清单匹配。仓库根目录的 `scripts/pack-provider-v3.py` 也可调用，源路径相对于当前目录。旧 `pack-preview.py` 只用于其他声明式预设。

## 验收与交付

1. 在临时目录重复构建并比对哈希。带代码的来源还要回放模块探测、成功、无结果、未授权、拒播和异常响应。使用 WASM 示例时可在技能目录运行 `(cd assets/wasm && go test ./...)`，再用实际协议的脱敏样本补充测试。
2. 提交可复现源码、依赖版本、单个候选包及 SHA-256、域名与数据用途、验证记录。包内不放 Cookie、密钥或真实账号数据。代码模块由独立审核方复现并加入 `review.sig`，所有音乐来源还需市场签名。普通版「文件导入」和 `--validate-plugin` 不能验证送审包可安装。
3. 有获准使用的测试市场和匹配客户端时，再验证安装、启用、搜索、播放解码、歌词、停用、重启恢复、升级和卸载。账号授权由用户本人操作，分别记录登录、续期、私有歌单与退出结果。没有运行的环节明确标为未验证。默认分发时分别测试签名预装快照、首次在线安装和手动 Key 安装。首次在线安装账号来源需要用户确认。拒绝后应继续安装其余插件，重启不再提示，用户可通过 Key 重新安装。
4. 同一来源升级时沿用自有 ID、类型和平台槽位，递增三段版本。自动更新仅适用于市场签名安装，范围改变时需重新核对授权。已签名的 API 1 来源只可迁移到原平台的 `host` 包。使用同一 ID 和更高版本手动更新，确认授权后检查原启停状态。
