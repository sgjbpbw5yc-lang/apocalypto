#!/usr/bin/env python3
'''Validate JSON syntax, ModOptions.json, and LeaderIcons naming across apocalypto-stack.'''

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "stack-manifest.json"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_module(mod: dict, errors: list[str], warnings: list[str]) -> None:
    mod_dir = ROOT / mod["path"]
    if not mod_dir.exists():
        errors.append(f"[{mod['id']}] Directory not found: {mod['path']}")
        return

    mod_options = mod_dir / "ModOptions.json"
    if not mod_options.exists():
        errors.append(f"[{mod['id']}] Missing ModOptions.json")
    else:
        try:
            load_json(mod_options)
        except json.JSONDecodeError as exc:
            errors.append(f"[{mod['id']}] Invalid ModOptions.json: {exc}")

    jsons_dir = mod_dir / "jsons"
    nations_data = None
    if jsons_dir.exists():
        for json_file in sorted(jsons_dir.rglob("*.json")):
            try:
                data = load_json(json_file)
                if json_file.name == "Nations.json":
                    nations_data = data
            except json.JSONDecodeError as exc:
                errors.append(f"[{mod['id']}] Invalid JSON in {json_file.relative_to(ROOT)}: {exc}")

    # Check LeaderIcons PNGs and case-sensitive leaderName match
    leader_icons_dir = mod_dir / "Images" / "LeaderIcons"
    if leader_icons_dir.exists():
        pngs = {p.stem: p for p in leader_icons_dir.glob("*.png")}
        for stem, png_path in pngs.items():
            try:
                with Image.open(png_path) as im:
                    w, h = im.size
                    if w != h:
                        warnings.append(f"[{mod['id']}] LeaderIcon {png_path.name} is not square ({w}x{h})")
                    elif w < 100 or w > 512:
                        warnings.append(f"[{mod['id']}] LeaderIcon {png_path.name} size {w}x{h} outside 100-512px range")
            except Exception as exc:
                errors.append(f"[{mod['id']}] Unreadable image {png_path.name}: {exc}")

        if isinstance(nations_data, list):
            for nation in nations_data:
                leader = nation.get("leaderName")
                if leader and leader not in pngs:
                    warnings.append(
                        f"[{mod['id']}] Nations.json leaderName '{leader}' has no matching Images/LeaderIcons/{leader}.png"
                    )


def main() -> int:
    if not MANIFEST_PATH.exists():
        print("ERROR: stack-manifest.json not found.", file=sys.stderr)
        return 1

    manifest = load_json(MANIFEST_PATH)
    errors: list[str] = []
    warnings: list[str] = []

    modules = [m for m in manifest.get("addons", []) + manifest.get("upstream_patches", []) if m.get("enabled", True)]
    for mod in modules:
        validate_module(mod, errors, warnings)

    for w in warnings:
        print(f"WARN:  {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    print(f"Validated {len(modules)} enabled module(s): {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
