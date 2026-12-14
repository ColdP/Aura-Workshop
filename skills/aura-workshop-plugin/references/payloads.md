# Aura Workshop payloads

Use the section for the selected category. These examples show the object that goes in `payload`. For release-specific behavior, inspect `WorkshopModels.kt` and `WorkshopClient.kt` under `app/src/main/java/btm/m/auraplayer/data/` in the target [Aura Player checkout](https://github.com/ColdP/AuraPlayer).

## SOURCE

KuGou requires a client with `KUGOU_BUILTIN`. Follow `plugins/aura.source.kugou-music/plugin.json` and declare `builtinApi: true`, `fields: ["baseUrl", "token"]` and Bearer auth. Guest access includes public streams, lyrics, charts, playlists, albums and artist tracks. The optional resolver handles only `GET /song/url?hash=<32 hex digits>&quality=128` and returns a URL string or array under `url`. The token belongs to that resolver. The client can request `128`, `320` or `flac` and respects the cellular quality cap. Actual playback quality and availability depend on the configured server. The updated client also supports QR sign-in, membership status and read-only cloud playlists through a compatible HTTPS service. Playback depends on the account’s rights, and a separate endpoint must confirm download authorization. See the [KuGou integration contract](../../../plugins/aura.source.kugou-music/README.md).

Choose a protocol the target client already implements. Use `SUBSONIC` for OpenSubsonic servers, `WEBDAV` for PROPFIND directory browsing, and `HTTP_JSON` for a documented JSON API. `QISHUI_BUILTIN`, `KUGOU_BUILTIN` and `ALIYUN_NAS` use provider-specific implementations. For these, start from the corresponding [Workshop manifests](https://github.com/ColdP/Aura-Workshop/tree/main/plugins).

```json
{
  "source": {
    "providerId": "example-music",
    "protocol": "HTTP_JSON",
    "displayName": "示例曲库",
    "baseUrl": "",
    "capabilities": ["search", "stream"],
    "fields": ["baseUrl", "token"],
    "auth": { "type": "BEARER", "headerName": "Authorization" },
    "endpoints": {
      "searchPath": "/api/search?q={query}",
      "pagedSearchPath": "/api/search?q={query}&offset={offset}&limit={limit}",
      "resultPath": "data.items",
      "fieldMap": {
        "id": "trackId",
        "title": "name",
        "artist": "artist",
        "album": "album",
        "durationMs": "lengthMs",
        "streamUrl": "audio",
        "artworkUrl": "cover"
      },
      "streamUrlTemplate": "{baseUrl}/api/stream/{id}"
    }
  }
}
```

- Obtain the actual endpoint, auth scheme, and a sanitized response example from the service contract. The example keys above are illustrative. Include only the capabilities that the protocol, service, and target client support.
- The Aura Player Schema v1 parser reads credential field names from `source.fields`. Move any legacy `auth.fields` array up to `source.fields` so the client displays the relevant inputs. Preserve the ordered field names when migrating an existing plugin. The `auth` object holds `type` and, when applicable, `headerName`. Supported types are `NONE`, `BASIC`, `BEARER`, `HEADER`, `SUBSONIC_QUERY`, and `QISHUI_DIRECT`. The dedicated `ALIYUN_NAS` plugin uses `MULTI` with separate `rootPath` and `nasRootPath` fields. Keep account values out of all plugin fields.
- For HTTP JSON, map the actual array and fields, use stable unique IDs, and pass durations in milliseconds. The client URL-encodes `{query}`. Add `pagedSearchPath` with `{offset}` and `{limit}` when supported, retaining `searchPath` for legacy clients or endpoints. Keep ordering stable and return fewer results on the final page, or an empty page when the total is an exact multiple of the page size.
- Supply a usable stream URL per item or a verified `streamUrlTemplate`. Relative media URLs resolve against the service URL on supporting clients. Use signed URLs for cross-origin media that requires authorization, since the source credentials are scoped to the configured origin. Optional HTTP JSON `homePath` and `chartsPath` use the song mapping from search.
- For WebDAV, use the directory URL and supported file extensions. Offer local library mounting only on a supported mounting protocol and use `mountAsLocal` or the `local_library` capability as applicable.

## AUDIO

Include 1–8 presets with distinct stable IDs. Supply all DSP fields shown below. Adjust the preamp for the combined EQ boosts to leave headroom.

```json
{
  "presets": [
    {
      "id": "soft-treble",
      "name": "柔和高频",
      "dsp": {
        "bypass": false,
        "preampDb": -2.0,
        "width": 1.0,
        "crossfeed": 0.0,
        "saturation": 0.0,
        "thresholdDb": -12.0,
        "ratio": 1.0,
        "attackMs": 20.0,
        "releaseMs": 160.0,
        "bands": [
          { "frequency": 5500, "gainDb": -2.0, "q": 0.707, "type": "HIGH_SHELF" }
        ]
      }
    }
  ]
}
```

Use at most eight bands. Band types are `PEAK`, `LOW_SHELF`, and `HIGH_SHELF`. Valid ranges are 20–20,000 Hz, −9 to +6 dB gain, and Q 0.3–3.0. DSP ranges are preamp −18 to 0 dB, width 0.5–1.4, crossfeed 0–0.3, saturation 0–0.25, threshold −30 to −3 dB, ratio 1–4, attack 1–100 ms, and release 30–1,000 ms.

## THEME

For static themes provide at least one setting in `nowPlaying` or `cutoutRing`. For scenes, shortcuts, native textures or interactive ZIP panels see [mods.md](mods.md). Set only fields that are part of the requested design.

```json
{
  "nowPlaying": {
    "playerTheme": "AURORA_BLUR",
    "playerColorTheme": "FOLLOW_APP",
    "glowProgressStyle": "HYPER",
    "lyricTheme": "STREAMING_SHADOWS",
    "weatherEnabled": true,
    "weatherStyle": "RAIN",
    "weatherDensity": 100,
    "weatherOpacity": 55
  },
  "cutoutRing": {
    "colorMode": "CUSTOM",
    "customColor": "#FF6E92D8",
    "strokeWidthDp": 3.0,
    "opacityPercent": 85,
    "glowEnabled": true
  }
}
```

Use built-in enum values listed in the [plugin specification](https://github.com/ColdP/Aura-Workshop/blob/main/docs/PLUGIN_SPEC.md#42-theme界面主题). Weather density is 20–300 and weather opacity is 10–100. Use `#RRGGBB` or `#AARRGGBB` for a custom ring color, 1–8 dp stroke width, and 20–100 percent opacity.

## LYRICS

Provide a nonblank `translationStylePrompt` up to 1,000 UTF-16 code units, an existing `lyricTheme`, or both. Write the prompt as a translation style and preserve the intended meaning of the lyrics.

```json
{
  "translationStylePrompt": "请使用自然简洁的现代中文，保留原意、换行与叙述视角。",
  "lyricTheme": "WIND_LETTER"
}
```

## LANGUAGE

Use a locale tag and a nonempty string map. The published spec caps the map at 4,000 entries. For each overridden key, preserve the type, count, and positions of format arguments such as `%1$s` and `%2$d`, plus any other application-interpreted tokens. Leave unrelated keys out of a partial overlay. Use the target version's [language template](https://github.com/ColdP/AuraPlayer/blob/main/languages/example.json) as the key inventory.

```json
{
  "locale": "zh-Hant",
  "strings": {
    "settings": "設定",
    "audio_effects": "音效"
  }
}
```

## WIDGET

Use `payload.widget` with the fields below. Each Android home screen instance binds to one enabled plugin. The native host provides a 4×2 player with a track area that opens Now Playing.

| Field | Values |
| --- | --- |
| `background`, `foreground`, `accent` | Opaque `#RRGGBB` colors |
| `showArtwork`, `showProgress` | Booleans. The default is `true` |
| `subtitle` | `ARTIST` (default), `UP_NEXT`, or `QUALITY`. Missing next track or quality falls back to the artist |
| `actions` | One to three distinct actions in display order. `PREVIOUS`, `PLAY_PAUSE`, `NEXT`, `FAVORITE`. The first three are the default |

Plain JSON uses a solid background. To package a custom background, place `widget/background.png` beside the root manifest in a ZIP, at most 1024 × 512 pixels, and run the same validator with `--pack`. The archive accepts those two files. Choose artwork and text colors that remain legible with center cropping. [Night Flight](../../../plugins/aura.widget.night-flight/plugin.json) is a complete sample.
