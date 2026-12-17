# Apocalypto Hotfix 5.0.7 - Survivors

Version 1.0.0 candidate — temporary, standalone Unciv 5.0.7 extension. Full pinned Dec 9 stack: DeCiv 2 + Outlaws of the Wastes + Forgotten Factions + Apocalypto Civs. Other addons optional. Load after all four and after any building overrides. Not for a partial stack.

14 effective Survivor projects, including base Search for Survivors and faction equivalents. No automatic grants, new yields or AI weight changes.

Start a NEW game with the hotfix enabled. When upstream restores National Wonder AI handling, disable this addon for NEW games; do not assume removing it from an existing save is safe. No modifications to base mods or the 5.0.6 distribution. Do not use with 4.22 or the review engine patch. Do not enable the older review ZIP as well.

Native JSON changes: buildingType = Building; original isNationalWonder flag removed; once-per-civilization construction, unsellable, cannot purchase, destroyed on capture, major-only, no puppets. All costs, stats, original uniques and names preserved. Ordinary-building classification necessarily changes wonder filters and wonder-specific bonuses/hurrying. No exact JSON equivalent of National Wonders. Static check only; not runtime-tested. Upstream code: https://github.com/yairm210/Unciv/blob/5.0.7/core/src/com/unciv/logic/automation/city/ConstructionAutomation.kt . Audit: https://github.com/sgjbpbw5yc-lang/apocalypto/tree/review/unciv-5.0.7-national-wonders .

Pinned distribution source: 2fa1a8138b1236a74c9b0f19b38eaf66e005c2ce. Original upstreams as checked: DeCiv 2 33e28a95ac923d84db4069b0949bd89e36d7f14f (2026-12-06); Outlaws eec961e94251e496f37c07c3b9c4a4262588b4c8 (2026-11-12); Forgotten Factions fe838e3614b498f8be031e9c7910ae297ae543d6 (2026-05-07). No post-5.0.7 changes at those heads. Our forks remain pinned and untouched.
