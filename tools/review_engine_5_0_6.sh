#!/usr/bin/env bash
set -euo pipefail
ROOT="$PWD"
MODS="$ROOT/_unciv/android/assets/mods"
mkdir -p "$MODS"
stage() {
  local repo="$1" commit="$2" name="$3" tmp
  tmp="$(mktemp -d)"
  git -C "$tmp" init -q
  git -C "$tmp" fetch --depth=1 "https://github.com/$repo.git" "$commit"
  test "$(git -C "$tmp" rev-parse FETCH_HEAD)" = "$commit"
  mkdir -p "$MODS/$name"
  git -C "$tmp" archive FETCH_HEAD jsons | tar -x -C "$MODS/$name"
  rm -rf "$tmp"
}
stage sgjbpbw5yc-lang/Deciv-2_testdonotdownload caa56b0c4c54fdc87974e7298f610f696504a600 "DeCiv 2 stable control"
stage sgjbpbw5yc-lang/Deciv-2_testdonotdownload 86c27dec987503a7a295eb8941ee548c6c494344 "DeCiv 2"
stage sgjbpbw5yc-lang/OLOTW_testdonotdownload 403a2970244c2695de808c316eeefca0c9424a80 "Outlaws of the Wastes"
stage sgjbpbw5yc-lang/FF-for-Deciv_testdonotdownload 60fc2d98469395af6e25aecf7a4b2d619c175dec "Forgotten Factions"
for id in civs leader-portraits lean-armies districts events-decisions; do
  src="$ROOT/addons/apocalypto-$id"
  dst="$MODS/Apocalypto-$id"
  mkdir -p "$dst/jsons"
  if [ -d "$src/jsons" ]; then cp -a "$src/jsons/." "$dst/jsons/"; fi
  if [ ! -f "$dst/jsons/ModOptions.json" ] && [ -f "$src/ModOptions.json" ]; then
    cp "$src/ModOptions.json" "$dst/jsons/ModOptions.json"
  fi
done
mkdir -p "$MODS/Apocalypto-Terrain-Review"
cp -a "$ROOT/tests/engine/fixtures/terrain-review/jsons" "$MODS/Apocalypto-Terrain-Review/"
mkdir -p "$MODS/Biomes-v2" "$MODS/Z-Apocalypto-Realistic-Biomes"
cp -a "$ROOT/references/biomes/uploaded-v2/Z-Apocalypto-Realistic-Biomes/jsons" "$MODS/Biomes-v2/"
cp -a "$ROOT/addons/apocalypto-realistic-biomes/jsons" "$MODS/Z-Apocalypto-Realistic-Biomes/"
mkdir -p "$ROOT/_unciv/tests/src/com/unciv/apocalypto"
cp "$ROOT/tests/engine/"*.kt "$ROOT/_unciv/tests/src/com/unciv/apocalypto/"
