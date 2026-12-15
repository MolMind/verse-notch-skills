# Mac 音乐来源 API 3

## 清单、身份和包内容

打包器生成 `manifestVersion: 1`、`type: "music-provider"`、`entry: "config.json"`、`permissions: []`、`pluginAPIVersion: 3`。只读网关和免登录 WASM 要求客户端至少为 `0.5.6`，原生来源、带登录的 WASM 和受审 JS 要求至少为 `0.5.5`。插件 ID 使用自有小写反向域名，至少三段。版本号与 API 版本独立。

市场按首发包核对升级身份。市场和 Mac 的 `host` 后端沿用 `music-provider.<hostProvider>` 槽位，其余来源使用 `music-provider.plugin.<manifest.id>`。不能靠改同一个包的 `hostProvider` 切换平台。`app.versenotch.netease`、`app.versenotch.qq`、`app.versenotch.kugou` 对应内置平台，请勿冒用。

所有候选包的 ZIP 根目录都包含 `manifest.json` 和 `config.json`，每份最多 64 KiB。ZIP 最大 10 MiB。

| 运行时 | 额外文件 | 专项审核 |
| --- | --- | --- |
| host、gateway | 无 | 无需 `review.sig`，仍需市场签名 |
| wasm | `protocol.wasm`，有登录能力时还要 `credential.wasm`，每个最多 6 MiB | 签名域 `verse-notch-provider-v3` |
| reviewed-js | 自包含的 UTF-8 `adapter.cjs`，最多 512 KiB | 签名域 `verse-notch-reviewed-js-v1` |

审核方在签名域字符串后加换行符，依次拼接清单、配置和上表所列模块的原始 SHA-256 摘要，再做 Ed25519 签名。`review.sig` 加入后再由市场为最终制品签发描述符。作者只交未签章候选包，不修改审核后的字节。

## 配置

- `contract` 固定为 `music-provider`。明确选择 `runtime`。仅 `host` 必须提供 `hostProvider`，取 `netease`、`qq` 或 `kugou`。实际登录走客户端原生账号入口，配置不能重写 Swift 请求或补出缺失的账号桥接。
- `prompt` 为来源介绍，1 至 220 字符。`hint` 为搜索提示，1 至 80 字符。`browse` 可选，最多 80 字符，指定推荐入口使用的查询词。
- `capabilities` 不重复，必须有 `playback.resolve`，并至少有 `search` 或完整歌单组。`library.playlists`、`library.tracks` 成对声明。登录组为 `auth.begin`、`auth.advance`、`auth.logout`，必须同时出现。`host`、`reviewed-js` 要求登录组。`lyrics` 可选。
- `routes` 有 1 至 24 条，路由名由 1 至 48 个英文字母、数字、下划线或连字符组成。每条包含精确小写 DNS 主机 `host`、`GET` 或 `POST` 方法 `method`、路径前缀 `prefix` 和非空 `operations`。仅列已声明的能力。路径以 `/` 开头，最长 512 字节，只用英文字母、数字和 `._~/-`。除根路径外，禁止空段、`.` 或 `..` 段。请求路径应与前缀相等或落在其子路径内。
- 公开路由省略 `credential`。非 host 的 `auth.advance` 必须单独使用 `exchange` 路由。需要账号时可按实际用途声明 `bearer` 或 `signature`。仅 host 的原生路由可按[示例](../assets/host/config.json)合并操作。
- `mediaHosts` 有 1 至 24 项。`artworkHosts` 可另列最多 24 项。两者支持精确主机和 `*.example.org` 形式的子域名，后者不包含根域名。仅使用 HTTPS，不带账号、端口或片段。音频限媒体列表，封面可用两份列表。

## 只读网关

[网关配置示例](../assets/gateway/config.json)中的域名仅作占位。将每条路由的 `host` 和 `prefix` 换成获准访问的实际主机和完整路径。每个操作只配一条路由，每条路由仅含一个操作，方法固定为 HTTPS GET。禁止凭证、登录、歌单和代码模块。服务需直接返回 HTTP 200 和 UTF-8 JSON，每条响应不超过 1 MiB。宿主不跟随重定向，不处理追加请求或会话保存指令。

| 操作 | 按示例发出的请求 | 成功响应 |
| --- | --- | --- |
| `search` | `/search?q=demo&offset=0&limit=20` | `{"tracks":[{"id":"1","title":"Song","artist":"Demo","duration":30}]}` |
| `playback.resolve` | `/resolve?id=1` | `{"url":"https://media.example.org/1.mp3","duration":30,"preview":true}` |
| `lyrics`（可选） | `/lyrics?id=1` | `{"lrc":"[00:00.00]Song"}` |

刷新播放地址时仍只传 `id`。如果没有歌词接口，同时删除 `lyrics` 能力和对应路由。返回字段应遵守下表的约束。

## 模块动作与返回值

输入字段均为字符串。`offset`、`limit` 等用十进制字符串，输出的 `duration`、`nextOffset` 使用 JSON 数字。失败返回 `{"error":"login"}`、`{"error":"denied"}` 或 `{"error":"unavailable"}`。

