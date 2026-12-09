# Installation — Unciv 5.0.6 / iOS TestFlight

Use **Mods > Download mod from URL**, one link per mod, starting with DeCiv 2, then both extensions, then selected Apocalypto addons. Only use assets that exist in the latest release. The release URL below is preferred: branch archive downloads from the same repository may collapse to the same installed folder name in Unciv 5.0.6. Existing saves may require their original installed mod names; back up saves/mods before replacing them. No automatic upstream updates.

## Core stack (install all four)

- [DeCiv-2](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/DeCiv-2.zip)
- [Outlaws-of-the-Wastes](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Outlaws-of-the-Wastes.zip)
- [Forgotten-Factions](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Forgotten-Factions.zip)
- [Apocalypto-Civs](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Apocalypto-Civs.zip)
## Optional extensions (install individually)

- [Apocalypto-Leader-Portraits](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Apocalypto-Leader-Portraits.zip)
- [Apocalypto-Lean-Armies](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Apocalypto-Lean-Armies.zip)
- [Apocalypto-Districts](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Apocalypto-Districts.zip)
- [Apocalypto-Events-Decisions](https://github.com/sgjbpbw5yc-lang/apocalypto/releases/download/latest/Apocalypto-Events-Decisions.zip)

The three baselines are pinned in `references/dependencies.lock.json`. The publisher preserves their existing JSONs, assets, sounds, credits and atlases (excluding upstream CI configuration), and publishes inspection branches `mod-deciv-2`, `mod-outlaws-of-the-wastes`, and `mod-forgotten-factions`. The existing `upstream-patches/` JSON copies are not used as packaging inputs; the pinned repositories are canonical. The validator now uses the 32 pinned official 5.0.6 schemas. Target client: Unciv4iOS 5.0.6 (1585). Realistic Biomes and the experimental urban infrastructure overlay are not included in this release. Release success does not prove mobile compatibility.
