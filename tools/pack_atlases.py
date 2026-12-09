#!/usr/bin/env python3
"""Pack raw PNG sprites into LibGDX dual-filter atlases (TileSets Nearest + game Linear)."""

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "stack-manifest.json"
PADDING = 2


def pack_shelf(images: list[tuple[str, Path]], max_w: int, max_h: int):
    """Simple shelf packer returning list of pages: [(page_w, page_h, placements)]."""
    loaded = []
    for region_name, path in images:
        im = Image.open(path).convert("RGBA")
        loaded.append((region_name, im))
    loaded.sort(key=lambda item: (-item[1].height, -item[1].width, item[0]))

    pages = []
    current_placements = []
    x, y, shelf_h = PADDING, PADDING, 0

    for region_name, im in loaded:
        w, h = im.size
        if w + 2 * PADDING > max_w or h + 2 * PADDING > max_h:
            raise ValueError(f"Sprite '{region_name}' ({w}x{h}) exceeds max atlas page {max_w}x{max_h}")

        if x + w + PADDING > max_w:
            x = PADDING
            y += shelf_h + PADDING
            shelf_h = 0

        if y + h + PADDING > max_h:
            pages.append(current_placements)
            current_placements = []
            x, y, shelf_h = PADDING, PADDING, 0

        current_placements.append((region_name, im, x, y))
        x += w + PADDING
        shelf_h = max(shelf_h, h)

    if current_placements:
        pages.append(current_placements)
    return pages


def next_pot(val: int) -> int:
    pot = 16
    while pot < val:
        pot *= 2
    return pot


def write_atlas(mod_dir: Path, atlas_name: str, filter_mode: str, max_size: list[int], sprites: list[tuple[str, Path]]) -> bool:
    if not sprites:
        return False

    pages = pack_shelf(sprites, max_size[0], max_size[1])
    atlas_lines: list[str] = []

    for idx, placements in enumerate(pages):
        png_name = f"{atlas_name}.png" if idx == 0 else f"{atlas_name}{idx + 1}.png"
        req_w = max(x + im.width + PADDING for _, im, x, _ in placements)
        req_h = max(y + im.height + PADDING for _, im, _, y in placements)
        page_w = min(max_size[0], next_pot(req_w))
        page_h = min(max_size[1], next_pot(req_h))

        sheet = Image.new("RGBA", (page_w, page_h), (0, 0, 0, 0))
        for _, im, x, y in placements:
            sheet.paste(im, (x, y))
        sheet.save(mod_dir / png_name, "PNG")

        atlas_lines.extend([
            "",
            png_name,
            f"size: {page_w},{page_h}",
            "format: RGBA8888",
            f"filter: {filter_mode}",
            "repeat: none",
        ])

        for region_name, im, x, y in placements:
            atlas_lines.extend([
                region_name,
                "  rotate: false",
                f"  xy: {x}, {y}",
                f"  size: {im.width}, {im.height}",
                f"  orig: {im.width}, {im.height}",
                "  offset: 0, 0",
                "  index: -1",
            ])

    (mod_dir / f"{atlas_name}.atlas").write_text("\n".join(atlas_lines).lstrip("\n") + "\n", encoding="utf-8")
    return True


def collect_sprites(images_dir: Path, subdirs: list[str]) -> list[tuple[str, Path]]:
    sprites = []
    for sub in subdirs:
        sub_path = images_dir / sub
        if not sub_path.exists():
            continue
        for png in sorted(sub_path.rglob("*.png")):
            rel = png.relative_to(images_dir).with_suffix("")
            sprites.append((rel.as_posix(), png))
    return sprites


def pack_module(mod: dict, atlas_spec: dict) -> None:
    mod_dir = ROOT / mod["path"]
    images_dir = mod_dir / "Images"
    if not images_dir.exists():
        return

    built_atlases: list[str] = []
    for key in ("tilesets", "game"):
        spec = atlas_spec[key]
        sprites = collect_sprites(images_dir, spec["image_subdirs"])
        if write_atlas(mod_dir, spec["atlas_name"], spec["filter"], spec["max_size"], sprites):
            built_atlases.append(spec["atlas_name"])
            print(f"[{mod['id']}] Packed {len(sprites)} sprite(s) -> {spec['atlas_name']}.atlas ({spec['filter']})")

    if built_atlases:
        (mod_dir / "Atlases.json").write_text(json.dumps(built_atlases, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    atlas_spec = manifest["atlas_spec"]
    modules = [m for m in manifest.get("addons", []) if m.get("enabled", True) and m.get("pack_atlases", False)]

    for mod in modules:
        pack_module(mod, atlas_spec)
    return 0


if __name__ == "__main__":
    sys.exit(main())
