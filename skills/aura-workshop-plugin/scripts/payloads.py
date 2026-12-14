"""Authoring checks for the Workshop v1 payloads."""
import re

from mod_package import require

LYRICS = ("BLUR DEEP_STAR_SEA AFTERGLOW_SHORE STREAMING_SHADOWS LIGHT_YEAR_DRIFT NEON_CITY "
          "WIND_LETTER STAR_MOON LIME_SODA MONET_GARDEN FADED_FILM TOKYO_CITYSCAPE")
COMMON = {
    "playerTheme": "AURORA AURORA_BLUR BLUR COLOR FULLSCREEN MATERIAL ONE",
    "playerColorTheme": "FOLLOW_APP LIGHT DARK",
    "glowProgressStyle": "OFF HYPER ONE",
}
LOOK = {
    **COMMON, "coverTheme": "SQUARE COVERFLOW TILED",
    "coverAnimation": "DEFAULT CARD BLUR COVER PAGE STACK VERTICAL_FLIP HORIZONTAL_FLIP",
    "materialBackground": "MATERIAL BLUR AURORA AURORA_BLUR",
    "showVolume": bool, "showAudioInfo": bool, "immersiveLyrics": bool,
}


def text(value, limit=2147483647):
    return isinstance(value, str) and bool(value.strip()) and len(value.encode("utf-16-le")) <= 2 * limit


def keys(obj, allowed, where):
    require(isinstance(obj, dict), f"{where} must be an object")
    unknown = obj.keys() - set(allowed)
    require(not unknown, f"{where} has unknown fields {sorted(unknown)}")


def fields(obj, rules, where):
    keys(obj, rules, where)
    for name, value in obj.items():
        rule = rules[name]
        if isinstance(rule, str):
            valid = value in rule.split()
        elif isinstance(rule, tuple):
            low, high = rule[:2]
            valid = type(value) in ((int,) if len(rule) == 3 else (int, float)) and low <= value <= high
        elif rule is bool:
            valid = type(value) is bool
        else:
            valid = rule(value)
        require(valid, f"{where}.{name} has an invalid value or type")


def scenes(items):
    require(isinstance(items, list) and 1 <= len(items) <= 16, "Expected 1–16 scenes")
    for i, item in enumerate(items):
        label = f"scenes[{i}]"
        keys(item, ("when", "appearance", "shortcuts"), label)
        condition = item.get("when", {})
        fields(condition, {
            "source": "LOCAL CLOUD WORKSHOP", "artist": lambda v: text(v, 80),
            "minSeconds": (1, 86400, int), "dark": bool, "landscape": bool,
        }, label + ".when")
        require(condition or i == len(items) - 1, f"{label} would hide later scenes")
        look = item.get("appearance", {})
        fields(look, LOOK, label + ".appearance")
        actions = item.get("shortcuts", [])
        require(isinstance(actions, list) and len(actions) <= 4 and (look or actions),
                f"{label} needs appearance or shortcuts (max 4)")
        for j, action in enumerate(actions):
            where = f"{label}.shortcuts[{j}]"
            fields(action, {"seekSeconds": (-120, 120, int), "speedPercent": (50, 200, int),
                            "sleepMinutes": (1, 120, int)}, where)
            require(len(action) == 1 and action.get("seekSeconds") != 0, f"Invalid shortcut at {where}")


def theme(payload):
    keys(payload, ("nowPlaying", "cutoutRing", "scenes", "modVersion"), "THEME")
    if "modVersion" in payload:
        require(type(payload["modVersion"]) is int and payload["modVersion"] == 1, "Expected modVersion 1")
    if "scenes" in payload:
        scenes(payload["scenes"])
    for key, rules in {
        "nowPlaying": {
            **COMMON, "lyricTheme": LYRICS, "weatherEnabled": bool,
            "weatherStyle": "RAIN SNOW SLEET DRIZZLE STORM MIST CLOUD SUN STARS OFF",
            "weatherDensity": (20, 300, int), "weatherOpacity": (10, 100, int),
        },
        "cutoutRing": {
            "colorMode": "FOLLOW_THEME FOLLOW_COVER CUSTOM",
            "customColor": lambda v: isinstance(v, str) and re.fullmatch(r"#(?:[\da-fA-F]{6}|[\da-fA-F]{8})", v),
            "strokeWidthDp": (1, 8), "opacityPercent": (20, 100, int), "glowEnabled": bool,
        },
    }.items():
        if key in payload:
            require(payload[key], f"Empty {key}")
            fields(payload[key], rules, key)


