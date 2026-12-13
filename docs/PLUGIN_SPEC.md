# Aura 工坊插件设计规范 (Schema v1)

本文档定义了 **Aura 工坊 (Aura Workshop)** 仓库索引（`registry.json`）与插件清单（`plugin.json` / `.auraplugin.json`）的完整数据结构、参数约束与运行时行为规范。

---

## 1. 安全与设计原则

1. **纯声明式数据**：插件包必须是 UTF-8 编码的 JSON 文件，单文件大小上限为 **1 MB**（支持全量多语言词条包）。禁止包含可执行脚本、DEX、原生库或隐蔽外链跳转。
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
- **替换或并列云端页**：可在「设置 → 云端 → 通用 → 云端内容显示」中单独显示该音源，或在「全部显示」中与网易云 / QQ 音乐并列展示。
- **独立云端设置 Tab**：自动在「设置 → 云端」顶部 `SoftGlassHeaderTabs` 中生成独立分页。
- **全局搜索直达**：自动在全局搜索顶部出现「工坊音源」分段 Tab，支持实时搜歌与一键播放。

客户端内置 `QISHUI_BUILTIN`、`ALIYUN_NAS`、`SUBSONIC`、`WEBDAV` 与通用 `HTTP_JSON` 五种声明式协议执行器：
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
      "headerName": "Authorization",
      "fields": ["baseUrl", "token"]
    },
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

- `protocol`：`QISHUI_BUILTIN`（汽水音乐官方网页登录直连 + 可选自建 API 覆盖）| `SUBSONIC`（OpenSubsonic REST API，自动支持 `/rest/getRandomSongs.view` 首页发现）| `WEBDAV`（标准 PROPFIND 目录浏览）| `HTTP_JSON`（通用 JSON 首页推荐、榜单、搜索与流地址模板映射）。
- `builtinApi` (`Boolean`, 可选)：声明为 `true` 时支持零配置直连，自建 `baseUrl` 将自动折叠进「高级：自建 API 服务器」按需开启。
- `auth.type`：`NONE` | `BASIC` | `BEARER` | `HEADER` | `SUBSONIC_QUERY` | `QISHUI_DIRECT`。
- `endpoints.homePath` / `endpoints.chartsPath`（可选）：用于填充接管后的「首页」与「云端」页面推荐流与榜单区块。
- `endpoints.searchPath`：支持 `{query}` URL 编码占位符；`resultPath` 使用点号路径（如 `data.items`）定位歌曲数组；`fieldMap` 映射每条结果的字段。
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

在 `payload` 中可选择性配置 `nowPlaying` 与 `cutoutRing`：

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

---

## 5. 审核与发布检查清单

- [ ] 所有 JSON 均通过语法校验且编码为 UTF-8（无 BOM）
- [ ] `registry.json` 中的 `id`、`version`、`versionCode` 与对应 `plugin.json` 完全一致
- [ ] `AUDIO` 预设均满足 DSP 参数范围且不存在削波风险（建议合理设置负 `preampDb`）
- [ ] 未包含侵权素材、恶意链接或与 Aura Player 无关的内容
