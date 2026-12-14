# Aura 工坊插件设计规范 (Schema v1)

本文档定义了 **Aura 工坊 (Aura Workshop)** 仓库索引（`registry.json`）与插件清单（`plugin.json` / `.auraplugin.json`）的完整数据结构、参数约束与运行时行为规范。

---

## 1. 安全与设计原则

1. **清单与 Mod**。清单采用 UTF-8 JSON，最大 1 MiB。ZIP 可额外包含原生材质和用户主动打开的脚本面板。禁止 DEX、原生库和外链跳转。
2. **严格边界校验**：所有数值参数（如 EQ 频点、增益、Q 值、挖孔光环描边宽度与透明度）均在导入与启用阶段经过客户端边界校验，非法插件将被拒绝加载。
3. **非侵入式选项注册与无损生命周期**：
   - **永不静默覆盖**：所有类型的插件在工坊中启用时，**仅向 Aura 对应原生设置页注册可选项**，不会自动替换用户现有的界面主题、歌词风格、语言、音效预设或首页内容来源；支持同时启用多个同类插件并在设置中自由切换。
   - `AUDIO` 插件启用时注入带有 `workshop:<pluginId>:<presetId>` 命名空间的预设（保留当前已选预设不变）；停用或卸载时自动清理对应预设，不污染用户自建预设。
   - `THEME` 插件启用后在「设置 → 正在播放界面 → 界面主题」新增可选项；仅当用户主动选中时应用并保存原配置快照，切回内置主题或停用时自动还原。
   - `LYRICS` 插件启用后在「设置 → 正在播放界面 → 歌词主题」与「设置 → 歌词 → 大模型歌词翻译 → 工坊译词风格预设」新增可选项；仅当用户主动选中时应用并保存快照，停用时自动还原。
   - `LANGUAGE` 插件启用后在「设置 → 外观 → 语言」下拉菜单新增可选项；仅当用户主动选中时激活运行时叠加层（Overlay），切回内置语言或停用时立即还原。
   - `SOURCE` 插件启用后在云端设置、首页/云端内容来源与全局搜索新增入口与可选项，不自动接管用户当前首页。

---

## 2. 云端仓库索引规范 (`registry.json`)

仓库根目录必须提供 `registry.json`，结构如下：

```json
{
  "schemaVersion": 1,
  "repository": {
    "id": "official-aura-workshop",
    "name": "Aura 官方插件仓库",
    "description": "Aura Player 官方维护的音效、主题、歌词与语言插件源",
    "homepage": "https://github.com/ColdP/Aura-Workshop",
    "maintainer": "ColdP",
    "updatedAt": "2026-12-13"
  },
  "plugins": [
    {
      "id": "aura.dsp.harman-studio",
      "name": "哈曼曲线与监听调校",
      "summary": "内置哈曼 2018 头戴、2019 入耳与近场监听 3 套参量均衡器预设",
      "category": "AUDIO",
      "version": "1.0.0",
      "versionCode": 1,
      "author": "Aura Team",
      "verified": true,
      "sizeBytes": 2840,
      "tags": ["PEQ", "哈曼", "监听"],
      "manifestPath": "plugins/aura.dsp.harman-studio/plugin.json"
    }
  ]
}
```

### 字段说明

- `schemaVersion` (`Int`, 必填)：固定为 `1`。
- `repository.name` (`String`, 必填)：仓库显示名称。
- `plugins[].id` (`String`, 必填)：唯一标识，仅允许小写字母、数字、点号 `.`、连字符 `-` 与下划线 `_`，长度 3~64。推荐格式 `aura.<category>.<slug>` 或 `<author>.<slug>`。
- `plugins[].manifestPath` (`String`, 必填)：相对于 `registry.json` 的相对路径，或完整的 `https://` URL。
- `plugins[].versionCode` (`Int`, 必填)：严格递增的正整数，客户端据此判断是否存在可用更新。

---

## 3. 插件清单规范 (`plugin.json` / `.auraplugin.json`)

