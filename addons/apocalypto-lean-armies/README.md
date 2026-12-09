# Apocalypto Lean Armies & Logistics (v3)

Standalone unit-limiting addon (`unciv-mod-modsofmods`) for **DeCiv 2 + Outlaws of the Wastes (OLOTW) + Forgotten Factions (FF) + Apocalypto-Civs**, tuned to eliminate AI unit carpets while keeping both peaceful and aggressive AIs functional.

## What Changed in v3
1. **Empire-Scaled Logistics Income:** Added `+1 Logistics/turn` per owned city (`<for every [Cities]>`) on top of `+5` peace / `+10` war base (up to `30`, or `50` with `Sovereignty`/`Supremacy`), so mid-size empires don't bleed into negative Logistics during peacetime.
2. **Removed `-10` Logistics Unhappiness Death Spiral:** Overextending still applies `-10%` to `-50%` Military Strength and triggers the `-35%` AI military Production brake below `5` Logistics, without collapsing AI city Happiness.
3. **Balanced Peaceful AI Defense:** Removed the always-on `-15%` AI Military Production penalty (keeping only the `-35%` brake below `5` Logistics) and adjusted `aiUnitCostModifier` to `0.9` (`Prince`) / `0.75` (`King`) / `0.7` (`Emperor`) / `0.65` (`Immortal`) / `0.6` (`Deity`).
