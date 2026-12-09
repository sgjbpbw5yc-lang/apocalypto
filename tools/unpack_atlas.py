#!/usr/bin/env python3
"""Split compiled LibGDX .atlas + .png sheets back into raw Images/ PNG files."""

import argparse
import sys
from pathlib import Path
from PIL import Image


def parse_pair(value: str) -> tuple[int, int]:
    parts = [int(p.strip()) for p in value.split(",")]
    if len(parts) != 2:
        raise ValueError(f"Expected 2 integers, got: {value!r}")
    return parts[0], parts[1]


def parse_atlas(atlas_path: Path) -> list[dict]:
    """Parse a LibGDX .atlas file into a list of page dicts with regions."""
    lines = atlas_path.read_text(encoding="utf-8").splitlines()
    pages: list[dict] = []
    current_page: dict | None = None
    current_region: dict | None = None
    expecting_page_header = False

    for raw_line in lines:
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            current_region = None
            expecting_page_header = True
            continue

        # New page starts after a blank line or at the very beginning
        if current_page is None or expecting_page_header:
            if not line.startswith(" ") and ":" not in line:
                current_page = {"image": line.strip(), "regions": []}
                pages.append(current_page)
                current_region = None
                expecting_page_header = False
                continue
            expecting_page_header = False

        # Indented property belonging to current region
        if line.startswith((" ", "\t")):
            if current_region is None:
                continue
            key, _, val = line.strip().partition(":")
            current_region[key.strip()] = val.strip()
            continue

        # Page-level metadata (size:, format:, filter:, repeat:)
        if ":" in line and current_region is None:
            key, _, val = line.partition(":")
            if key.strip() in {"size", "format", "filter", "repeat"}:
                current_page[key.strip()] = val.strip()
                continue

        # Otherwise this non-indented line is a region name
        current_region = {"name": line.strip()}
        current_page["regions"].append(current_region)

    return pages


def unpack_atlas_file(atlas_path: Path, out_dir: Path, overwrite: bool = True) -> int:
    pages = parse_atlas(atlas_path)
    extracted = 0

    for page in pages:
        sheet_path = atlas_path.parent / page["image"]
        if not sheet_path.exists():
            print(f"WARN:  Missing atlas sheet {sheet_path}", file=sys.stderr)
            continue

        with Image.open(sheet_path) as sheet_im:
            sheet = sheet_im.convert("RGBA")

            for reg in page["regions"]:
                name = reg["name"]
                x, y = parse_pair(reg["xy"])
                w, h = parse_pair(reg["size"])
                orig_w, orig_h = parse_pair(reg.get("orig", reg["size"]))
                off_x, off_y = parse_pair(reg.get("offset", "0, 0"))
                rotate_val = reg.get("rotate", "false").strip().lower()

                if rotate_val == "true" or rotate_val == "90":
                    crop = sheet.crop((x, y, x + h, y + w)).rotate(-90, expand=True)
                elif rotate_val == "180":
                    crop = sheet.crop((x, y, x + w, y + h)).rotate(180, expand=True)
                elif rotate_val == "270":
                    crop = sheet.crop((x, y, x + h, y + w)).rotate(90, expand=True)
                else:
                    crop = sheet.crop((x, y, x + w, y + h))

                if (w, h) != (orig_w, orig_h) or (off_x, off_y) != (0, 0):
                    canvas = Image.new("RGBA", (orig_w, orig_h), (0, 0, 0, 0))
                    paste_y = max(0, orig_h - off_y - crop.height)
                    canvas.paste(crop, (off_x, paste_y))
                    out_im = canvas
                else:
                    out_im = crop

                index = reg.get("index", "-1").strip()
                suffix = f"_{index}" if index not in {"-1", ""} else ""
                dest = out_dir / f"{name}{suffix}.png"
                if dest.exists() and not overwrite:
                    continue

                dest.parent.mkdir(parents=True, exist_ok=True)
                out_im.save(dest, "PNG")
                extracted += 1

    return extracted


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Unpack LibGDX .atlas + .png files back into raw Images/ PNGs."
    )
    parser.add_argument(
        "--mod",
        type=Path,
        help="Mod directory containing *.atlas files (extracts into <mod>/Images/).",
    )
    parser.add_argument(
        "--atlas",
        type=Path,
        help="Path to a specific .atlas file (use with --out).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Output Images/ directory when using --atlas.",
    )
    parser.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Skip existing PNG files instead of overwriting.",
    )
    args = parser.parse_args()

    overwrite = not args.no_overwrite
    total = 0

    if args.mod:
        atlas_files = sorted(args.mod.glob("*.atlas"))
        if not atlas_files:
            print(f"No .atlas files found in {args.mod}")
            return 1
        out_dir = args.out or (args.mod / "Images")
        for af in atlas_files:
            count = unpack_atlas_file(af, out_dir, overwrite=overwrite)
            print(f"Unpacked {count} sprite(s) from {af.name} -> {out_dir}")
            total += count
    elif args.atlas:
        out_dir = args.out or (args.atlas.parent / "Images")
        total = unpack_atlas_file(args.atlas, out_dir, overwrite=overwrite)
        print(f"Unpacked {total} sprite(s) from {args.atlas.name} -> {out_dir}")
    else:
        parser.error("Provide either --mod <mod_dir> or --atlas <file.atlas>.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