```json
{
  "schemaVersion": 1,
  "id": "aura.dsp.harman-studio",
  "name": "哈曼曲线与监听调校",
  "summary": "一句话简介（建议不超过 60 字）",
  "description": "完整功能介绍、适用耳机/场景说明与注意事项",
  "category": "AUDIO",
  "version": "1.0.0",
  "versionCode": 1,
  "minAppVersion": "1.0.0",
  "author": "Aura Team",
  "license": "AGPL-3.0-or-later",
  "homepage": "https://github.com/ColdP/Aura-Workshop",
  "changelog": "初始版本发布",
  "tags": ["PEQ", "哈曼"],
  "i18n": {
    "en": {
      "name": "Harman & Studio Tuning",
      "summary": "3 parametric EQ presets for Harman OE/IE and studio monitoring"
    },
    "ja": {
      "name": "ハーマン＆スタジオチューニング",
      "summary": "ハーマン曲線とスタジオモニター向けの3つのPEQプリセット"
    }
  },
  "payload": {}
}
```

> `i18n` 为可选字段，支持 `en`、`ja` 等语言代码，客户端会根据当前语言自动选择本地化的 `name`、`summary` 与 `description`。

---

## 4. 各分类 `payload` 详细规范

### 4.0 `SOURCE`（第三方音源导入 — 原生级平台权限）

用于接入第三方音乐服务、自建曲库或自定义解析接口。启用后，音源插件自动获得与原生平台一致的一级入口权限：
- **替换首页内容**：可在「设置 → 云端 → 通用 → 首页内容」中选择该插件，直接接管 App 首页展示每日推荐、热门榜单、账号卡片与曲库检索。
- **替换或并列云端页**：可在「设置 → 云端 → 通用 → 云端内容显示」中单独展示音源内容。「全部显示」会列出每个已启用音源的入口，点入即可浏览其内容。推荐歌单和排行榜使用 Aura 的通用歌单详情页。
- **独立云端设置 Tab**：自动在「设置 → 云端」顶部 `SoftGlassHeaderTabs` 中生成独立分页。
- **全局搜索直达**：自动在全局搜索顶部出现「工坊音源」分段 Tab，支持实时搜歌与一键播放。

新增平台音源须提供无需自建 API、代理或配套服务的使用方式，自建接入只能作为可选项。稳定版的基础功能以 Aura Player 原生支持的网易云音乐为验收基准，覆盖登录与会话、首页发现、曲库搜索、专辑／歌手／歌单浏览、授权播放与音质选择、歌词、云端收藏同步和授权离线下载。遵守平台的账号权限、地区和授权限制，注明实际能力、预览状态及尚未验证的功能。

客户端内置 `KUGOU_BUILTIN`、`QISHUI_BUILTIN`、`ALIYUN_NAS`、`SUBSONIC`、`WEBDAV` 与通用 `HTTP_JSON` 六种声明式协议执行器：
- 当 `source.mountAsLocal` 为 `true`（或 `capabilities` 包含 `"local_library"`）时，插件可在详情页一键将云盘 / NAS 音频递归同步并**作为本地音乐挂载**至 Aura「本地」音乐库（支持歌曲、专辑、歌手、文件夹浏览、本地搜索与本地歌单），播放时通过 `aura://workshop/<pluginId>` 自动注入 WebDAV Basic/Bearer 鉴权头或实时换取阿里云盘最新签名直链。

```json
"payload": {
  "source": {
    "providerId": "http-json-bridge",
    "protocol": "HTTP_JSON",
    "builtinApi": false,
    "displayName": "自定义音源",
    "baseUrl": "https://music.example.com",
    "capabilities": ["login", "home", "cloud_hub", "charts", "search", "stream", "artwork"],
    "auth": {
      "type": "BEARER",
      "headerName": "Authorization"
    },
    "fields": ["baseUrl", "token"],
    "endpoints": {
      "searchPath": "/api/search?q={query}",
      "homePath": "/api/recommend",
      "chartsPath": "/api/charts",
      "streamUrlTemplate": "{baseUrl}/api/stream/{id}",
      "resultPath": "data.items",
      "fieldMap": {
        "id": "id",
        "title": "title",
        "artist": "artist",
        "album": "album",
        "durationMs": "durationMs",
        "artworkUrl": "artwork",
        "streamUrl": "streamUrl"
      }
    }
  }
}
```

