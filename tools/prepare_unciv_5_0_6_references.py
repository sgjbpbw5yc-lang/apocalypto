#!/usr/bin/env python3
"""Prepare an offline 5.0.6 reference snapshot without changing active schemas."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

PIN = "40335c99896927593a87f0556fadd7628a3c417e"
src = Path(sys.argv[1]).resolve()
assert subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip() == PIN
out = Path("review-reference")
schemas = out / "schemas" / "unciv-5.0.6"
shutil.copytree(src / "docs/Modders/schemas", schemas, dirs_exist_ok=True)
source = out / "engine-source"
source.mkdir(parents=True, exist_ok=True)
for name in ("UniqueType", "UniqueParameterType", "UniqueTarget", "Conditionals", "UniqueMap", "GameContext"):
    shutil.copy2(src / f"core/src/com/unciv/models/ruleset/unique/{name}.kt", source)
shutil.copy2(src / "docs/Modders/uniques.md", out)
shutil.copy2(src / "changelog.md", out)
new = {p.relative_to(schemas).as_posix(): p for p in schemas.rglob("*.schema.json")}
assert new and "refs/Uniques.schema.json" in new
for p in new.values():
    json.loads(p.read_text(encoding="utf-8-sig"))
old_dir = Path("references/schemas/unciv-4.22.0")
old = {p.relative_to(old_dir).as_posix(): p for p in old_dir.rglob("*.schema.json")}
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
report = {"version": "5.0.6", "commit": PIN, "schema_count": len(new),
          "old_schema_count": len(old),
          "added": sorted(new.keys() - old.keys()), "removed": sorted(old.keys() - new.keys()),
          "changed": sorted(k for k in new.keys() & old.keys() if digest(new[k]) != digest(old[k])),
          "unchanged": sorted(k for k in new.keys() & old.keys() if digest(new[k]) == digest(old[k])),
          "files": {p.relative_to(out).as_posix(): digest(p) for p in sorted(out.rglob("*")) if p.is_file() and p.name != "reference_manifest.json"}}
(out / "reference_manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k != "files"}, indent=2))
