# Unciv migration: 4.22.0 to 5.0.6

Target engine: 5.0.6. Existing offline schemas remain 4.22.0 pending migration. GitHub is the operational source of truth; DeCiv 2 is an immutable dependency. Apply overrides in Apocalypto addons only. Drive is historical.

Sources: [official changelog at 5.0.6](https://github.com/yairm210/Unciv/blob/5.0.6/changelog.md), [Ruleset merge](https://github.com/yairm210/Unciv/blob/5.0.6/core/src/com/unciv/models/ruleset/Ruleset.kt#L263-L264), [Unique deprecation](https://github.com/yairm210/Unciv/blob/5.0.6/core/src/com/unciv/models/ruleset/unique/UniqueType.kt#L1148-L1149).

## Modding impact and regression checks

- 4.22.1: maxRiverLength=0 supported; review Realistic Biomes map constants.
- 4.22.4: promotions intended to be lost no longer regained at turn start; review unit upgrade chains.
- 4.22.7: unpaid stockpiled resource costs block improvements.
- 4.22.8: first available event choice unique; science overflow without research target; test Events-Decisions.
- 4.22.11: extension ModOptions support more removals; spaceship parts buildable again; test scientific victory.
- 4.22.13: nested brackets supported for Comment use case only; do not generalize.
- 4.22.14: building-built-all city filter and technology merge fixes; review district/council gates.
- 4.22.18: MaxNumberBuildable queue counting and new Hostile Takeover unique.
- 5.0.0: city-state bullying uniques, local marble wonder bonus, religion filter correction.
- 5.0.1: counterintelligence uniques; non-road improvement maintenance now charged.
- 5.0.2: refresh owned tile images when era/style changes.
- 5.0.3: terrain damage respected by heal action; old military gift unique deprecated in source. Weapons override committed in apocalypto-civs, preserving 20/17 intervals and color.
- 5.0.4: city-state gifts exclude certain prophet units; alliance theft penalty cap; tile reveal filter fixes.
- 5.0.5: global strength uniques apply to units; global city filters use counting civ; attack tile filter uses attacker civ. Recheck all custom civilizations' combat and city modifiers.
- 5.0.6: CPU/memory improvements, forced unit action console command and improvement icon refresh.

Other releases in the range primarily cover UI, performance, AI, multiplayer and bug fixes; consult the linked full upstream changelog for exhaustive entries. This is an impact triage, not proof of compatibility.

## Outstanding

- Obtain version-pinned schemas and compare UniqueType/parameter definitions across tags; update mechanics registry and validator together.
- Validate merged ruleset and load order (including other extensions overriding Weapons), build artifacts and test on 5.0.6 TestFlight. Standalone base may still warn because it remains unchanged.
- Verify actual CI output; do not mark migration complete based on static checks.