- [酷狗音乐](../plugins/aura.source.kugou-music/plugin.json)需要支持 `KUGOU_BUILTIN` 的客户端。使用 `builtinApi: true`，`fields` 为 `["baseUrl", "token"]`，`auth.type` 为 `BEARER`。访客可浏览首页、榜单和歌单，在全局搜索中查找单曲、专辑、歌手与歌单，并可设为默认云端搜索源，播放公开曲目并按录音哈希匹配歌词。支持酷狗账号直连的客户端可预览扫码登录、会员状态、账号授权播放、读取云歌单和同步「我喜欢」。HTTPS 自建服务可以作为可选接入方式。直连离线下载尚未接入，支持独立下载授权的可选服务可提供离线下载。参见[酷狗接入说明](../plugins/aura.source.kugou-music/README.md)。
- 可选自建服务使用 `GET /song/url?hash=<32 位十六进制值>&quality=128`，响应为 `{"url":"https://…"}` 或 `{"url":["https://…"]}`。令牌用于自建服务的请求。曲库、首页和歌词始终直连酷狗，媒体地址需可直接访问。自建服务的音质偏好支持 `128`、`320` 和 `flac`，实际音质和可播范围由服务决定，移动网络仍受 Aura 的音质上限约束。
- `protocol`：`KUGOU_BUILTIN`（酷狗音乐直连，账号功能取决于客户端版本）| `QISHUI_BUILTIN`（汽水音乐官方网页登录直连 + 可选自建 API 覆盖）| `SUBSONIC`（OpenSubsonic REST API，自动支持 `/rest/getRandomSongs.view` 首页发现）| `WEBDAV`（标准 PROPFIND 目录浏览）| `HTTP_JSON`（通用 JSON 首页推荐、榜单、搜索与流地址模板映射）。
- `builtinApi` (`Boolean`, 可选)：声明为 `true` 时支持零配置直连，自建 `baseUrl` 将自动折叠进「高级：自建 API 服务器」按需开启。
- `source.fields` 与 `source.auth` 同级，声明表单字段名。客户端会读取 `baseUrl`、`username`、`password`、`token`、`rootPath`、`nasRootPath` 等字段名。汽水音乐沿用内置登录。清单中只写字段名，账号信息由用户在客户端填写。
- `auth.type` 支持 `NONE`、`BASIC`、`BEARER`、`HEADER`、`SUBSONIC_QUERY`、`QISHUI_DIRECT`。阿里云盘与 NAS 专用协议 `ALIYUN_NAS` 使用 `MULTI`。
- `endpoints.homePath` / `endpoints.chartsPath`（可选）：用于填充接管后的「首页」与「云端」页面推荐流与榜单区块。
- `endpoints.searchPath` 支持 URL 编码后的 `{query}`；`resultPath` 使用点号路径（如 `data.items`）定位歌曲数组；`fieldMap` 映射每条结果的字段。
- HTTP JSON 搜索可在 `pagedSearchPath` 声明分页，保留 `searchPath` 用于兼容旧版；也可直接在 `searchPath` 中声明分页，例如 `/api/search?q={query}&offset={offset}&limit={limit}`。Aura 从 `offset=0` 开始，每次请求 40 条。接口应保持结果顺序、返回稳定且唯一的歌曲 ID，并在末页返回剩余条目。Subsonic 使用 `search3` 的 `songOffset` 分页。
- HTTP JSON 的 `homePath`、`chartsPath` 和 `searchPath` 使用相同的歌曲数组映射。响应中的相对播放和封面地址以配置的服务地址为基准。搜索、首页与同源播放请求共用 Basic、Bearer 或自定义请求头配置。跨来源的媒体地址应使用服务端提供的签名直链。
- Subsonic 可用 `getLyrics` 提供歌词。WebDAV 可在音频所在目录提供同名 `.lrc` 文件。Aura 通过内置歌词解析和显示链路处理这些歌词。
- **命名规范**：插件名称（`name` 及 `i18n.*.name`）应简短直观，**不要包含中英文括号后缀**（如 `(Soda Music)`、`(HTTP JSON)`），以便在顶部 TabRow 与 Mochi Sheet 标题中清晰展示。

