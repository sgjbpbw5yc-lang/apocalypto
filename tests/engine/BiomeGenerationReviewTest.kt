package com.unciv.apocalypto

import com.unciv.logic.map.MapParameters
import com.unciv.logic.map.MapShape
import com.unciv.logic.map.MapSize
import com.unciv.logic.map.MapType
import com.unciv.logic.map.mapgenerator.MapGenerator
import com.unciv.models.ruleset.Ruleset
import com.unciv.models.ruleset.RulesetCache
import com.unciv.models.ruleset.validation.RulesetErrorSeverity
import com.unciv.testing.BaseTestRunner
import com.unciv.testing.RedirectOutput
import com.unciv.testing.RedirectPolicy
import com.unciv.testing.TestGame
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RedirectOutput(RedirectPolicy.Show)
@RunWith(BaseTestRunner::class)
class BiomeGenerationReviewTest {
    private val climates = setOf("Wasteland", "Badlands", "Tundra", "Desert", "Permafrost")
    @Test
    fun compareClimateProfilesAndSpatialScale() {
        TestGame()
        val errors = RulesetCache.loadRulesets(consoleMode = true)
        assertTrue(errors.joinToString("\n"), errors.isEmpty())
        val base = RulesetCache["DeCiv 2"]!!
        val extensions = listOf("Outlaws of the Wastes", "Forgotten Factions",
            "Apocalypto-civs", "Apocalypto-leader-portraits", "Apocalypto-lean-armies",
            "Apocalypto-districts", "Apocalypto-events-decisions", "Apocalypto-Terrain-Review").map { RulesetCache[it]!! }
        val control = RulesetCache.getComplexRuleset(base, extensions)
        val v2 = RulesetCache.getComplexRuleset(base, extensions + RulesetCache["Biomes-v2"]!!)
        val v3 = RulesetCache.getComplexRuleset(base, extensions + RulesetCache["Z-Apocalypto-Realistic-Biomes"]!!)
        fun diagnostics(ruleset: Ruleset) = ruleset.getErrorList()
            .filter { it.errorSeverityToReport > RulesetErrorSeverity.OK }
            .map { it.errorSeverityToReport.name + ": " + it.text }.toSet()
        val newDiagnostics = diagnostics(v3) - diagnostics(control)
        assertTrue(newDiagnostics.joinToString("\n"), newDiagnostics.isEmpty())
        for (name in climates) {
            assertEquals(control.terrains[name]!!.uniques.filterNot { it.startsWith("Occurs at temperature between") }.toSet(),
                v3.terrains[name]!!.uniques.filterNot { it.startsWith("Occurs at temperature between") }.toSet())
        }
        assertEquals(control.terrains["Forest"]!!.uniques, v3.terrains["Forest"]!!.uniques)
        assertEquals(control.terrains["Jungle"]!!.uniques, v3.terrains["Jungle"]!!.uniques)
        assertEquals(control.tileImprovements["City center"]!!.uniques, v3.tileImprovements["City center"]!!.uniques)
        println("BIOME_METRICS,profile,scale,seed,climate_tiles,same_neighbor_fraction,largest_patch_fraction,wasteland,badlands,tundra,desert,permafrost")
        for ((label, ruleset) in listOf("control" to control, "v2" to v2, "v3" to v3)) {
            for (scale in listOf(6, 12, 15)) {
                for (seed in listOf(101L, 202L, 303L)) {
                    val params = MapParameters().apply {
                        type = MapType.perlin
                        shape = MapShape.hexagonal
                        mapSize = MapSize.Small
                        worldWrap = false
                        this.seed = seed
                        tilesPerBiomeArea = scale
                    }
                    val map = MapGenerator(ruleset).generateMap(params)
                    val tiles = map.tileList.filter { it.baseTerrain in climates }
                    assertTrue("No climate tiles for $label", tiles.isNotEmpty())
                    val counts = tiles.groupingBy { it.baseTerrain }.eachCount()
                    var same = 0
                    var links = 0
                    for (tile in tiles) for (neighbor in tile.neighbors) {
                        if (neighbor.baseTerrain !in climates) continue
                        links++
                        if (tile.baseTerrain == neighbor.baseTerrain) same++
                    }
                    val remaining = tiles.toMutableSet()
                    var largest = 0
                    while (remaining.isNotEmpty()) {
                        val start = remaining.first()
                        remaining.remove(start)
                        val queue = ArrayDeque(listOf(start))
                        var size = 0
                        while (queue.isNotEmpty()) {
                            val tile = queue.removeFirst()
                            size++
                            for (n in tile.neighbors) {
                                if (n.baseTerrain == start.baseTerrain && remaining.remove(n)) queue.addLast(n)
                            }
                        }
                        largest = maxOf(largest, size)
                    }
                    assertTrue(links > 0)
                    println("BIOME_METRICS,$label,$scale,$seed,${tiles.size},${same.toDouble()/links},${largest.toDouble()/tiles.size}," +
                        listOf("Wasteland", "Badlands", "Tundra", "Desert", "Permafrost").joinToString(",") { (counts[it] ?: 0).toString() })
                }
            }
        }
    }
}
