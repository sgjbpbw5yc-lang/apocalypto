#!/usr/bin/env python3
'''Build deterministic, Unciv-installable .zip archives into dist/.'''

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "stack-manifest.json"
DIST_DIR = ROOT / "dist"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def should_include(path: Path, mod_dir: Path, pack_atlases: bool) -> bool:
    if path.name.startswith("."):
        return False
    if pack_atlases and (mod_dir / "Atlases.json").exists():
        try:
            path.relative_to(mod_dir / "Images")
            return False
        except ValueError:
            pass
    return True


def build_zip(mod: dict) -> Path:
    mod_dir = ROOT / mod["path"]
    out_path = DIST_DIR / mod["output_zip"]
    pack_atlases = mod.get("pack_atlases", False)

    files = sorted(
        [p for p in mod_dir.rglob("*") if p.is_file() and should_include(p, mod_dir, pack_atlases)],
        key=lambda p: p.relative_to(mod_dir).as_posix(),
    )

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in files:
            arcname = file_path.relative_to(mod_dir).as_posix()
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, file_path.read_bytes())

    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()[:12]
    print(f"Built {out_path.name} ({len(files)} files, sha256:{sha256})")
    return out_path


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    modules = [m for m in manifest.get("addons", []) if m.get("enabled", True)]

    for mod in modules:
        build_zip(mod)
    return 0


if __name__ == "__main__":
    sys.exit(main())
