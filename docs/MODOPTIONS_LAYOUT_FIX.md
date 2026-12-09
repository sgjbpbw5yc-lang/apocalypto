# ModOptions layout fix

TestFlight 5.0.6 (1585) reported incorrectly defined Apocalypto and Lean Armies mods: ModOptions should be in jsons. All five authored addons had duplicate root-level ModOptions.json metadata and canonical jsons/ModOptions.json. Removed only the root copies; retained every canonical file byte-for-byte, including Lean Armies constants and removal lists. Source validator rejects root-level options and requires jsons/ModOptions.json. Release gate checks the exact options path and uniqueness in each archive. Prior releases/installed copies may still contain the duplicate. Reinstall after corrected release; mobile retest required.

Forgotten Factions has no ModOptions in the pinned source. Its distributed package now explicitly serializes the default extension status (`isBaseRuleset: false`); the fork and gameplay data are unchanged. DeCiv 2 and Outlaws already have the canonical file.
