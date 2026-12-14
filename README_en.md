# Aura Workshop

[简体中文](README.md) | [Plugin Specification (ZH)](docs/PLUGIN_SPEC.md)

**Aura Workshop** is the official cloud plugin and preset repository for [Aura Player](https://github.com/ColdP/AuraPlayer). Using lightweight, declarative JSON plugin manifests, creators can safely extend Aura Player's DSP audio tuning, Now Playing & Cutout Ring themes, AI lyric translation styles, and live UI language overlays.

---

## Create plugins with an agent

Copy the entire [aura-workshop-plugin](skills/aura-workshop-plugin/SKILL.md) directory into your agent’s skills folder, including `scripts` and `references`. Validation and packaging use Python 3.9+ and require Pillow for images. Scenes and ZIP Mods require a compatible player build.

> Use `$aura-workshop-plugin` to create a ZIP Mod with a 15-second rewind shortcut for long tracks and a cue-point panel. Deliver and validate the importable file.

## Highlights

- **Workshop Widgets**. Import and enable [Night Flight](plugins/aura.widget.night-flight/aura.widget.night-flight.zip), then select Add to Home in the plugin details. Each desktop widget can use a different plugin. Requires a client with `WIDGET` support.
- **[KuGou Music](plugins/aura.source.kugou-music/plugin.json)**. Import in a build with `KUGOU_BUILTIN`, enable it and select it in cloud settings for Home or Cloud. Search songs, artists, albums and playlists, play public tracks and load lyrics. Client builds with direct KuGou account support offer a preview of QR sign-in, membership status, cloud playlists and Favorites sync.
- **JSON and ZIP Mods**. ZIP packages can include native PNG textures and interactive HTML, CSS and JavaScript panels. Import [Spool](plugins/aura.mod.spool/aura.mod.spool.zip), open its panel from More and select the matching theme to apply textures and the settings icon. Only open panels from authors you trust.
- **Instant Toggle & Clean Rollback**: Install, enable, disable, or update plugins directly from `Settings -> Cutout Ring -> Aura Workshop`. Disabling theme, lyric, or language plugins restores previous user preferences automatically.
- **Multi-Source & Offline Import**: Built-in support for GitHub Raw and jsDelivr CDN fallback, custom third-party repository URLs, and local `.auraplugin.json` / `.json` / `.zip` file imports.

---

## Plugin Categories

| Category | Description |
| --- | --- |
| `SOURCE` | First-class third-party audio sources capable of powering Home & Cloud pages, dedicated Cloud Settings tabs, and Global Search (Soda Music direct login, Subsonic/Navidrome, WebDAV/Alist, custom HTTP JSON APIs) |
| `AUDIO` | Bundles 1–8 validated parametric EQ (PEQ) & DSP audio presets injected into Aura Player's Effects Library |
| `THEME` | Coordinates Now Playing theme, Lyric atmosphere theme, weather particles, and Cutout Ring styling |
| `LYRICS` | Customizes AI lyric translation style prompts and paired lyric visual themes |
| `LANGUAGE` | Provides live runtime UI localization / copywriting overlays without restarting the app |
| `WIDGET` | Home screen widgets | Configure the background, playback information and controls. Each widget can use a different plugin |

---

## Repository Layout

```text
Aura-Workshop/
├── README.md
├── README_en.md
├── docs/
│   └── PLUGIN_SPEC.md
├── registry.json
└── plugins/
    └── <plugin.id>/
        └── plugin.json
```

---

## Official Registry Endpoints

- **GitHub Raw**: `https://raw.githubusercontent.com/ColdP/Aura-Workshop/main/registry.json`
- **jsDelivr CDN**: `https://cdn.jsdelivr.net/gh/ColdP/Aura-Workshop@main/registry.json`

---

## Contributing

1. Review [docs/PLUGIN_SPEC.md](docs/PLUGIN_SPEC.md) for the full `schemaVersion: 1` manifest schema and validation limits.
2. Fork this repository and add `plugins/<your.plugin.id>/plugin.json`.
3. Register the plugin entry in `registry.json` with a matching `id`, `versionCode`, and `manifestPath`.
4. Open a Pull Request describing your plugin and verified Aura Player version.