---

### 4.1 `AUDIO`（音效调校）

在 `payload` 中提供 `presets` 数组（1~8 个预设），每个预设遵循 Aura DSP 引擎的参数边界：

```json
"payload": {
  "presets": [
    {
      "id": "harman_oe_2018",
      "name": "哈曼头戴 2018",
      "description": "适度低频下潜与自然中高频过渡",
      "dsp": {
        "bypass": false,
        "preampDb": -2.5,
        "width": 1.04,
        "crossfeed": 0.05,
        "saturation": 0.0,
        "thresholdDb": -12.0,
        "ratio": 1.0,
        "attackMs": 20.0,
        "releaseMs": 160.0,
        "bands": [
          { "frequency": 85.0, "gainDb": 3.0, "q": 0.707, "type": "LOW_SHELF" },
          { "frequency": 240.0, "gainDb": -1.2, "q": 0.9, "type": "PEAK" },
          { "frequency": 3000.0, "gainDb": 2.4, "q": 1.1, "type": "PEAK" },
          { "frequency": 9500.0, "gainDb": 1.2, "q": 0.707, "type": "HIGH_SHELF" }
        ]
      }
    }
  ]
}
```

**DSP 参数校验边界**：
- `bands`：最多 `8` 段；`frequency` ∈ `[20, 20000]`；`gainDb` ∈ `[-9.0, 6.0]`；`q` ∈ `[0.3, 3.0]`；`type` ∈ `{"PEAK", "LOW_SHELF", "HIGH_SHELF"}`
- `preampDb` ∈ `[-18.0, 0.0]`
- `width` ∈ `[0.5, 1.4]`
- `crossfeed` ∈ `[0.0, 0.3]`
- `saturation` ∈ `[0.0, 0.25]`
- `thresholdDb` ∈ `[-30.0, -3.0]`，`ratio` ∈ `[1.0, 4.0]`，`attackMs` ∈ `[1.0, 100.0]`，`releaseMs` ∈ `[30.0, 1000.0]`

---

### 4.2 `THEME`（界面主题）

在 `payload` 中可组合配置 `nowPlaying`、`cutoutRing` 与 `scenes`，至少提供一项。静态主题示例：

```json
"payload": {
  "nowPlaying": {
    "playerTheme": "AURORA_BLUR",
    "playerColorTheme": "FOLLOW_APP",
    "glowProgressStyle": "HYPER",
    "lyricTheme": "STREAMING_SHADOWS",
    "weatherEnabled": false,
    "weatherStyle": "RAIN",
    "weatherDensity": 100,
    "weatherOpacity": 55
  },
  "cutoutRing": {
    "colorMode": "FOLLOW_COVER",
    "customColor": "#FF6E92D8",
    "strokeWidthDp": 3.0,
    "opacityPercent": 100,
    "glowEnabled": true
  }
}
```

可用枚举值：
- `playerTheme`：`AURORA` | `AURORA_BLUR` | `BLUR` | `COLOR` | `FULLSCREEN` | `MATERIAL` | `ONE`
- `playerColorTheme`：`FOLLOW_APP` | `LIGHT` | `DARK`
- `glowProgressStyle`：`OFF` | `HYPER` | `ONE`
- `lyricTheme`：`BLUR` | `DEEP_STAR_SEA` | `AFTERGLOW_SHORE` | `STREAMING_SHADOWS` | `LIGHT_YEAR_DRIFT` | `NEON_CITY` | `WIND_LETTER` | `STAR_MOON` | `LIME_SODA` | `MONET_GARDEN` | `FADED_FILM` | `TOKYO_CITYSCAPE`
- `weatherStyle`：`RAIN` | `SNOW` | `SLEET` | `DRIZZLE` | `STORM` | `MIST` | `CLOUD` | `SUN` | `STARS` | `OFF`
- `cutoutRing.colorMode`：`FOLLOW_THEME` | `FOLLOW_COVER` | `CUSTOM`

#### 播放场景与快捷操作

