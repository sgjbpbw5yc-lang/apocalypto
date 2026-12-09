#!/usr/bin/env python3
"""Fetch Images/sounds/atlases from the 3 sgjbpbw5yc-lang GitHub forks without overwriting patched jsons/."""

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "stack-manifest.json"


def fetch_fork_assets(patch: dict) -> None:
    repo = patch["upstream_repo"]
    target_dir = ROOT / patch["path"]
    url = f"https://github.com/{repo}/archive/HEAD.zip"
    print(f"Downloading {url} ...")
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = resp.read()

    copied = 0
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            parts = Path(info.filename).parts
            rel = Path(*parts[1:]) if len(parts) > 1 else Path(info.filename)
            dest = target_dir / rel
            if rel.parts and rel.parts[0] == "jsons" and dest.exists():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(zf.read(info.filename))
            copied += 1
    print(f"[{patch['id']}] Synced {copied} upstream file(s) (preserved patched jsons/).")


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for patch in manifest.get("upstream_patches", []):
        fetch_fork_assets(patch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