def audio(payload):
    keys(payload, ["presets"], "AUDIO")
    presets = payload.get("presets")
    require(isinstance(presets, list) and 1 <= len(presets) <= 8, "Expected 1–8 presets")
    seen = set()
    for i, preset in enumerate(presets):
        label = f"presets[{i}]"
        keys(preset, ("id", "name", "description", "dsp"), label)
        require(text(preset.get("name"), 80) and text(preset.get("id")) and preset["id"] not in seen,
                f"Check {label} name and unique ID")
        seen.add(preset["id"])
        rules = {
            "bypass": bool, "preampDb": (-18, 0), "width": (0.5, 1.4), "crossfeed": (0, 0.3),
            "saturation": (0, 0.25), "thresholdDb": (-30, -3), "ratio": (1, 4),
            "attackMs": (1, 100), "releaseMs": (30, 1000),
            "bands": lambda v: isinstance(v, list) and len(v) <= 8,
        }
        dsp = preset.get("dsp")
        fields(dsp, rules, label + ".dsp")
        require(dsp.keys() == rules.keys(), f"Missing {label} DSP fields {rules.keys() - dsp.keys()}")
        for j, band in enumerate(dsp["bands"]):
            fields(band, {"type": "PEAK LOW_SHELF HIGH_SHELF", "gainDb": (-9, 6), "q": (0.3, 3),
                          "frequency": (20, 20000)}, f"{label}.bands[{j}]")
            require(len(band) == 4, f"Incomplete band in {label}")


def source(payload):
    keys(payload, ["source"], "SOURCE")
    src = payload.get("source")
    keys(src, ("protocol", "providerId", "displayName", "baseUrl", "capabilities", "fields",
               "builtinApi", "mountAsLocal", "auth", "endpoints"), "source")
    proto = src.get("protocol")
    require(proto in ("HTTP_JSON", "SUBSONIC", "WEBDAV", "ALIYUN_NAS", "QISHUI_BUILTIN", "KUGOU_BUILTIN"), "Unknown protocol")
    auth = src.get("auth", {})
    keys(auth, ("type", "headerName", "fields"), "auth")
    types = ["NONE", "BASIC", "BEARER", "HEADER", "SUBSONIC_QUERY", "QISHUI_DIRECT"]
    if proto == "ALIYUN_NAS":
        types.append("MULTI")
    require(auth.get("type", "NONE") in types, "Unsupported auth.type")
    require("fields" not in auth, "Move auth.fields to source.fields for the client settings form")
    for group in (src.get("capabilities", []), src.get("fields", [])):
        require(isinstance(group, list) and all(text(v) for v in group), "Expected an array of field names")
    endpoints = src.get("endpoints", {})
    keys(endpoints, ("searchPath", "pagedSearchPath", "homePath", "chartsPath", "streamPath",
                     "coverArtPath", "streamUrlTemplate", "resultPath", "fieldMap", "supportedExtensions"),
         "endpoints")
    if proto == "HTTP_JSON":
        path = endpoints.get("searchPath")
        require(text(path) and "{query}" in path, "searchPath needs {query}")
        if "pagedSearchPath" in endpoints:
            page = endpoints["pagedSearchPath"]
            require(text(page) and "{offset}" in page and "{query}" in page, "Check pagedSearchPath placeholders")
        mapping = endpoints.get("fieldMap", {})
        require(isinstance(mapping, dict) and all(text(v) for v in mapping.values()), "Invalid fieldMap")


def widget(payload):
    keys(payload, ("widget",), "WIDGET")
    config = payload.get("widget")
    color = lambda value: isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value)
    fields(config, {
        "background": color, "foreground": color, "accent": color,
        "showArtwork": bool, "showProgress": bool, "subtitle": "ARTIST UP_NEXT QUALITY",
        "actions": lambda value: isinstance(value, list) and 1 <= len(value) <= 3
            and all(action in ("PREVIOUS", "PLAY_PAUSE", "NEXT", "FAVORITE") for action in value)
            and len(set(value)) == len(value),
    }, "widget")


def check_payload(category, payload):
    require(isinstance(payload, dict) and payload, "Expected nonempty payload")
    if category == "LYRICS":
        fields(payload, {"translationStylePrompt": lambda v: text(v, 1000), "lyricTheme": LYRICS}, category)
    elif category == "LANGUAGE":
        keys(payload, ("locale", "strings"), category)
        strings = payload.get("strings")
        require(text(payload.get("locale")) and isinstance(strings, dict) and 1 <= len(strings) <= 4000
                and all(text(k) and isinstance(v, str) for k, v in strings.items()), "Invalid locale or strings")
    elif category == "WIDGET":
        widget(payload)
    elif category in ("THEME", "AUDIO", "SOURCE"):
        {"THEME": theme, "AUDIO": audio, "SOURCE": source}[category](payload)
    else:
        raise ValueError("Unknown category")
