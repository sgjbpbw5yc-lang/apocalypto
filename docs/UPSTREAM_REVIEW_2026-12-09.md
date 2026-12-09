# Upstream review and historical design decisions — 2026-12-09

This record combines the repository diff audit with user-provided historical rationale from Gemini. The rationale is design history, not an independent runtime test.

## Current baselines and candidate

- DeCiv 2: pinned caa56b0c4c54fdc87974e7298f610f696504a600; upstream 33e28a95ac923d84db4069b0949bd89e36d7f14f; common ancestor 256d33a130ce1c18b513887f94d3df5dd3cbcb92. Candidate merge 86c27dec987503a7a295eb8941ee548c6c494344 on review/upstream-2026-12-06 in the patched fork. Complete tree comparison: eight changed files, all identical to upstream; 1532 files total; only Buildings.json, UnitPromotions.json and Units.json differ from upstream, preserving local corrections. FantasyHex.json already matched upstream. Candidate not promoted; lock and addon override unchanged until validation.
- Outlaws: pinned 403a2970244c2695de808c316eeefca0c9424a80, upstream eec961e94251e496f37c07c3b9c4a4262588b4c8; 9 local commits, none upstream pending.
- Forgotten Factions: pinned 60fc2d98469395af6e25aecf7a4b2d619c175dec, upstream fe838e3614b498f8be031e9c7910ae297ae543d6; 4 local commits, none upstream pending.

## Preserve

- Search for Survivors and 18 replacements: +1 food, production, science and culture. Preserve removal of Nowa Polska (7 buildings, 6 units) and Blue Sun (5 buildings, 2 units), JSON syntax repairs and Comment wrappers.
- Hussar (DeCiv 2), Totem Gun Rider and Totem Thunderstick Rider (FF): requiredTech Rifling rather than Redomestication. User-provided rationale: aligns upgrades with base units' obsoleteTech Rifling and avoids early access to strength-36 gunpowder units. Redomestication exists; this was a progression decision, not a missing-tech repair.
- Nuevo Paraíso: Schola Latina +2 Science and +1 Science per 4 population; Biomass Plant cost capitalization corrected, +2 Production and +10% Production to compensate for Slaves restrictions. User-provided campaign balance decisions; retain.
- Preserve existing color changes and other known local edits unless explicitly reviewed.

## Provisional compatibility fallbacks: investigate with 5.0.6 before Realistic Biomes

- Outlaws Terrains.json: Urban area, Capital Marker and Air Base conditional custom tags removed from Wasteland, Badlands, Tundra, Desert and Permafrost after Mod Checker errors (historical rationale supplied by user).
- Airlift: Friendly Air Base origin/destination replaced by Friendly City center. Investigate valid building-gated origin AND destination (Aerospace Facility); do not invent supported uniques or assume the two predicates can be expressed.
- Eden Reclamation Project: growth within six tiles of Capital Marker replaced with City center. Investigate preserving Bomb Shelter restriction and original distance semantics.
- Jungle Replanting Zone: Rainforest Restoration Project building prerequisite replaced by Rewilding technology because the former was reportedly absent from the combined ruleset. Confirm in merged data before restoring.
- Do not reintroduce invalid syntax or change gameplay silently. Retain fallbacks until engine-backed replacement and regression tests exist.

## Promotion gate

Verify merged ruleset in Unciv 5.0.6, especially Fissure rendering, Weapons gifts, survivor yields and military upgrades. Only then promote candidate to fork master, update pinned commit in monorepo, reconcile any retained upstream-patches JSON snapshots, and consider removing redundant Weapons override from Apocalypto-Civs. Rebuild and verify release assets. No automatic upstream mirroring. Do not publish the Realistic Biomes addon until supplied and reviewed.

Sources: GitHub comparison of pinned refs above; historical rationale provided by user on 2026-12-09.
