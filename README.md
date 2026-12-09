# apocalypto-stack

Organized, agent-ready source repository for the **Apocalypto** Unciv mod stack (DeCiv 2 base + upstream patches + modular Apocalypto addons).

## Repository Layout

- `AGENTS.md` / `CLAUDE.md` — Entry-point instructions and constraints for AI coding agents.
- `stack-manifest.json` — Defines base ruleset, upstream patch modules, addons, and dual-atlas settings.
- `references/` — Bundled Unciv 4.22.0 JSON Schemas, `mechanics_registry.json`, and authoring guides.
- `upstream-patches/` — Custom JSON/asset patches for `deciv-2`, `outlaws-of-the-wastes`, and `forgotten-factions`.
- `addons/` — Modular Apocalypto addons (`jsons/` and raw `Images/`). Compiled atlases are excluded from Git and built automatically.
- `tools/` — Schema/asset validation (`validate_stack.py`), LibGDX dual-atlas packing (`pack_atlases.py`), and deterministic zip packaging (`build_zips.py`).
- `docs/` — Stack context, design docs, and balance notes.

## Local Usage

```bash
pip install -r requirements.txt
python3 tools/validate_stack.py
python3 tools/pack_atlases.py
python3 tools/build_zips.py
```

Built `.zip` archives are written to `dist/`.

## iOS TestFlight Installation

Push to `main` or tag a release (`v*`) to trigger `.github/workflows/build-and-release.yml`.
It publishes permanent `.zip` downloads to:

1. **GitHub Releases (rolling `latest`):** `https://github.com/<USER>/<REPO>/releases/latest/download/<ModName>.zip`
2. **GitHub Pages (direct `200 OK`, no redirect):** `https://<USER>.github.io/<REPO>/zips/<ModName>.zip`
