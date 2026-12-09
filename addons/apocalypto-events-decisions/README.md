# Apocalypto Events & Decisions (Unciv)

Modular Events & Decisions extension mod (`unciv-mod-modsofmods`) for the **Apocalypto** civilization pack, built on top of **DeCiv 2 + Outlaws of the Wastes (OLOTW) + Forgotten Factions (FF) + Apocalypto-Civs**.

## Architecture

1. **Layer 1 — Global Wasteland Event Deck (`jsons/Events.json` + `jsons/GlobalUniques.json`)**
   - 8 post-apocalyptic events (`Apoc_Global_*`) tied to DeCiv 2's Power, Data, Encrypted Data, and Weapons economy and OLOTW's aggressive outlaw/barbarian pressure.
   - Staggered with coprime turn intervals (`13`, `16`, `17`, `18`, `19`, `21`, `22`, `23` turns) and 25–35% probabilities so events pace cleanly across a 330-turn Quick game without multi-popup spam.
   - Every event includes at least one unconditional fallback choice so players can never be softlocked.

2. **Layer 2 — Faction-Specific Decisions (`jsons/Buildings.json` + `jsons/Events.json`)**
   - 10 player-timed, one-time National Projects (`isNationalWonder: true`, Capital-only, 25–45 Production, 0 Maintenance, Unsellable) — 2 signature Decisions for each of the 5 live Apocalypto civilizations:
     - **Planalto Central**: *Plano Piloto Rationing* (`Apoc_Planalto_Rationing`), *Cerrado Integration Decree* (`Apoc_Planalto_CerradoIntegration`)
     - **Goa Frequency**: *Full-Moon Lineup* (`Apoc_Goa_FullMoonLineup`), *Perimeter Soundcheck* (`Apoc_Goa_PerimeterSoundcheck`)
     - **Vault-Born**: *Overclock Reactor Core* (`Apoc_Vault_OverclockReactor`), *Surface Telemetry Expedition* (`Apoc_Vault_SurfaceTelemetry`)
     - **The Ink-Bound**: *Rite of the Palimpsest* (`Apoc_InkBound_RitePalimpsest`), *Consecrate the Trophy-Hides* (`Apoc_InkBound_TrophyHides`)
     - **Echo-9**: *Hijack Dead Frequencies* (`Apoc_Echo9_HijackFrequencies`), *Decrypt Pre-War Archive* (`Apoc_Echo9_DecryptArchive`)

3. **Layer 3 — Future-Proofing**
   - All event IDs use faction prefixes (`Apoc_Global_`, `Apoc_Planalto_`, `Apoc_Goa_`, `Apoc_Vault_`, `Apoc_InkBound_`, `Apoc_Echo9_`).
   - Upcoming factions (*The Spore-Sworn* → `Apoc_SporeSworn_*`, *Project Vostok-Zero* → `Apoc_Vostok_*`) can be appended to `Buildings.json` and `Events.json` without touching existing entries.

## Installation (iOS TestFlight / GitHub)

- **Via Google Drive Direct Link**: In Unciv, go to **Mods → Download mod from URL** and paste the direct `uc?export=download&id=...` URL.
- **Via GitHub**: Push the contents of `Apocalypto-Events-Decisions/` to a GitHub repository tagged with `unciv-mod` and `unciv-mod-modsofmods`, then install via the repo URL in Unciv's Mod Manager.
- **Active Load Order**: Select **DeCiv 2** as the Base Ruleset, then enable **Outlaws of the Wastes**, **Forgotten Factions**, **Apocalypto-Civs**, and **Apocalypto Events Decisions** as Extension Mods.
