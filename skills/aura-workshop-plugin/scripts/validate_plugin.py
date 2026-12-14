"""Check an Aura manifest or ZIP, or build a validated Mod from a source folder."""
import argparse
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile

from mod_package import check_assets, pack_bytes, read_package, require, source_files
from payloads import check_payload, text


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Repeated JSON key {key!r}")
        result[key] = value
    return result


def reject(value):
    raise ValueError(f"Invalid JSON constant {value}")


def parse(data):
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)
    require(isinstance(obj, dict), "Expected a JSON object")
    return obj


def manifest(files):
    require("plugin.json" in files, "Missing root plugin.json")
    return parse(files["plugin.json"])


def validate(files, zipped):
    m = manifest(files)
    require(type(m.get("schemaVersion")) is int and m["schemaVersion"] == 1, "Expected schemaVersion 1")
    require(text(m.get("id")) and re.fullmatch(r"[a-z0-9._-]{3,64}", m["id"])
            and m["id"] not in (".", ".."), "Invalid plugin ID")
    require(text(m.get("name"), 80) and text(m.get("version")), "Check name and version")
    require(type(m.get("versionCode")) is int and 1 <= m["versionCode"] <= 2147483647, "Invalid versionCode")
    for key, limit in (("summary", 160), ("description", 2000), ("changelog", 1000)):
        if key in m:
            require(text(m[key], limit), f"Empty or oversized {key}")
    if "tags" in m:
        require(isinstance(m["tags"], list) and all(text(tag) for tag in m["tags"]), "Invalid tags")
    check_payload(m.get("category"), m.get("payload"))
    if m["category"] == "WIDGET" and zipped:
        check_assets(files, widget=True)
    elif "modVersion" in m["payload"]:
        require(zipped, "Deliver a ZIP for modVersion 1. Pass the source directory with --pack")
        check_assets(files)
    else:
        require(len(files) == 1, "Extra resources require THEME with payload.modVersion 1")
    return m


def check_registry(path, m, target, size):
    registry = parse(path.read_bytes())
    require(registry.get("schemaVersion") == 1, "Invalid registry schema")
    entries = registry.get("plugins")
    require(isinstance(entries, list) and all(isinstance(e, dict) for e in entries), "Invalid plugins array")
    matches = [e for e in entries if e.get("id") == m["id"]]
    require(len(matches) == 1, "Expected one matching registry entry")
    entry = matches[0]
    require(text(m.get("description")) and text(m.get("author")), "Supply description and author")
    for key in ("name", "summary", "category", "version", "versionCode", "author"):
        require(key in m and type(entry.get(key)) is type(m[key]) and entry[key] == m[key],
                f"Registry mismatch for {key}")
    for language in ("en", "ja"):
        translation = m.get("i18n", {}).get(language, {})
        listing = entry.get("i18n", {}).get(language, {})
        require(text(translation.get("description")), f"Missing {language} description")
        for key in ("name", "summary"):
            require(text(translation.get(key)) and translation[key] == listing.get(key),
                    f"Check i18n.{language}.{key} in manifest and registry")
    if "tags" in entry:
        require(entry["tags"] == m.get("tags", []), "Registry tag mismatch")
    if "sizeBytes" in entry:
        require(entry["sizeBytes"] == size, f"Registry sizeBytes should be {size}")
    expected = f"plugins/{m['id']}/{target.name}"
    require(entry.get("manifestPath") == expected and target.resolve() == (path.parent / expected).resolve(),
            f"Registry manifestPath must point to the delivered file at {expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="JSON or ZIP file, or a Mod directory with --pack")
    parser.add_argument("--pack", action="store_true", help="Create or replace <id>.zip in the source directory")
    parser.add_argument("--registry", type=Path, help="Check the corresponding Workshop listing")
    parser.add_argument("--previous", type=Path, help="Compare ID, category and versionCode to previous JSON/ZIP")
    parser.add_argument("--template", type=Path, help="Check LANGUAGE keys and placeholders against example.json")
    args = parser.parse_args()
    path = args.path.resolve()
    if args.pack:
        require(path.is_dir(), "Pass the Mod source directory to --pack")
        files, zipped = source_files(path), True
    else:
        files, zipped = read_package(path)
    m = validate(files, zipped)
    if args.previous:
        old = manifest(read_package(args.previous)[0])
        require(all(old[k] == m[k] for k in ("id", "category")), "ID or category changed")
        require(m["versionCode"] > old["versionCode"], "Increase versionCode for updates")
    if args.template:
        require(m["category"] == "LANGUAGE", "--template requires LANGUAGE")
        template = parse(args.template.read_bytes())["strings"]
        tokens = re.compile(r"%(?:\d+\$)?[-#+ 0,(<]*\d*(?:\.\d+)?[a-zA-Z%]")
        for key, value in m["payload"]["strings"].items():
            require(key in template, f"Unknown translation key {key}")
            require(sorted(tokens.findall(value)) == sorted(tokens.findall(template[key])),
                    f"Placeholder mismatch in {key}")
    if args.pack:
        require(m["category"] == "WIDGET" or "modVersion" in m["payload"], "Expected a Widget or Mod source directory")
        target = path / (m["id"] + ".zip")
        require(not target.is_symlink(), "Refusing to overwrite a symlink")
        data = pack_bytes(files)
        size = len(data)
    else:
        target, size = path, path.stat().st_size
    if args.registry:
        # Workshop tracks plugin.json with LF, including Windows checkouts.
        if not zipped and (args.registry.parent / ".gitattributes").exists():
            attrs = (args.registry.parent / ".gitattributes").read_text(encoding="utf-8")
            if "plugins/*/plugin.json text eol=lf" in attrs.splitlines():
                size = len(files["plugin.json"].replace(b"\r\n", b"\n"))
        check_registry(args.registry, m, target, size)
    if args.pack:
        target.write_bytes(data)
    print(f"OK {m['category']} {m['id']} v{m['version']} ({size} bytes) {target}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, AttributeError, BadZipFile, RecursionError) as exc:
        sys.exit(f"Invalid plugin: {exc}")
