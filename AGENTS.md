# AGENTS.md — Apocalypto Mod Stack

Read this file before editing any JSON, sprite, or build script in `apocalypto-stack`.

## 1. Stack Architecture
- **Base Ruleset:** `DeCiv 2` (`SpacedOutChicken/Deciv-2`, patched via `sgjbpbw5yc-lang/Deciv-2_testdonotdownload`)
- **Upstream Extension Mods:**
  - `Outlaws of the Wastes` (`sgjbpbw5yc-lang/OLOTW_testdonotdownload`, `Nowa Polska` removed)
  - `Forgotten Factions for DeCiv` (`sgjbpbw5yc-lang/FF-for-Deciv_testdonotdownload`, `Blue Sun` removed)
- **Custom Apocalypto Addons (`addons/`):**
  - `apocalypto-civs` — Custom civilizations extending the 41-civ DeCiv 2 stack
  - `apocalypto-leader-portraits` — 41-leader portrait pack (`2048x2048` Linear atlas)
  - `apocalypto-lean-armies` — Unit supply & `Logistics` stockpile mod for fast iOS turns
  - `apocalypto-districts` — 7-district expansion (`Reclamation Terraces`, etc.)
  - `apocalypto-events-decisions` — Era-scaled `Apoc_*` narrative events & capital projects

## 2. Hard Technical Constraints (iOS TestFlight & Unciv 4.22.0)
1. **Dual-Atlas Standard:** Never mix pixel-art `TileSets` and UI/portrait `LeaderIcons` in the same atlas.
   - `TileSets.atlas` / `TileSets.png`: strict Power-of-Two (max `512x512`), `filter: Nearest,Nearest`
   - `game.atlas` / `game.png`: strict Power-of-Two (max `2048x2048`), `filter: Linear,Linear`
   - Never commit compiled `*.atlas`, atlas `*.png`, or `Atlases.json` in `addons/*/`—edit raw PNGs in `addons/*/Images/` and let `tools/pack_atlases.py` build them.
2. **Leader Portraits:** Place in `Images/LeaderIcons/<leaderName>.png` with **exact case-sensitive match** to `leaderName` in `Nations.json`, square (`100x100` to `256x256` px) PNG.
3. **Unique Strings:** Never invent Unciv unique strings from English phrasing. Verify exact syntax against `references/mechanics_registry.json` and `references/schemas/unciv-4.22.0/refs/Uniques.schema.json`.
4. **Schema Exceptions:** `Personalities.json` uses `denounceWillingness`, which is valid in Unciv 4.22.0 despite being omitted from the official schema (tracked in `references/schema_exceptions.json`).
5. **Event Namespace:** Prefix all custom events in `apocalypto-events-decisions` with `Apoc_` to coexist with `Wasteland-Happenings`.
6. **Workflow Rule:** Follow **Concept -> Balance -> Build/Pack/Release**. Do not modify `stack-manifest.json` release targets without verifying JSON schemas first.

## 3. Required Pre-Commit / Pre-Release Commands
```bash
pip install -r requirements.txt
python3 tools/validate_stack.py
python3 tools/pack_atlases.py
python3 tools/build_zips.py
```

## 4. Key Reference Files in This Repo
- `stack-manifest.json` — Module registry, output zip names, and atlas rules
- `docs/STACK_CONTEXT.md` — Roster, completed/queued civs, and addon design specs
- `references/schemas/unciv-4.22.0/` — Official JSON Schemas for all Unciv data files
- `references/mechanics_registry.json` — Verified unique patterns and parameter types
- `references/mod-authoring-reference.md` — Unciv mod structure and asset rules
