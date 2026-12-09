package com.unciv.apocalypto

import com.unciv.models.ruleset.Ruleset
import com.unciv.models.ruleset.RulesetCache
import com.unciv.models.ruleset.unique.GameContext
import com.unciv.models.ruleset.unique.Unique
import com.unciv.models.ruleset.validation.RulesetErrorSeverity
import com.unciv.testing.BaseTestRunner
import com.unciv.testing.TestGame
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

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
}
