# 酷狗音乐

导入 [plugin.json](plugin.json)，然后在 Aura 工坊启用插件。访客可搜索、浏览榜单和播放公开曲目。使用账号功能需要搭配包含酷狗账号支持的 Aura Player。

在「云端设置 → 酷狗音乐」选择「酷狗 App 扫码登录」，然后在酷狗 App 确认。默认由 Aura 直连酷狗，服务地址留空即可。登录后可查看会员状态和有效期、请求账号有权播放的音质，以及读取账号的自建和收藏歌单。Aura 的收藏按钮可同步酷狗的「我喜欢」，退出账号后会显示 Aura 的本地收藏。

这版为直连预览。登录、会员播放和云收藏仍需真实账号端到端验证。目前只有实现独立下载授权接口的可选服务会提供离线下载。直连模式尚未接入酷狗的离线下载授权。

## 可选自建服务

账号与歌单接口按 [KuGouMusicApi 的路由](https://github.com/MakcRe/KuGouMusicApi/tree/main/module)接入。服务由用户自行部署或选择。请求使用 HTTPS，登录后的请求通过 Cookie 发送 `userid` 和 `token`，连接配置中的 API 令牌继续使用 Bearer。服务端应要求访问鉴权，避免缓存带账号会话的响应。

| GET 路径 | 请求与响应 |
| --- | --- |
| `/login/qr/key` | `data.qrcode` 返回一次性登录 key |
| `/login/qr/check` | 接收 `key`。`data.status` 为 `0` 时已过期、`1` 等待扫码、`2` 等待确认、`4` 授权成功。授权成功还返回 `data.userid` 和 `data.token` |
| `/user/detail`、`/user/vip/detail` | 返回账号与会员信息 |
| `/user/playlist` | 接收 `page`、`pagesize`，返回账号的自建及收藏歌单 |
| `/playlist/track/all/new` | 接收 `listid`、`type`、`page`、`pagesize`，返回该歌单曲目 |
| `/song/url` | 接收录音 `hash` 和 `quality`，返回可直接播放的 `url` 或 URL 数组 |
| `/song/download` | Aura 单曲下载扩展。接收 `hash`、`quality` 和可用的专辑标识，返回下载授权与媒体地址 |

`/song/download` 需要服务单独实现。服务应对当前账号、录音和音质检查下载权限，获授权后返回 `{"downloadAllowed":true,"quality":"128","codec":"mp3","url":"https://…"}`。可在根对象或 `data` 内返回字段。`quality` 可为 `128`、`320`、`flac`，应与请求一致。媒体地址应能直接取得有效音频，无需任何 Cookie 或 Authorization 请求头。仅提供播放接口的服务可继续用于播放。