| 操作 | 输入 | 成功结果 |
| --- | --- | --- |
| `search` | `query, offset, limit` | `tracks`，可带递增的 `nextOffset`，数量不超过 `limit`，本页 ID 唯一 |
| `playback.resolve` | `id, refresh`，刷新为 `"1"` | `url, duration`，可附 `preview` 布尔值与对齐实际音频的 `lrc`，试听必须标明 |
| `lyrics` | `id` | `lrc`，UTF-8 最多 256 KiB |
| `library.playlists` | `offset, limit` | `playlists`，每项有 `id, title`，可带 `artwork`，可分页 |
| `library.tracks` | `id, offset, limit` | `tracks`，可分页。两项歌单操作每页最多 50 条 |
| `auth.begin` | 空对象 | `transaction` 加 WASM 的 HTTPS `url` 或 JS 的 Base64 PNG `image` |
| `auth.advance` | `transaction` | `status` 取 `waiting`、`scanned`、`expired`、`success`。成功前必须有可保存的有效会话 |
| `auth.logout` | 空对象 | WASM 返回空对象。受审 JS 由宿主终止进程并清理本地会话 |

单曲 `id` 非空、无首尾空白，最多 256 字节。`title`、`artist` 非空，选填 `album`，均最多 512 字节且无控制字符。`duration` 为秒，范围 `(0, 86400]`。`artwork` 可选。例子如下。

```json
{"tracks":[{"id":"demo","title":"Sample","artist":"Example","duration":30}]}
```

## WASM 模块

使用 [Go 示例](../assets/wasm/protocol/main.go)的 `go.mod` 和 `protocol/` 结构，目标为 `wasip1/wasm`。每个模块声明 `var provider string`，打包时注入 `main.provider`。每个入包模块都应响应 `probe` 并返回 `{"abi":2,"provider":"plugin.app.example.sample"}`，将示例值替换为注入值。

每次启动从标准输入读取一个对象，标准输出只写一个结果。可直接返回最终结果，也可以先请求宿主代发。例如下面是搜索的第一轮输入与输出。

```json
{"op":"search","data":{"input":{"query":"demo","offset":"0","limit":"20"},"responses":[],"state":""}}
```

```json
{"requests":[{"route":"catalog","path":"/v1/search","query":{"query":"demo","offset":"0","limit":"20"}}]}
```

宿主按请求顺序返回 `responses`，每项含 `status`、`text` 和可选 `location`。同一操作收到原 `input` 和上轮可选的字符串 `state`。`POST` 请求可带 JSON 文本 `body`。不自动跟随跳转。最多调用模块 6 轮，合计最多 12 个请求，每批最多 6 个，单条响应文本最多 1 MiB。每轮输入输出各限 4 MiB。示例的第二轮可用上面的曲目 JSON 作为 `text`，离线回放不需要真实服务。

从技能目录执行 `(cd assets/wasm && go test ./...)` 可跑[离线回放用例](../assets/wasm/protocol/main_test.go)。示例把 HTTP 401 映射为需要登录，403 映射为拒播，保留分页、专辑和试听标记。对接真实服务时应按上游定义调整映射，并同时更新 `config.json` 的主机、路径及示例 `mediaOK` 的媒体域名检查。这个测试覆盖 Go 协议逻辑，编译出的 WASM 还需单独在目标解释器探测和回放。

宿主只消费已解析的媒体地址。下载遇到重定向时会带 `refresh: "1"` 再次解析，返回的时长须与首次一致。单次音频下载上限为 32 MiB，宿主检查 MP3、WAV、FLAC 或 M4A 的 MIME 类型和文件头。

登录来源增加 `credential/`。`auth.advance` 最多发出一条交换请求，宿主把响应正文交给凭证模块的 `exchange`，输入为 `data.text`，输出含 `status`，成功时提供 `token`。协议模块只见状态。宿主按来源和范围管理钥匙串，按路由注入 Bearer 或调用凭证模块 `sign`，传入 `op, url, body, token`，返回 32 至 128 位十六进制 `signature`。避免在日志、样例和回放中保存真实凭证。

## 受审 JS 模块

[adapter.cjs](../assets/reviewed-js/adapter.cjs) 是宿主注入 `crypto` 和 `fetch` 的函数体。返回工厂 `saved => async (op, input) => result`，`probe` 回复 `{"abi":3,"provider":"plugin.<清单 ID>"}`。打包器会将源文件中的 `__VN_MANIFEST_ID__` 替换为实际清单 ID。将依赖和许可证一并编入单文件，使用宿主提供的 `fetch`，每条请求都要匹配当前操作、主机、方法和路径。不要依赖外部包目录、Cookie、重定向或直接联网。

扫码图使用 16 至 1024 像素的正方形 PNG，解码后不超过 256 KiB。登录成功时随 `status` 返回用于钥匙串的 `saved` 字符串，最多 64 KiB。已连接时非授权动作可更新会话。仅在获准的隔离环境验证账号流程。示例通过探测并不代表已实现登录、续期或歌单同步。
