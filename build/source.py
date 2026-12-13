# SPDX-License-Identifier: GPL-3.0-only
"""Create a deterministic, source-only archive from the clean repository tree."""

from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))
from version import __version__  # noqa: E402

INCLUDE_ROOT_FILES = {
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.en.md",
    "README.md",
    "SECURITY.md",
    "THIRD_PARTY.md",
}
INCLUDE_DIRS = {".github", "app", "build", "docs"}
EXCLUDED_PARTS = {"__pycache__", ".venv", "dist", "runtime", "packages"}
EXCLUDED_SUFFIXES = {
    ".7z", ".dll", ".exe", ".ico", ".log", ".o", ".obj", ".pcap", ".pcapng",
    ".pyc", ".pyz", ".tar", ".zip",
}
FIXED_TIME = (2026, 12, 13, 0, 0, 0)


def source_files():
    files = []
    for name in sorted(INCLUDE_ROOT_FILES):
        path = ROOT / name
        if path.is_file():
            files.append(path)
    for dirname in sorted(INCLUDE_DIRS):
        base = ROOT / dirname
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            files.append(path)
    return sorted(set(files), key=lambda p: p.relative_to(ROOT).as_posix())


def main():
    output_dir = ROOT / "dist"
    output_dir.mkdir(exist_ok=True)
    output = output_dir / f"iPhoneCast-{__version__}-source.zip"
    prefix = f"iPhoneCast-{__version__}/"

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in source_files():
            if path.is_symlink():
                raise ValueError(f"refusing to archive symlink: {path}")
            rel = path.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo(prefix + rel, FIXED_TIME)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)

    with zipfile.ZipFile(output) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"corrupt archive entry: {bad}")
        print(f"{output} ({len(archive.namelist())} files, {output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
