"""Read and build bounded Aura Mod v1 archives without extracting or executing them."""
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import posixpath
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

MIB = 1024 ** 2
PATH = re.compile(
    r"plugin\.json|widget/background\.png|textures/(player|mini|rear|play|pause|previous|next|settings)\.png|"
    r"panel/([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(html|js|css|png|jpg|webp|woff2)"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_path(name, size):
    require(len(name) <= 160 and PATH.fullmatch(name), f"Unsupported path {name!r}")
    limit = MIB if name == "plugin.json" else 4 * MIB
    require(0 < size <= limit, f"{name} must be 1–{limit} bytes")


def read_package(path):
    with path.open("rb") as stream:
        zipped = stream.read(2) == b"PK"
    if not zipped:
        check_path("plugin.json", path.stat().st_size)
        return {"plugin.json": path.read_bytes()}, False
    require(path.stat().st_size <= 8 * MIB, "ZIP exceeds 8 MiB")
    files = {}
    remaining = 16 * MIB
    with ZipFile(path) as archive:
        require(len(archive.infolist()) <= 96, "ZIP exceeds 96 entries")
        for info in archive.infolist():
            name = info.filename
            require(info.orig_filename == name, "Invalid ZIP path")
            if info.is_dir():
                require(info.file_size == 0 and re.fullmatch(r"([a-zA-Z0-9_-]+/)+", name)
                        and len(name) <= 160, f"Invalid directory {name}")
                continue
            require(name not in files, f"Duplicate member {name}")
            require(info.compress_type in (ZIP_DEFLATED, ZIP_STORED) and not info.flag_bits & 1,
                    f"Unsupported compression or encryption in {name}")
            check_path(name, info.file_size)
            remaining -= info.file_size
            require(remaining >= 0, "Expanded ZIP exceeds 16 MiB")
            files[name] = archive.read(info)
            require(len(files[name]) == info.file_size, f"Truncated member {name}")
    return files, True


class Panel(HTMLParser):
    def __init__(self, files):
        super().__init__()
        self.files = files

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        require(tag not in {"style", "base", "iframe", "object", "embed"}
                and (tag != "script" or values.get("src")), f"Unsupported or inline <{tag}>")
        for key, value in attrs:
            require(key != "style" and not key.startswith("on"), f"Inline {key} blocked by CSP")
            if not value or key not in ("src", "href") or value.startswith("#"):
                continue
            if value.startswith("aura-mod://"):
                command = value.removeprefix("aura-mod://")
                if command in ("previous", "next", "toggle"):
                    continue
                action, _, number = command.partition("/")
                low, high = {"seek": (0, 2147483647), "speed": (50, 200), "sleep": (1, 120)}.get(action, (1, 0))
                require(action in ("seek", "speed", "sleep") and re.fullmatch("[0-9]+", number) and low <= int(number) <= high,
                        f"Unsupported playback link {value!r}")
                continue
            path = posixpath.normpath(posixpath.join("/panel", re.split("[?#]", value)[0])).lstrip("/")
            require(path in self.files and path != "plugin.json", f"Missing or external panel asset {value!r}")


def check_assets(files, widget=False):
    if widget:
        require(set(files) == {"plugin.json", "widget/background.png"}, "Widget ZIP needs only plugin.json and widget/background.png")
    else:
        require("widget/background.png" not in files, "Widget backgrounds require category WIDGET")
        require("panel/index.html" in files or any(k.startswith("textures/") for k in files),
                "Mod requires textures or panel/index.html")
    if any(k.startswith("panel/") for k in files):
        require("panel/index.html" in files, "Missing panel/index.html")
        parser = Panel(files)
        parser.feed(files["panel/index.html"].decode("utf-8"))
        parser.close()
    pixels = 0
    for name, data in files.items():
        if name.endswith((".js", ".css", ".html")):
            data.decode("utf-8")
        if not name.endswith((".png", ".jpg", ".webp")):
            continue
        try:
            from PIL import Image
        except ImportError as error:
            raise ValueError("Image validation needs Pillow (python -m pip install Pillow)") from error
        try:
            with Image.open(BytesIO(data)) as image:
                pixels += image.width * image.height
                require(max(image.size) <= 4096 and pixels <= 12_000_000, f"Image budget exceeded at {name}")
                expected = {".png": "PNG", ".jpg": "JPEG", ".webp": "WEBP"}[Path(name).suffix]
                require(image.format == expected, f"Wrong image format for {name}")
                if name == "widget/background.png":
                    require(1 <= image.width <= 1024 and 1 <= image.height <= 512, "Widget background exceeds 1024 × 512")
                image.verify()
        except (Image.DecompressionBombError, OSError, SyntaxError) as error:
            raise ValueError(f"Invalid image {name}") from error


def source_files(root):
    paths = [root / "plugin.json"]
    for folder in ("panel", "textures", "widget"):
        base = root / folder
        require(not base.is_symlink(), f"Unexpected symlink {base}")
        paths.extend(sorted(base.rglob("*")))
    files = {}
    remaining = 16 * MIB
    for path in paths:
        require(not path.is_symlink() and path.resolve().is_relative_to(root), f"Invalid path {path}")
        if path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        size = path.stat().st_size
        check_path(name, size)
        remaining -= size
        require(remaining >= 0 and len(files) < 96, "Exceeded 16 MiB or 96 entries")
        files[name] = path.read_bytes()
    return files


def pack_bytes(files):
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name, data in files.items():
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    require(output.tell() <= 8 * MIB, "ZIP exceeds 8 MiB")
    return output.getvalue()