[幕间](../plugins/aura.theme.interlude/plugin.json) 是完整示例。仅在用户选中主题后，播放器才按数组顺序采用首个匹配场景。未命中时沿用基础设置。场景外观仅影响渲染，不写入用户偏好。背屏按自身方向和原有跟随设置解析。旧版客户端无法安装只含场景的主题。

```json
{
  "scenes": [
    {
      "when": { "minSeconds": 600 },
      "appearance": { "playerTheme": "MATERIAL", "showAudioInfo": false },
      "shortcuts": [{ "seekSeconds": -15 }, { "speedPercent": 125 }]
    },
    { "when": { "dark": true }, "shortcuts": [{ "sleepMinutes": 20 }] }
  ]
}
```

- 每个主题允许 1–16 个场景。每个场景至少提供一个外观字段或快捷操作。省略或留空 `when` 仅允许在末项。未知场景字段、错误类型和越界值会导致导入失败。
- `when` 内条件须同时满足。`source` 为 `LOCAL`、`CLOUD` 或 `WORKSHOP`，工坊来源优先归类。`artist` 为 1–80 字符的歌手名子串，忽略大小写。`minSeconds` 为 1–86400 的整数，按曲目元数据判断，时长未知时不匹配。`landscape` 与 `dark` 为布尔值，分别对应横屏和系统深色模式。
- `appearance` 支持上面的 `playerTheme`、`playerColorTheme`、`glowProgressStyle`，另支持布尔值 `showVolume`、`showAudioInfo`、`immersiveLyrics`。各布局沿用原生显示限制。
- `coverTheme` 可选 `SQUARE`、`COVERFLOW`、`TILED`。`coverAnimation` 可选 `DEFAULT`、`CARD`、`BLUR`、`COVER`、`PAGE`、`STACK`、`VERTICAL_FLIP`、`HORIZONTAL_FLIP`。`materialBackground` 可选 `MATERIAL`、`BLUR`、`AURORA`、`AURORA_BLUR`。
- `shortcuts` 最多 4 项，按顺序去重。每项仅含一个整数。相对跳转 `seekSeconds` 为 −120 至 120 且非零，倍速百分比 `speedPercent` 为 50–200，定时关闭 `sleepMinutes` 为 1–120。播放器在「更多」顶部生成原生按钮，仅响应用户点按。切换主题不会撤销已点按的倍速或定时。

---

### 4.3 `LYRICS`（歌词视觉与 AI 翻译）

```json
"payload": {
  "translationStylePrompt": "请使用凝练优美的现代诗意中文进行歌词翻译，兼顾韵律与原意，避免生硬直译。",
  "lyricTheme": "WIND_LETTER"
}
```

- `translationStylePrompt` (`String`, 可选，最长 1000 字符)：注入到 AI 歌词翻译的自定义风格提示词中。
- `lyricTheme` (`String`, 可选)：同步搭配的歌词界面视觉主题。

---

### 4.4 `LANGUAGE`（语言包与文案扩展）

```json
"payload": {
  "locale": "zh-Hant",
  "strings": {
    "settings": "設定",
    "audio_effects": "音效",
    "aura_workshop": "Aura 工坊"
  }
}
```

- `strings` (`Object<String, String>`, 必填，最多 4000 条)：键名与 Aura Player `languages/example.json` 保持一致，启用后实时叠加到全局 `tr()` 文案查找表。

### 4.5 `WIDGET`（桌面小部件）

`category` 为 `WIDGET`，仍使用清单 schema 1。Android 提供一个 4×2 原生小部件宿主。用户为每个实例选择已启用的插件。停用或卸载后，已添加的小部件显示重新选择入口。

`payload.widget` 支持以下字段，均可省略。

| 字段 | 格式 |
| --- | --- |
| `background`、`foreground`、`accent` | `#RRGGBB`，依次控制背景、文字与强调色 |
| `showArtwork`、`showProgress` | 布尔值，默认都为 `true` |
| `subtitle` | `ARTIST` 显示歌手，`UP_NEXT` 显示下一首，`QUALITY` 显示音质。缺少对应信息时显示歌手 |
| `actions` | 1 至 3 个不重复的按钮，支持 `PREVIOUS`、`PLAY_PAUSE`、`NEXT`、`FAVORITE`。默认显示上一首、播放或暂停、下一首 |

