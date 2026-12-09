#!/usr/bin/env python3
"""Publish pinned, already patched dependencies without modifying or repacking them."""
import hashlib
import io
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "references/dependencies.lock.json"
DIST = ROOT / "dist"
STAGE = ROOT / "dist_mods"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)

def git(cwd, *args):
    return subprocess.check_output(["git", "-C", str(cwd), *args])

def build(dep):
    repo, commit = dep["repository"], dep["commit"]
    name, ident = dep["mod_name"], dep["id"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid repository: {repo}")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Unpinned dependency: {ident}")
    with tempfile.TemporaryDirectory() as tmp:
        git(tmp, "init", "-q")
        git(tmp, "remote", "add", "origin", f"https://github.com/{repo}.git")
        git(tmp, "fetch", "--depth=1", "origin", commit)
        actual = git(tmp, "rev-parse", "FETCH_HEAD").decode().strip()
        if actual != commit:
            raise ValueError(f"Commit mismatch: {ident}")
        data = git(tmp, "archive", "--format=zip", commit)
    stage = STAGE / f"mod-{ident}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        for entry in source.infolist():
            p = PurePosixPath(entry.filename)
            if p.is_absolute() or ".." in p.parts:
                raise ValueError(f"Unsafe archive path: {p}")
            # CI configuration is not a game asset; never publish inherited workflows.
            if entry.is_dir() or p.parts[0] in {".github", ".git"}:
                continue
            if (entry.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError(f"Unexpected symlink: {p}")
            dest = stage.joinpath(*p.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(source.read(entry))
    if not (stage / "jsons/Nations.json").is_file():
        raise ValueError(f"Missing Nations.json: {ident}")
    options = stage / "jsons/ModOptions.json"
    if (stage / "ModOptions.json").exists():
        raise ValueError(f"Invalid root ModOptions: {ident}")
    if not options.is_file():
        if dep["base_ruleset"] or ident != "forgotten-factions":
            raise ValueError(f"Missing ModOptions: {ident}")
        # Pinned Forgotten Factions has no ModOptions. Explicitly serialize
        # the engine's default extension ruleset status for distribution.
        # This does not alter the pinned source or any gameplay definitions.
        options.write_text(json.dumps({"isBaseRuleset": False}, indent=2) + "\n", encoding="utf-8")
        print(f"{ident}: added default extension ModOptions to staged package only")
    atlas_manifest = stage / "Atlases.json"
    atlases = ["game"]
    if atlas_manifest.exists():
        raw = atlas_manifest.read_text(encoding="utf-8-sig").strip()
        try:
            atlases = json.loads(raw)
        except json.JSONDecodeError:
            # LibGDX accepts bare string tokens in these legacy atlas arrays.
            # Preserve the source file unchanged; accept only simple atlas names.
            if not re.fullmatch(r"\[\s*[A-Za-z0-9_.-]+(?:\s*,\s*[A-Za-z0-9_.-]+)*\s*\]", raw):
                raise
            atlases = [item.strip() for item in raw[1:-1].split(",")]
    if not isinstance(atlases, list) or not all(isinstance(a, str) and re.fullmatch(r"[A-Za-z0-9_.-]+", a) for a in atlases):
        raise ValueError(f"Invalid atlas names: {ident}")
    for atlas in atlases:
        if not (stage / f"{atlas}.atlas").is_file() or not (stage / f"{atlas}.png").is_file():
            raise ValueError(f"Missing compiled atlas pair {atlas}: {ident}")
    output = DIST / f"{name}.zip"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file in sorted(stage.rglob("*")):
            if not file.is_file():
                continue
            info = zipfile.ZipInfo(f"{name}/{file.relative_to(stage).as_posix()}", date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, file.read_bytes())
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Corrupt ZIP: {output}")
    print(f"{ident}: {commit} -> {output.name} SHA256={hashlib.sha256(output.read_bytes()).hexdigest()}")

def main():
    DIST.mkdir(exist_ok=True)
    STAGE.mkdir(exist_ok=True)
    for dep in json.loads(LOCK.read_text(encoding="utf-8"))["dependencies"]:
        build(dep)

if __name__ == "__main__":
    main()
