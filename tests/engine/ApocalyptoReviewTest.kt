package com.unciv.apocalypto

import com.unciv.models.ruleset.Building
import com.unciv.models.ruleset.Ruleset
import com.unciv.models.ruleset.RulesetCache
import com.unciv.models.ruleset.unique.GameContext
import com.unciv.models.ruleset.unique.Unique
import com.unciv.models.ruleset.validation.RulesetErrorSeverity
import com.unciv.testing.BaseTestRunner
import com.unciv.testing.TestGame
import com.unciv.testing.RedirectOutput
import com.unciv.testing.RedirectPolicy
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RedirectOutput(RedirectPolicy.Show)
@RunWith(BaseTestRunner::class)
class ApocalyptoReviewTest {
    private fun load(): Pair<Ruleset, Ruleset> {
        TestGame()
        val errors = RulesetCache.loadRulesets(consoleMode = true)
        assertTrue(errors.joinToString("\n"), errors.isEmpty())
        return RulesetCache["DeCiv 2 stable control"]!! to RulesetCache["DeCiv 2"]!!
    }

    private fun blocking(ruleset: Ruleset): Set<String> {
        return ruleset.getErrorList()
            .filter { it.errorSeverityToReport >= RulesetErrorSeverity.ErrorOptionsOnly }
            .map { it.text.replace("DeCiv 2 stable control", "DeCiv 2") }.toSet()
    }

    @Test
    fun candidatePreservesProgressionAndCorrectsWeapons() {
        val (stable, candidate) = load()
        assertTrue(candidate.modOptions.isBaseRuleset)
        assertEquals("Rifling", candidate.units["Hussar"]!!.requiredTech)
        assertEquals(stable.buildings["Search for Survivors"]!!.uniques,
            candidate.buildings["Search for Survivors"]!!.uniques)
        val weapons = candidate.cityStateTypes["Weapons"]!!
        assertTrue(weapons.friendBonusUniques.contains("Provides [{Military} {Land}] units every ≈[20] turns"))
        assertTrue(weapons.allyBonusUniques.contains("Provides [{Military} {Land}] units every ≈[17] turns"))
        val newErrors = blocking(candidate) - blocking(stable)
        assertTrue("New base errors: " + newErrors.joinToString("\n"), newErrors.isEmpty())
    }

    @Test
    fun combinedRulesetReview() {
        val (stable, candidate) = load()
        val names = listOf("Outlaws of the Wastes", "Forgotten Factions",
            "Apocalypto-civs", "Apocalypto-leader-portraits", "Apocalypto-lean-armies",
            "Apocalypto-districts", "Apocalypto-events-decisions")
        val extensions = names.map { RulesetCache[it]!! }
        val old = RulesetCache.getComplexRuleset(stable, extensions)
        val updated = RulesetCache.getComplexRuleset(candidate, extensions)
        val oldErrors = blocking(old)
        val newErrors = blocking(updated)
        println("Stable blocking diagnostics:\n" + oldErrors.joinToString("\n"))
        println("Candidate blocking diagnostics:\n" + newErrors.joinToString("\n"))
        assertFalse(updated.nations.containsKey("Nowa Polska"))
        assertFalse(updated.nations.containsKey("Blue Sun"))
        assertTrue("New merged errors: " + (newErrors - oldErrors).joinToString("\n"),
            (newErrors - oldErrors).isEmpty())
        assertTrue("Combined ruleset blocking diagnostics: " + newErrors.joinToString("\n"),
            newErrors.isEmpty())
    }

