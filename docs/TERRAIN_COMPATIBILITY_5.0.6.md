# Terrain mechanics investigation — Unciv 5.0.6

Scope: review only; production forks, dependency lock and release are unchanged. Engine source pinned to 40335c99896927593a87f0556fadd7628a3c417e (5.0.6).

## Findings from source
- Terrain.matchesFilter and TileImprovement.matchesFilter call hasTagUnique with tile state. UniqueMap stores tags by placeholderText and evaluates conditionals. Tile.setOwningCity supplies tile and owning city to GameContext. CityFounder assigns the City center improvement if defined in the ruleset.
- UniqueValidator.isFilteringUniqueAllowed explicitly disallows parameters or modifiers on untyped tags; unknown non-parameterized tags may produce OK-level diagnostics, not necessarily hard errors. addToHashsets tracks placeholderText, including conditional tags. UniqueParameterType also checks literal tag strings. Therefore runtime and checker behavior must be tested separately. Suppression.kt explicitly rejects suppressing untyped/nonfiltering warnings and errors; do not hide them.
- UnitActionsFromUniques.getParadropAction evaluates the MayParadrop conditionals at the unit/origin. UnitMovement.canParadropOn separately checks destination tile filters, distance, visibility, passability. An origin-only building conditional is NOT sufficient for restoring both endpoint restrictions.
- ConditionalNearTiles tests tiles in radius through matchesFilter; ConditionalCityWithBuilding evaluates the relevant city, not every neighboring city. Replacing the original radius rule with a building conditional on the receiving city is not equivalent.
- DeCiv 2 has Bomb Shelter (capital indicator) and Aerospace Facility (Rocketry, Factory prerequisite). Outlaws overrides Aerospace Facility to grant Airlift promotion to civilian units. No Rainforest Restoration Project in Buildings.json of pinned DeCiv/Outlaws/FF or Apocalypto-Civs. Keep Rewilding fallback until the intended project is found or explicitly designed; no fictional building.
- Outlaws retains Urban area on Forest and Jungle; Borough relies on this tag and adjacent Urban area. Base City center has Urban area; Outlaws override does not. A city-center-only change must not remove other existing Urban area semantics.

## Hypothesis, not approved production change
Test conditional Air Base/Capital Marker tags on a dedicated City center improvement rather than five terrain definitions. Retain all other fields, tags and yield rules. This would be independent of the base terrain and thus potentially compatible with Realistic Biomes. Need verify actual tile filter, both Airlift endpoints, six-tile distance, cap building, after building removal, and Mod Checker. Allied cities, city-center ownership, occupied tiles and actual action behavior also need regression tests. Do not restore unconditional tags on all five terrains (would silently broaden effects).
 
## Review infrastructure
- Branch review/unciv-5.0.6 contains read-only CI. It tests stable vs candidate DeCiv and merged baseline/addons on the pinned real engine, plus a synthetic city-center tag probe. The probe does NOT exercise actual UI/paradrop movement or mobile graphics. It prints diagnostic severities rather than suppressing any.
- Reference job collects exact tagged schemas, uniques.md, changelog, Kotlin sources and a SHA256 manifest/diff into an artifact; no schema switch or new mechanics registry yet. No deployment workflow on this review branch.
- Promotion gate: no new blocking engine errors, inspect existing diagnostics, real iOS graphics/load checks and user confirmation before moving fork master and dependency lock. 
