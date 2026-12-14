# Aura 工坊 (Aura Workshop)

[English](README_en.md) | [插件设计规范](docs/PLUGIN_SPEC.md)

**Aura 工坊** 是 [Aura Player](https://github.com/ColdP/AuraPlayer) 的官方云端插件与预设仓库。通过声明式 JSON 插件包，开发者与社区创作者可以安全、轻量地扩展 Aura Player 的音效调校、播放界面主题、挖孔光环外观、AI 歌词翻译风格与界面语言包。

---

## 用 Agent 创建插件

将 [aura-workshop-plugin](skills/aura-workshop-plugin/SKILL.md) 所在的整个目录复制到 Agent 的技能目录，保留 `scripts` 与 `references`。校验与打包使用 Python 3.9+，含图片时需要 Pillow。播放场景和 ZIP 需要客户端支持对应功能。

> 用 `$aura-workshop-plugin` 生成一个 ZIP Mod，为长节目添加回退 15 秒的快捷操作，并提供可打点回听的面板。交付可导入文件并校验。

## 核心特性

- **工坊小部件**。导入[夜航](plugins/aura.widget.night-flight/aura.widget.night-flight.zip)并启用，在插件详情点「添加到桌面」。每个实例可选择不同插件。需要支持 `WIDGET` 的客户端。
- **[酷狗音乐](plugins/aura.source.kugou-music/plugin.json)**。使用支持 `KUGOU_BUILTIN` 的客户端导入，启用后可在云端设置中切换首页和云端页。支持单曲、歌手、专辑和歌单搜索，以及公开音频与歌词。新版客户端搭配兼容的 HTTPS 自建服务可扫码登录、查看会员状态和读取云歌单。
- **JSON 与 ZIP Mod**。保留 JSON 清单，ZIP 还可携带原生界面 PNG 材质与 HTML、CSS、JavaScript 面板。导入[卷带](plugins/aura.mod.spool/aura.mod.spool.zip)后在播放器「更多」中打开面板，选择同名主题应用材质和设置入口图标。只打开可信作者的面板。
- **即开即用与无损回滚**：在 Aura Player 的「设置 → 挖孔光环 → Aura 工坊」中可一键安装、启用、停用或更新插件；停用主题、歌词或语言包类插件时自动恢复启用前的用户配置。
- **双端仓库源与离线导入**：默认支持 GitHub Raw 与 jsDelivr CDN 镜像自动回退，也支持在客户端中添加第三方仓库源或直接导入本地 `.auraplugin.json` / `.json` / `.zip` 文件。

---

## 支持的插件分类

| 分类 (`category`) | 名称 | 能力说明 |
| --- | --- | --- |
| `SOURCE` | 音源导入 | 原生级第三方音源接入（支持替换首页内容、替换/并列云端页、独立云端设置 Tab 与全局搜索直达；内置汽水音乐官方登录直连、Subsonic / Navidrome、WebDAV / Alist 与通用 HTTP JSON 接口） |
| `AUDIO` | 音效调校 | 打包 1~8 组高精度参量均衡器（PEQ）与空间/动态 DSP 预设，启用后自动注入音效预设库 |
| `THEME` | 界面主题 | 组合配置正在播放页主题、歌词氛围主题、动态天气粒子与挖孔光环视觉方案 |
| `LYRICS` | 歌词视觉 | 提供 AI 歌词翻译风格提示词（Prompt）与歌词界面主题搭配 |
| `LANGUAGE` | 语言与工具 | 提供实时生效的界面文案/语言覆盖包（I18n Overlay），无需重启应用 |
| `WIDGET` | 桌面小部件 | 配置小部件的背景、播放信息和按钮。桌面上的每个实例可独立选择插件 |

---

## 仓库目录结构

```text
Aura-Workshop/
├── README.md                  # 中文说明文档
├── README_en.md               # 英文说明文档
├── docs/
│   └── PLUGIN_SPEC.md         # Aura 工坊插件设计规范 v1
├── registry.json              # 客户端读取的云端插件索引清单
└── plugins/
    └── <plugin.id>/
        └── plugin.json        # 单个插件的完整声明文件
```

---

## 默认订阅地址

Aura Player 客户端内置以下官方仓库地址：

- **GitHub Raw**：`https://raw.githubusercontent.com/ColdP/Aura-Workshop/main/registry.json`
- **jsDelivr CDN（国内推荐）**：`https://cdn.jsdelivr.net/gh/ColdP/Aura-Workshop@main/registry.json`

---

## 如何提交插件

1. 阅读 [插件设计规范 (PLUGIN_SPEC.md)](docs/PLUGIN_SPEC.md)，确认插件 ID、分类、字段格式与参数范围符合要求。
2. Fork 本仓库，在 `plugins/<your.plugin.id>/plugin.json` 下创建插件清单文件。
3. 在根目录的 `registry.json` 的 `plugins` 数组中登记该插件的元数据与 `manifestPath`。
4. 确保所有 JSON 文件均为合法 UTF-8 JSON，且 `versionCode` 随每次更新严格递增。
5. 提交 Pull Request，并在描述中说明插件用途、效果与测试版本。

---

## 许可协议

本仓库中的文档、索引与官方示例插件遵循与 Aura Player 兼容的开源协议发布，第三方贡献插件请在其 `license` 字段中明确声明许可协议。