    @Test
    fun cityCenterConditionalTagsRuntimeProbe() {
        val game = TestGame()
        val facility = game.createBuilding()
        val shelter = game.createBuilding()
        val marker = game.createTileImprovement(
            "Apoc Air Base <in cities with a [${facility.name}]>",
            "Apoc Capital Marker <in cities with a [${shelter.name}]>")
        game.createUnitPromotion(
            "May Paradrop to [{Friendly} {Apoc Air Base}] tiles up to [30] tiles away <in [{Friendly} {Apoc Air Base}] tiles>")
        game.makeHexagonalMap(5)
        val civ = game.addCiv()
        val a = game.addCity(civ, game.getTile(-2, 0))
        val b = game.addCity(civ, game.getTile(2, 0))
        val first = a.getCenterTile()
        val second = b.getCenterTile()
        first.setImprovement(marker.name, civ)
        second.setImprovement(marker.name, civ)
        a.cityConstructions.addBuilding(facility)
        a.cityConstructions.addBuilding(shelter)
        assertTrue(first.matchesFilter("{Friendly} {Apoc Air Base}", civ))
        assertFalse(second.matchesFilter("{Friendly} {Apoc Air Base}", civ))
        assertTrue(first.matchesFilter("Apoc Capital Marker", civ))
        assertFalse(second.matchesFilter("Apoc Capital Marker", civ))
        val growth = Unique("[+15]% growth [in all cities] <within [6] tiles of a [Apoc Capital Marker]>")
        assertTrue(growth.conditionalsApply(GameContext(b)))
        a.cityConstructions.removeBuilding(shelter.name)
        assertFalse(growth.conditionalsApply(GameContext(b)))
        val diagnostics = game.ruleset.getErrorList().filter {
            it.text.contains("Apoc Air Base") || it.text.contains("Apoc Capital Marker")
        }
        println("Conditional tag diagnostics:\n" +
            diagnostics.joinToString("\n") { it.errorSeverityToReport.name + ": " + it.text })
        // Runtime success is not equivalent to clean Mod Checker acceptance.
        assertTrue("Blocking tag diagnostics: " + diagnostics.joinToString("\n") { it.text },
            diagnostics.none { it.errorSeverityToReport >= RulesetErrorSeverity.ErrorOptionsOnly })
    }
    @Test
    fun actualOutlawsTerrainOverlayReview() {
        val (_, candidate) = load()
        val extensions = listOf("Outlaws of the Wastes", "Forgotten Factions",
            "Apocalypto-civs", "Apocalypto-leader-portraits", "Apocalypto-lean-armies",
            "Apocalypto-districts", "Apocalypto-events-decisions").map { RulesetCache[it]!! }
        val patch = RulesetCache["Apocalypto-Terrain-Review"]!!
        val control = RulesetCache.getComplexRuleset(candidate, extensions)
        val revised = RulesetCache.getComplexRuleset(candidate, extensions + patch)
        val center = revised.tileImprovements["City center"]!!
        assertTrue(center.uniques.containsAll(control.tileImprovements["City center"]!!.uniques))
        assertTrue(center.uniques.contains("Urban area"))
        for (terrain in listOf("Forest", "Jungle")) {
            assertEquals(control.terrains[terrain]!!.uniques, revised.terrains[terrain]!!.uniques)
            assertTrue(revised.terrains[terrain]!!.uniques.contains("Urban area"))
        }
        assertEquals(control.tileImprovements["Borough"]!!.uniques, revised.tileImprovements["Borough"]!!.uniques)
        assertEquals(control.tileImprovements["Jungle Replanting Zone"]!!.uniques,
            revised.tileImprovements["Jungle Replanting Zone"]!!.uniques)
        val baseline = control.getErrorList().map { it.errorSeverityToReport.name + ": " + it.text }.toSet()
        val all = revised.getErrorList()
        val added = all.filter { (it.errorSeverityToReport.name + ": " + it.text) !in baseline }
        val relevant = all.filter { listOf("Air Base", "Capital Marker", "Urban area", "Airlift", "Eden Reclamation Project").any { key -> it.text.contains(key) } }
        println("TERRAIN_REVIEW_ALL_RELEVANT:\n" + relevant.joinToString("\n") { it.errorSeverityToReport.name + ": " + it.text })
        println("TERRAIN_REVIEW_NEW_DIAGNOSTICS:\n" + added.joinToString("\n") { it.errorSeverityToReport.name + ": " + it.text })
        assertTrue("New non-OK diagnostics: " + added.joinToString("\n") { it.text },
            added.none { it.errorSeverityToReport > RulesetErrorSeverity.OK })
    }

    @Test
    fun actualCityCenterAcrossBiomesAndDistanceBoundary() {
        load()
        val patch = RulesetCache["Apocalypto-Terrain-Review"]!!
        val game = TestGame()
        // Exact review improvement; minimal named building stand-ins in an isolated vanilla map.
        game.ruleset.tileImprovements["City center"] = patch.tileImprovements["City center"]!!
        val facility = Building().apply { name = "Aerospace Facility"; ruleset = game.ruleset }
        val shelter = Building().apply { name = "Bomb Shelter"; ruleset = game.ruleset }
        game.ruleset.buildings[facility.name] = facility
        game.ruleset.buildings[shelter.name] = shelter
        game.makeHexagonalMap(8)
        val civ = game.addCiv()
        val tiles = listOf(game.getTile(-6, 0), game.getTile(0, 0), game.getTile(5, 0))
        for ((tile, terrain) in tiles.zip(listOf("Desert", "Grassland", "Plains"))) {
            tile.baseTerrain = terrain
            tile.setTerrainTransients()
        }
        val a = game.addCity(civ, tiles[0])
        val b = game.addCity(civ, tiles[1])
        val c = game.addCity(civ, tiles[2])
        assertTrue(tiles.all { it.improvement == "City center" && it.matchesFilter("Urban area", civ) })
        val airlift = Unique(patch.unitPromotions["Airlift"]!!.uniques.single())
        val growth = Unique(patch.buildings["Eden Reclamation Project"]!!.uniques.first())
        a.cityConstructions.addBuilding(facility)
        a.cityConstructions.addBuilding(shelter)
        assertTrue(airlift.conditionalsApply(GameContext(a)))
        assertFalse(airlift.conditionalsApply(GameContext(b)))
        assertFalse(tiles[1].matchesFilter(airlift.params[0], civ))
        b.cityConstructions.addBuilding(facility)
        assertTrue(tiles[1].matchesFilter(airlift.params[0], civ))
        assertFalse(tiles[2].matchesFilter(airlift.params[0], civ))
        assertTrue(growth.conditionalsApply(GameContext(b)))
        assertFalse(growth.conditionalsApply(GameContext(c)))
        a.cityConstructions.removeBuilding(shelter.name)
        assertFalse(growth.conditionalsApply(GameContext(b)))
        b.cityConstructions.removeBuilding(facility.name)
        assertFalse(tiles[1].matchesFilter(airlift.params[0], civ))
        println("TERRAIN_REVIEW_RUNTIME: city center founded on Desert, Grassland, Plains; building-gated filters, radius and removal verified")
    }
}
