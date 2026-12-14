# Scene and ZIP authoring

## Conditional player scenes

Use `THEME` with `payload.scenes` even for a scene-only JSON. Example payload:

```json
{
  "scenes": [
    {
      "when": {"minSeconds": 600},
      "appearance": {"playerTheme": "MATERIAL", "showAudioInfo": false},
      "shortcuts": [{"seekSeconds": -15}, {"speedPercent": 125}]
    },
    {"when": {"dark": true}, "shortcuts": [{"sleepMinutes": 20}]},
    {"appearance": {"coverAnimation": "CARD"}}
  ]
}
```

Use 1–16 ordered rules. All conditions within one rule must match. First match wins, so a dark 10-minute track above gets only the first rule. Place an unconditional rule last. Without a match the player uses its base settings. Scene appearance is temporary. User-initiated speed and timer changes outlive theme changes.

- Conditions support `source` (`LOCAL`, `CLOUD`, `WORKSHOP`), `artist` (1–80 UTF-16 units, case-insensitive substring), `minSeconds` (1–86400, unknown duration fails), `landscape` and `dark` (system dark mode). The last two are booleans.
- Each scene needs a nonempty appearance or shortcuts. Share `playerTheme`, `playerColorTheme`, `glowProgressStyle` with static themes. Add booleans `showVolume`, `showAudioInfo`, `immersiveLyrics`. Use `coverTheme` SQUARE/COVERFLOW/TILED, `coverAnimation` DEFAULT/CARD/BLUR/COVER/PAGE/STACK/VERTICAL_FLIP/HORIZONTAL_FLIP or `materialBackground` MATERIAL/BLUR/AURORA/AURORA_BLUR. Use exact case. Keep weather, lyrics and ring configuration in the static payload.
- Use up to four single-key shortcuts with integer values. `seekSeconds` is relative (−120…120 excluding zero), `speedPercent` is 50…200, `sleepMinutes` is 1…120. The player deduplicates identical shortcuts in order and adds them to More. No automatic actions.

## Mod v1 ZIP

Keep `schemaVersion: 1`, `category: THEME`, and add `"modVersion": 1` inside `payload`. Combine with static settings and scenes if desired. Include a texture or a panel. Pack the contents of the directory, with `plugin.json` at ZIP root. Keep editable assets next to the output.

- `textures/player.png`, `mini.png`, `rear.png` overlay the corresponding backgrounds with center crop. Check ink contrast. Rear black/AOD modes skip the overlay.
- `textures/play.png`, `pause.png`, `previous.png`, `next.png` replace shared PlayerButton icons. Prefer transparent squares. Select the theme in Now Playing to activate textures.
- `textures/settings.png` replaces the settings icon in the standalone and grouped toolbar buttons and the home sidebar. Use a transparent square with contrast on light and dark surfaces. Older ZIP readers reject unknown paths.
- `panel/index.html` registers a user-opened More panel on enablement. Several enabled panels can coexist. Closing it destroys its local state. Use local external CSS and JS files. Other allowed panel files are .png, .jpg, .webp, .woff2 and .html. Use relative URLs. No inline styles, inline handlers, network requests, file access, frames or Android bridges. DEX, native libraries and external dependencies are unsupported.
- Limit names to 160 characters including directories. Use ASCII letters, digits, hyphens and underscores with slash separators and a lowercase extension. Limit the archive to 8 MiB, 96 entries, 16 MiB expanded, 4 MiB per resource, 1 MiB for the manifest, 4096 px per image axis and 12 million pixels total.

## Panel example

Include the following markup in `panel/index.html`. Provide localized labels in JS for the intended audience.

```html
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script defer src="player.js"></script>
<h1></h1>
<a href="aura-mod://toggle">播放或暂停</a>
```

Use `panel/player.js` to receive JSON **strings** posted while the panel is visible. Display metadata as text. Use the opaque track token to clear per-track data when it changes.

```js
window.addEventListener("message", event => {
  const s = JSON.parse(event.data)
  if (s.type !== "aura.state") return
  document.querySelector("h1").textContent = s.title
  document.querySelector("a").textContent =
    ({en: "Play or pause", ja: "再生または一時停止"})[s.language] || "播放或暂停"
})
```

Fields are `language`, `track`, `title`, `artist`, `album`, `position`, `duration`, `playing`, `speed`. Position and duration use milliseconds. Disable seeking for unavailable duration. Speed is a multiplier. Link actions require a user gesture in the main frame. Append one of the following to `aura-mod://`:

- `previous`, `toggle`, `next`
- `seek/30000` for an absolute nonnegative millisecond position. For a relative seek, compute the target from the latest state, clamp to track bounds and update the anchor before the click.
- `speed/125` (integer percent 50–200) or `sleep/30` (integer minutes 1–120).

Inspect JS separately for dynamic actions. Check short and long tracks, pause, switching tracks, gestures and missing duration. Static checks cannot establish WebView behavior. In the Workshop checkout compare `plugins/aura.theme.interlude` and `plugins/aura.mod.spool` for complete examples.
