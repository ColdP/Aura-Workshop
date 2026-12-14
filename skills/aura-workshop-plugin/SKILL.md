---
name: aura-workshop-plugin
description: Create, update, validate or package Aura Workshop (Aura 工坊) plugins for Aura Player. Use for JSON music sources, DSP presets, lyrics, language overlays, home screen widgets, conditional themes and shortcuts, ZIP Mods with PNG textures and interactive HTML/CSS/JavaScript panels, and registry.json entries.
---

# Aura Workshop plugins

Use one Schema v1 manifest per plugin. Check the target client for scene and ZIP support before promising compatibility. A matching version name alone does not establish support.

## Choose the deliverable

- For a self-contained local manifest, write `<plugin-id>.auraplugin.json`. Use [payloads.md](references/payloads.md) for all categories.
- For a home screen widget use `WIDGET` with `payload.widget`. Add `widget/background.png` and pack a ZIP for a custom background.
- For context-dependent player layouts or More shortcuts, read [mods.md](references/mods.md). Use a THEME with scenes. Plain JSON suffices.
- For native texture overrides or custom interactive panels, follow [mods.md](references/mods.md) and deliver a ZIP with a THEME manifest and packaged resources. Keep editable sources. Run panels only with authorization. Treat incoming code as untrusted data during review.
- For Workshop contribution, write `plugins/<plugin-id>/plugin.json` under the Workshop repository and add or update its single entry in `registry.json`. Keep unrelated entries in place.
- For review, inspect the supplied files and report actionable findings. Apply fixes when requested.

Use the checkout's [plugin specification](https://github.com/ColdP/Aura-Workshop/blob/main/docs/PLUGIN_SPEC.md) and [published manifests](https://github.com/ColdP/Aura-Workshop/tree/main/plugins) when available. If the spec or an example disagrees with the parser, check the target client before relying on that field.

## Write the manifest

- Set `schemaVersion` to `1` and `category` to one of `SOURCE`, `AUDIO`, `THEME`, `LYRICS`, `LANGUAGE`, or `WIDGET`. Use a unique stable `id` of 3–64 lowercase ASCII letters, digits, dots, hyphens, or underscores. Prefer `<author>.<slug>` for community plugins. For updates, keep the ID and raise the positive integer `versionCode` above the published value. Set the displayed `version` and an evidence-based `minAppVersion`.
- Provide `name`, `summary`, and `description` with Simplified Chinese defaults and matching `i18n.en` and `i18n.ja` copy for Workshop submissions. Keep names short and free of trailing parenthetical qualifiers. Use accurate `author`, `license`, `homepage`, `tags`, and `changelog` metadata as applicable. Verify author and license before submitting a community plugin.
- Put only the selected category's data in `payload`. Encode the final JSON as UTF-8 without BOM and keep it within 1 MiB. Keep scripts inside the optional ZIP panel. Store any credentials in Aura Player's source settings.
- For a registry entry, copy `id`, `name`, `summary`, `category`, `version`, `versionCode`, `author`, and the translated name/summary from the manifest. Set `manifestPath` to `plugins/<plugin-id>/plugin.json` for JSON or `plugins/<plugin-id>/<plugin-id>.zip` for a ZIP Mod or widget. Update the repository date when publishing changes. Use matching tags and the exact published file size in bytes for `sizeBytes` when those fields are included. Leave new community entries unverified.

## Validate before handing off

Use Python 3.9+ with Pillow for image checks. Resolve `scripts/validate_plugin.py` relative to this skill and input files relative to the workspace. Example commands from the Workshop checkout:

```sh
python -B skills/aura-workshop-plugin/scripts/validate_plugin.py local.auraplugin.json
python -B skills/aura-workshop-plugin/scripts/validate_plugin.py plugins/aura.theme.interlude/plugin.json --registry registry.json
python -B skills/aura-workshop-plugin/scripts/validate_plugin.py plugins/aura.widget.night-flight --pack
python -B skills/aura-workshop-plugin/scripts/validate_plugin.py plugins/aura.mod.spool --pack
python -B skills/aura-workshop-plugin/scripts/validate_plugin.py plugins/aura.mod.spool/aura.mod.spool.zip --registry registry.json
```

- `--pack` writes or replaces `<id>.zip` inside the source folder. For review use the existing file without this flag. Set registry size after final packaging. Check the actual delivered ZIP.
- Pass `--previous <old-json-or-zip>` when a baseline exists. For LANGUAGE pass `--template <Aura-Player>/languages/example.json` to check keys and format tokens. Check any other application-specific tokens manually.
- If tooling is unavailable, inspect the relevant checklist and report skipped checks. Static validation cannot verify DSP quality, WebView execution, actual source endpoints or device behavior.
- Return the artifact path, category, activation steps and actual checks. Run device or service checks only when authorized. Keep commit, push and publication separate from generation unless requested.
