# Apocalypto Stack Context

## Target Platform & Gameplay Baseline
- **Device:** iPhone SE (2020), Unciv iOS TestFlight (`Mods -> Download mod from URL`)
- **Match Baseline:** Quick speed (`0.67x`, 330 turns), King or Level Playing Field AI difficulty
- **Total Roster Target:** 41 major civilizations (`DeCiv 2` + `Outlaws` + `Forgotten Factions` + `Apocalypto-Civs`)

## Upstream Patch Forks (`upstream-patches/`)
- `deciv-2` -> `sgjbpbw5yc-lang/Deciv-2_testdonotdownload`
- `outlaws-of-the-wastes` -> `sgjbpbw5yc-lang/OLOTW_testdonotdownload` (`Nowa Polska` removed)
- `forgotten-factions` -> `sgjbpbw5yc-lang/FF-for-Deciv_testdonotdownload` (`Blue Sun` removed)

## Apocalypto-Civs Status
- **Completed & Sprited (5):**
  1. `Planalto Central` (`Iracema`)
  2. `Goa Frequency` (`Surya`)
  3. `Vault-Born` (`Mara Vance`) — non-adjacent `G.E.C.K. Biodome`, `Overseer's Protocol` (+1S/specialist), non-stacking Hill/Jungle
  4. `The Ink-Bound` (`Arch-Scribe Vael`)
  5. `Echo-9` (`Avatar Terminal 9`) — `Maintenance Chassis`-only `Signal Relay Pylon`, `CRT Telemetry Bank`, `Proxy-Frame Mk.I` (`Static Carrier`)
- **Queued Next:** `The Spore-Sworn` (`Arch-Mycologist Sylva`), `Project Vostok-Zero` (`Director-Cosmonaut Yelena Morozova`), `Al-Ribat of the Sahel`, `Marrow-Kin`

## Companion Addons
- **apocalypto-leader-portraits:** 41-leader `2048x2048` Linear atlas. Art style: matte, low-saturation weathered field-journal tone on softly stained biome-tinted paper.
- **apocalypto-lean-armies:** Hybrid Option C (`-1` Unit Supply per `3` pop, `+25%` military maintenance, `-15%` AI military production, `Logistics` stockpile `+5` peace / `+10` war, cap `50`/`75`, `>35` gives `+15%` Strength, `Low Tech` exempt).
- **apocalypto-districts:** 7-district addon (food district named `Reclamation Terraces` to avoid colliding visually with `G.E.C.K. Biodome`).
- **apocalypto-events-decisions:** 1 narrative Unique Event + 2 Capital National Projects per civ across all 41 civs; era-scaled payouts; `<upon turn end>`, `<for [Human player]>` / `<for [AI player]>` guards; `Apoc_*` prefixes.
