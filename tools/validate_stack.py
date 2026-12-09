#!/usr/bin/env python3
"""Validate JSON syntax, version-pinned Unciv schemas, and LeaderIcons naming across apocalypto-stack."""

import json
import sys
from pathlib import Path
from PIL import Image

try:
    import jsonschema
    from jsonschema import Draft7Validator, RefResolver
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "stack-manifest.json"
SCHEMA_VERSION = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["unciv_schema_version"]
SCHEMA_DIR = ROOT / "references" / "schemas" / f"unciv-{SCHEMA_VERSION}"
EXCEPTIONS_PATH = ROOT / "references" / "schema_exceptions.json"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_exceptions() -> set[tuple[str, str]]:
    if not EXCEPTIONS_PATH.exists():
        return set()
    data = load_json(EXCEPTIONS_PATH)
    return {
        (exc["file"], exc["unexpected_property"])
        for exc in data.get("exceptions", [])
        if "file" in exc and "unexpected_property" in exc
    }


def build_schema_store() -> dict:
    store = {}
    if not SCHEMA_DIR.is_dir():
        raise RuntimeError(f"Missing schema directory: {SCHEMA_DIR}")
    for sf in SCHEMA_DIR.rglob("*.schema.json"):
        doc = load_json(sf)
        Draft7Validator.check_schema(doc)
        orig_id = doc.pop("$id", None)
        store[sf.resolve().as_uri()] = doc
        if orig_id:
            store[orig_id] = doc
    if not store:
        raise RuntimeError(f"No schemas found: {SCHEMA_DIR}")
    return store


def reject_remote(uri):
    raise RuntimeError(f"Unresolved offline schema reference: {uri}")


def validate_against_schema(json_path: Path, data, schema_store: dict, exceptions: set[tuple[str, str]], errors: list[str], mod_id: str) -> None:
    if not HAS_JSONSCHEMA:
        return
    schema_file = SCHEMA_DIR / f"{json_path.stem}.schema.json"
    if not schema_file.exists():
        print(f"WARN:  [{mod_id}] No structural schema for {json_path.name}; engine validation required.")
        return
    schema = dict(load_json(schema_file))
    schema.pop("$id", None)
    resolver = RefResolver(base_uri=schema_file.resolve().as_uri(), referrer=schema, store=schema_store,
                           handlers={"http": reject_remote, "https": reject_remote})
    validator = Draft7Validator(schema, resolver=resolver)
    for err in validator.iter_errors(data):
        # Skip reviewed official schema exceptions (e.g. Personalities.json denounceWillingness)
        if err.validator == "additionalProperties":
            import re
            found_props = re.findall(r"'([^']+)'", err.message)
            if found_props and all((json_path.name, prop) in exceptions for prop in found_props):
                print(f"WARN:  [{mod_id}] Legacy schema exception requires {SCHEMA_VERSION} review: {json_path.name}: {found_props}")
                continue
        loc = "/".join(str(p) for p in err.path) or "<root>"
        errors.append(f"[{mod_id}] Schema error in {json_path.name} ({loc}): {err.message}")


def validate_module(mod: dict, schema_store: dict, exceptions: set[tuple[str, str]], errors: list[str], warnings: list[str]) -> None:
    mod_dir = ROOT / mod["path"]
    if not mod_dir.exists():
        errors.append(f"[{mod['id']}] Directory not found: {mod['path']}")
        return

    mod_options = mod_dir / "jsons" / "ModOptions.json"
    if not mod_options.exists():
        mod_options = mod_dir / "ModOptions.json"
    if not mod_options.exists():
        errors.append(f"[{mod['id']}] Missing ModOptions.json")
    else:
        try:
            data = load_json(mod_options)
            validate_against_schema(mod_options, data, schema_store, exceptions, errors, mod["id"])
        except json.JSONDecodeError as exc:
            errors.append(f"[{mod['id']}] Invalid ModOptions.json: {exc}")

    jsons_dir = mod_dir / "jsons"
    nations_data = None
    if jsons_dir.exists():
        for json_file in sorted(jsons_dir.rglob("*.json")):
            try:
                data = load_json(json_file)
                validate_against_schema(json_file, data, schema_store, exceptions, errors, mod["id"])
                if json_file.name == "Nations.json":
                    nations_data = data
            except json.JSONDecodeError as exc:
                errors.append(f"[{mod['id']}] Invalid JSON in {json_file.relative_to(ROOT)}: {exc}")

    leader_icons_dir = mod_dir / "Images" / "LeaderIcons"
    if leader_icons_dir.exists():
        pngs = {p.stem: p for p in leader_icons_dir.glob("*.png")}
        for _, png_path in pngs.items():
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

    if not HAS_JSONSCHEMA:
        print("ERROR: jsonschema missing; install requirements.txt", file=sys.stderr)
        return 1

    manifest = load_json(MANIFEST_PATH)
    exceptions = load_exceptions()
    schema_store = build_schema_store()
    print(f"Using offline Unciv {SCHEMA_VERSION} schemas")
    errors: list[str] = []
    warnings: list[str] = []

    modules = [m for m in manifest.get("addons", []) + manifest.get("upstream_patches", []) if m.get("enabled", True)]
    for mod in modules:
        validate_module(mod, schema_store, exceptions, errors, warnings)

    for w in warnings:
        print(f"WARN:  {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    print(f"Validated {len(modules)} enabled module(s): {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