纯 JSON 使用背景色。需要自带背景时，ZIP 内放根清单 `plugin.json` 和 `widget/background.png`。背景上限为 1024 × 512 像素，按居中裁切显示。可参考[夜航清单](../plugins/aura.widget.night-flight/plugin.json)和[小部件生成规范](../skills/aura-workshop-plugin/references/payloads.md#widget)。

---

## 5. ZIP Mod v1

[卷带源码](../plugins/aura.mod.spool/) 展示了一个磁带机面板。用 Python 3.9 或更新版本（含图片时需要 Pillow）从仓库根目录执行 `python pack_mod.py plugins/aura.mod.spool`，在插件目录得到同名 ZIP。索引的 `manifestPath` 指向 ZIP，`sizeBytes` 取最终压缩包大小。清单、索引的 ID、分类、版本号必须一致。旧客户端不支持此格式。

### 目录与生命周期

根目录放 `plugin.json`。沿用 schema 1 和 `category: THEME`，并在 `payload` 中设置整数 `modVersion` 为 1。至少包含一张原生材质或 `panel/index.html`。原有静态设置和场景均可一起使用。其他类别也可只将清单放入 ZIP。

- `textures/player.png`、`mini.png` 和 `rear.png` 在对应的原生背景上按比例裁切覆盖。透明度由图片决定。背屏纯黑或息屏模式不加载背屏图。
- `textures/settings.png` 替换主工具栏独立和组合按钮以及首页侧边栏的设置图标。建议使用透明方形 PNG。旧版客户端会拒绝不认识的资源路径。
- `textures/play.png`、`pause.png`、`next.png` 和 `previous.png` 作用于使用通用 PlayerButton 的控件。保留原点击范围与无障碍描述。请使用方形透明 PNG。
- 启用后可从播放器「更多」打开独立面板。可同时启用多个面板。仅选中的界面主题提供原生材质。关闭面板会销毁页面，已执行的原生播放操作继续生效。
- ZIP 最多 8 MiB、96 项，展开后合计最多 16 MiB。每个资源最多 4 MiB，图片单边最多 4096 像素，总计最多 1200 万像素。文件路径最长 160 字符。使用英文、数字、短横线、下划线和正斜线，不嵌套外层目录。

### 自定义面板

从 `panel/index.html` 引用包内独立 JS、CSS、PNG、JPG、WebP 或 WOFF2。使用相对路径。禁止内联脚本、内联样式和外部依赖。宿主限制网络加载、文件访问和页面跳转，不向脚本暴露 Android 对象。面板仍能运行作者的 JavaScript 并读到当前曲目信息，请审核脚本后再打开。

宿主向可见页面发送 JSON 字符串消息。曲目令牌 `track` 在本次打开期间标识当前曲目，换曲会改变。其余字段有 `language`、`title`、`artist`、`album`、`playing`、`speed`、毫秒数 `position` 和 `duration`。用 `textContent` 显示曲目信息。

```js
window.addEventListener("message", event => {
  const state = JSON.parse(event.data)
  if (state.type === "aura.state") document.querySelector("h1").textContent = state.title
})
```

在主页面用链接触发原生动作，例如 `<a href="aura-mod://toggle">播放或暂停</a>`。须由 WebView 识别到用户手势。支持 `toggle`、`previous`、`next`、`seek/30000`（绝对毫秒）、`speed/125`（50–200 的整数百分比）和 `sleep/30`（1–120 分钟）。脚本可以自定义控件、组合播放状态和临时数据，不能在后台定时发出这些指令。

## 6. 审核与发布检查清单

- [ ] 所有 JSON 均通过语法校验且编码为 UTF-8（无 BOM）
- [ ] `registry.json` 中的 `id`、`version`、`versionCode` 与对应 `plugin.json` 完全一致
- [ ] `AUDIO` 预设均满足 DSP 参数范围且不存在削波风险（建议合理设置负 `preampDb`）
- [ ] 未包含侵权素材、恶意链接或与 Aura Player 无关的内容
