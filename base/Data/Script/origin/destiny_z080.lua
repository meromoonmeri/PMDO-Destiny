-- Fonctions de capacités Z. Les fiches restent désactivées tant que le choix Z est absent.
-- colere-v1-effets.lua
do
-- Événement de banc : effets visuels centrés sur le lanceur.
function BATTLE_SCRIPT.ColereV1_Charge(owner,ownerChar,context,args)
 local c=context.User
 local pos=RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12)
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('ColereV1_Arriere',3),1)
 a:SetupEmitted(pos,0,c.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Back)
 local b=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('ColereV1_Avant',3),1)
 b:SetupEmitted(pos,0,c.CharDir);DUNGEON:PlayVFXAnim(b,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Flash_Cannon');GAME:WaitFrames(82)
 SOUND:PlayBattleSE('DUN_Explosion');GAME:WaitFrames(98)
end

end

-- dark-body-v2-charge.lua
do
-- Charge de type Ténèbres en arrière du sprite avant la ruée.
function BATTLE_SCRIPT.DarkBodyV2_Charge(owner, ownerChar, context, args)
 local c=context.User
 local pos=RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12)
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('DarkBodyV2_Charge',1),1)
 anim:SetupEmitted(pos,0,c.CharDir);DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Back)
 SOUND:PlayBattleSE('DUN_Dark_Pulse');GAME:WaitFrames(48)
 PrintInfo('[DARK BODY V2] charge terminee')
end

end

-- dracacophonie-v1-effets.lua
do
-- Les dégâts sont conservés par le BattleContext de cette action, pas en variable globale.
function BATTLE_SCRIPT.Dracaco_Charge(owner,ownerChar,context,args)
 local c=context.User;local v=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('Dracaco_Charge',1),1)
 v:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(v,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('_UNK_DUN_Clank');GAME:WaitFrames(72)
end
-- Maintenues comme points d'entrée sans état : les dégâts sont rapportés par le moteur.
function BATTLE_SCRIPT.Dracaco_Avant(owner,ownerChar,context,args) end
function BATTLE_SCRIPT.Dracaco_Apres(owner,ownerChar,context,args) end
function CONDITION_SCRIPT.Dracaco_BonusSiTouche(owner,ownerChar,context,args)
 local total=luanet.ctype(PMDC.Dungeon.TotalHPLost)
 local touche=context:GetContextStateInt(total,true,0)>0
 PrintInfo('[DRACACO BONUS] activer='..tostring(touche))
 -- L'itérateur du moteur ne transmet qu'une valeur yield, pas return.
 if touche then coroutine.yield(true) end
end

end

-- electro-surf-v5-charge.lua
do
-- Préparation de la vague électrique, en arrière du sprite natif de Raichu d'Alola.
function BATTLE_SCRIPT.ElectroSurfV5_Charge(owner, ownerChar, context, args)
 local c=context.User
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('ElectroSurfV5_Charge',1),1)
 anim:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Back)
 SOUND:PlayBattleSE('DUN_Charge_Beam_2')
 GAME:WaitFrames(96)
 PrintInfo('[ELECTRO SURF Z] charge et formation de la sphère terminées')
end

end

-- eruption-geo-v2-evenement.lua
do
-- Échantillons de terrain calculés depuis les ressources PMDO disponibles.
local GEO_V2_PALETTES = {
  ["amp_plains_floor"] = "pierre",
  ["amp_plains_secondary"] = "bleute",
  ["amp_plains_wall"] = "pierre",
  ["apple_woods_floor"] = "foret",
  ["apple_woods_secondary"] = "terre",
  ["apple_woods_wall"] = "verdure",
  ["barren_valley_floor"] = "sombre",
  ["barren_valley_secondary"] = "sombre",
  ["barren_valley_wall"] = "sombre",
  ["beach_cave_floor"] = "sable",
  ["beach_cave_secondary"] = "bleute",
  ["beach_cave_wall"] = "bleute",
  ["brine_cave_floor"] = "terre",
  ["brine_cave_secondary"] = "sombre",
  ["brine_cave_wall"] = "sombre",
  ["buried_relic_1_floor"] = "sable",
  ["buried_relic_1_secondary"] = "terre",
  ["buried_relic_1_wall"] = "foret",
  ["buried_relic_2_floor"] = "foret",
  ["buried_relic_2_secondary"] = "foret",
  ["buried_relic_2_sky_secondary"] = "terre",
  ["buried_relic_2_wall"] = "sable",
  ["buried_relic_3_floor"] = "foret",
  ["buried_relic_3_secondary"] = "terre",
  ["buried_relic_3_wall"] = "terre",
  ["chasm_cave_1_floor"] = "sombre",
  ["chasm_cave_1_wall"] = "sombre",
  ["chasm_cave_2_floor"] = "verdure",
  ["chasm_cave_2_wall"] = "sombre",
  ["concealed_ruins_floor"] = "verdure",
  ["concealed_ruins_secondary"] = "sombre",
  ["concealed_ruins_wall"] = "verdure",
  ["copper_quarry_floor"] = "verdure",
  ["copper_quarry_secondary"] = "sombre",
  ["craggy_coast_floor"] = "bleute",
  ["craggy_coast_secondary"] = "bleute",
  ["craggy_coast_wall"] = "sombre",
  ["craggy_peak_floor"] = "pierre",
  ["craggy_peak_secondary"] = "verdure",
  ["craggy_peak_wall"] = "pierre",
  ["crystal_cave_1_floor"] = "bleute",
  ["crystal_cave_1_secondary"] = "bleute",
  ["crystal_cave_1_wall"] = "bleute",
  ["crystal_cave_2_floor"] = "pierre",
  ["crystal_cave_2_secondary"] = "bleute",
  ["crystal_cave_2_wall"] = "terre",
  ["crystal_crossing_floor"] = "pierre",
  ["crystal_crossing_secondary"] = "bleute",
  ["crystal_crossing_wall"] = "bleute",
  ["dark_crater_floor"] = "sombre",
  ["dark_crater_secondary"] = "sombre",
  ["dark_crater_wall"] = "volcan",
  ["dark_hill_1_floor"] = "sombre",
  ["dark_hill_1_secondary"] = "sombre",
  ["dark_hill_1_wall"] = "sombre",
  ["dark_hill_2_floor"] = "sombre",
  ["dark_hill_2_secondary"] = "sombre",
  ["dark_hill_2_wall"] = "sombre",
  ["dark_ice_mountain_floor"] = "pierre",
  ["dark_ice_mountain_peak_floor"] = "pierre",
  ["dark_ice_mountain_peak_secondary"] = "pierre",
  ["dark_ice_mountain_peak_wall"] = "pierre",
  ["dark_ice_mountain_secondary"] = "pierre",
  ["dark_ice_mountain_wall"] = "pierre",
  ["dark_wasteland_floor"] = "sombre",
  ["dark_wasteland_secondary"] = "sombre",
  ["dark_wasteland_wall"] = "sombre",
  ["darknight_relic_floor"] = "sable",
  ["darknight_relic_secondary"] = "pierre",
  ["darknight_relic_wall"] = "terre",
  ["deep_boulder_quarry_floor"] = "sombre",
  ["deep_boulder_quarry_secondary"] = "sombre",
  ["deep_boulder_quarry_wall"] = "sombre",
  ["deep_dark_crater_floor"] = "sombre",
  ["deep_dark_crater_secondary"] = "sombre",
  ["deep_dark_crater_wall"] = "volcan",
  ["deep_dusk_forest_1_floor"] = "volcan",
  ["deep_dusk_forest_1_secondary"] = "sombre",
  ["deep_dusk_forest_1_wall"] = "sombre",
  ["deep_dusk_forest_2_floor"] = "sombre",
  ["deep_dusk_forest_2_secondary"] = "sombre",
  ["deep_dusk_forest_2_wall"] = "volcan",
  ["deep_limestone_cavern_floor"] = "foret",
  ["deep_limestone_cavern_secondary"] = "terre",
  ["deep_limestone_cavern_wall"] = "terre",
  ["deep_sealed_ruin_floor"] = "sombre",
  ["deep_sealed_ruin_secondary"] = "sombre",
  ["deep_sealed_ruin_wall"] = "sombre",
  ["desert_region_floor"] = "sable",
  ["desert_region_secondary"] = "pierre",
  ["desert_region_wall"] = "sable",
  ["drenched_bluff_floor"] = "neige",
  ["drenched_bluff_isolated"] = "volcan",
  ["drenched_bluff_secondary"] = "bleute",
  ["drenched_bluff_wall"] = "volcan",
  ["dusk_forest_1_floor"] = "sombre",
  ["dusk_forest_1_secondary"] = "sombre",
  ["dusk_forest_1_wall"] = "sombre",
  ["dusk_forest_2_floor"] = "sombre",
  ["dusk_forest_2_secondary"] = "sombre",
  ["dusk_forest_2_wall"] = "sombre",
  ["electric_maze_floor"] = "pierre",
  ["electric_maze_secondary"] = "bleute",
  ["electric_maze_wall"] = "pierre",
  ["far_amp_plains_floor"] = "foret",
  ["far_amp_plains_secondary"] = "verdure",
  ["far_amp_plains_wall"] = "foret",
  ["final_maze_2_floor"] = "verdure",
  ["final_maze_2_secondary"] = "foret",
  ["final_maze_2_wall"] = "sable",
  ["foggy_forest_floor"] = "pierre",
  ["foggy_forest_secondary"] = "pierre",
  ["foggy_forest_wall"] = "pierre",
  ["forest_area_floor"] = "verdure",
  ["forest_area_secondary"] = "verdure",
  ["forest_area_wall"] = "verdure",
  ["forest_path_floor"] = "verdure",
  ["forest_path_secondary"] = "verdure",
  ["forest_path_wall"] = "verdure",
  ["frosty_forest_floor"] = "neige",
  ["frosty_forest_secondary"] = "neige",
  ["frosty_forest_wall"] = "neige",
  ["future_temporal_spire_floor"] = "sombre",
  ["future_temporal_spire_secondary"] = "sombre",
  ["future_temporal_spire_wall"] = "sombre",
  ["future_temporal_tower_floor"] = "sombre",
  ["future_temporal_tower_secondary"] = "sombre",
  ["future_temporal_tower_wall"] = "sombre",
  ["golden_chamber_floor"] = "sombre",
  ["golden_chamber_secondary"] = "sombre",
  ["golden_chamber_wall"] = "volcan",
  ["grass_maze_floor"] = "foret",
  ["grass_maze_secondary"] = "terre",
  ["grass_maze_wall"] = "verdure",
  ["great_canyon_floor"] = "sable",
  ["great_canyon_secondary"] = "terre",
  ["great_canyon_wall"] = "terre",
  ["hidden_highland_floor"] = "verdure",
  ["hidden_highland_secondary"] = "verdure",
  ["hidden_highland_wall"] = "verdure",
  ["hidden_land_floor"] = "verdure",
  ["hidden_land_secondary"] = "verdure",
  ["hidden_land_wall"] = "foret",
  ["high_cave_area_floor"] = "foret",
  ["high_cave_area_secondary"] = "terre",
  ["high_cave_area_wall"] = "terre",
  ["howling_forest_1_floor"] = "terre",
  ["howling_forest_1_secondary"] = "verdure",
  ["howling_forest_1_wall"] = "verdure",
  ["howling_forest_2_floor"] = "sombre",
  ["howling_forest_2_secondary"] = "verdure",
  ["howling_forest_2_wall"] = "foret",
  ["ice_aegis_cave_floor"] = "sombre",
  ["ice_aegis_cave_secondary"] = "sombre",
  ["ice_aegis_cave_wall"] = "verdure",
  ["ice_maze_floor"] = "pierre",
  ["ice_maze_secondary"] = "bleute",
  ["ice_maze_wall"] = "bleute",
  ["icicle_forest_floor"] = "pierre",
  ["icicle_forest_secondary"] = "pierre",
  ["icicle_forest_wall"] = "pierre",
  ["joyous_tower_floor"] = "pierre",
  ["joyous_tower_secondary"] = "bleute",
  ["joyous_tower_wall"] = "pierre",
  ["lapis_cave_floor"] = "neige",
  ["lapis_cave_secondary"] = "bleute",
  ["lapis_cave_wall"] = "bleute",
  ["lightning_field_floor"] = "foret",
  ["lightning_field_secondary"] = "pierre",
  ["lightning_field_wall"] = "foret",
  ["limestone_cavern_floor"] = "foret",
  ["limestone_cavern_secondary"] = "foret",
  ["limestone_cavern_wall"] = "foret",
  ["lost_wood_floor"] = "verdure",
  ["lost_wood_secondary"] = "verdure",
  ["lost_wood_wall"] = "verdure",
  ["lower_brine_cave_floor"] = "foret",
  ["lower_brine_cave_secondary"] = "verdure",
  ["lower_brine_cave_wall"] = "verdure",
  ["lush_prairie_floor"] = "foret",
  ["lush_prairie_secondary"] = "foret",
  ["lush_prairie_wall"] = "sable",
  ["magma_cavern_2_floor"] = "foret",
  ["magma_cavern_2_secondary"] = "volcan",
  ["magma_cavern_2_wall"] = "volcan",
  ["magma_cavern_3_floor"] = "volcan",
  ["magma_cavern_3_secondary"] = "volcan",
  ["magma_cavern_3_wall"] = "foret",
  ["meteor_cave_floor"] = "foret",
  ["meteor_cave_secondary"] = "terre",
  ["meteor_cave_wall"] = "foret",
  ["miracle_sea_floor"] = "bleute",
  ["miracle_sea_secondary"] = "bleute",
  ["miracle_sea_wall"] = "pierre",
  ["moonlit_courtyard_2_floor"] = "bleute",
  ["moonlit_courtyard_2_wall"] = "terre",
  ["moonlit_courtyard_3_wall"] = "terre",
  ["moonlit_courtyard_floor"] = "bleute",
  ["moonlit_courtyard_secondary"] = "bleute",
  ["moonlit_courtyard_wall"] = "bleute",
  ["mt_blaze_floor"] = "sable",
  ["mt_blaze_secondary"] = "sable",
  ["mt_blaze_wall"] = "pierre",
  ["mt_bristle_floor"] = "neige",
  ["mt_bristle_secondary"] = "bleute",
  ["mt_bristle_wall"] = "pierre",
  ["mt_faraway_2_floor"] = "neige",
  ["mt_faraway_2_secondary"] = "bleute",
  ["mt_faraway_2_wall"] = "pierre",
  ["mt_faraway_4_floor"] = "pierre",
  ["mt_faraway_4_secondary"] = "bleute",
  ["mt_faraway_4_wall"] = "bleute",
  ["mt_freeze_floor"] = "neige",
  ["mt_freeze_secondary"] = "neige",
  ["mt_freeze_wall"] = "neige",
  ["mt_horn_floor"] = "pierre",
  ["mt_horn_secondary"] = "verdure",
  ["mt_horn_wall"] = "terre",
  ["mt_steel_1_floor"] = "sable",
  ["mt_steel_1_secondary"] = "foret",
  ["mt_steel_1_wall"] = "foret",
  ["mt_steel_2_floor"] = "pierre",
  ["mt_steel_2_secondary"] = "bleute",
  ["mt_steel_2_wall"] = "pierre",
  ["mt_thunder_floor"] = "pierre",
  ["mt_thunder_peak_floor"] = "sable",
  ["mt_thunder_peak_secondary"] = "foret",
  ["mt_thunder_peak_wall"] = "pierre",
  ["mt_thunder_secondary"] = "bleute",
  ["mt_thunder_wall"] = "pierre",
  ["mt_travail_floor"] = "terre",
  ["mt_travail_secondary"] = "sombre",
  ["mt_travail_wall"] = "sombre",
  ["murky_cave_floor"] = "foret",
  ["murky_cave_secondary"] = "volcan",
  ["murky_cave_wall"] = "terre",
  ["murky_forest_floor"] = "sombre",
  ["murky_forest_secondary"] = "sombre",
  ["murky_forest_wall"] = "sombre",
  ["mystery_jungle_1_floor"] = "volcan",
  ["mystery_jungle_1_secondary"] = "sombre",
  ["mystery_jungle_1_wall"] = "verdure",
  ["mystery_jungle_2_floor"] = "sombre",
  ["mystery_jungle_2_secondary"] = "sombre",
  ["mystery_jungle_2_wall"] = "verdure",
  ["mystifying_forest_floor"] = "volcan",
  ["mystifying_forest_secondary"] = "sombre",
  ["mystifying_forest_wall"] = "volcan",
  ["northern_desert_1_floor"] = "neige",
  ["northern_desert_1_own_wall"] = "volcan",
  ["northern_desert_1_secondary"] = "pierre",
  ["northern_desert_1_wall"] = "terre",
  ["northern_desert_2_floor"] = "sable",
  ["northern_desert_2_own_wall"] = "volcan",
  ["northern_desert_2_secondary"] = "terre",
  ["northern_desert_2_wall"] = "terre",
  ["northern_range_1_floor"] = "pierre",
  ["northern_range_1_secondary"] = "pierre",
  ["northern_range_1_wall"] = "pierre",
  ["northern_range_2_floor"] = "pierre",
  ["northern_range_2_secondary"] = "sombre",
  ["northern_range_2_wall"] = "pierre",
  ["northwind_field_floor"] = "foret",
  ["northwind_field_secondary"] = "terre",
  ["northwind_field_wall"] = "foret",
  ["pitfall_valley_1_floor"] = "sable",
  ["pitfall_valley_1_secondary"] = "pierre",
  ["pitfall_valley_1_wall"] = "sable",
  ["poison_maze_floor"] = "sombre",
  ["poison_maze_secondary"] = "sombre",
  ["poison_maze_wall"] = "terre",
  ["purity_forest_2_floor"] = "sable",
  ["purity_forest_2_secondary"] = "foret",
  ["purity_forest_2_wall"] = "sable",
  ["purity_forest_4_floor"] = "neige",
  ["purity_forest_4_secondary"] = "sable",
  ["purity_forest_4_wall"] = "foret",
  ["purity_forest_6_floor"] = "verdure",
  ["purity_forest_6_secondary"] = "verdure",
  ["purity_forest_6_wall"] = "foret",
  ["purity_forest_7_floor"] = "foret",
  ["purity_forest_7_secondary"] = "foret",
  ["purity_forest_7_wall"] = "foret",
  ["purity_forest_8_floor"] = "sable",
  ["purity_forest_8_secondary"] = "pierre",
  ["purity_forest_8_wall"] = "pierre",
  ["purity_forest_9_floor"] = "foret",
  ["purity_forest_9_secondary"] = "verdure",
  ["purity_forest_9_wall"] = "verdure",
  ["quicksand_cave_floor"] = "sable",
  ["quicksand_cave_secondary"] = "foret",
  ["quicksand_cave_wall"] = "foret",
  ["quicksand_pit_floor"] = "foret",
  ["quicksand_pit_secondary"] = "verdure",
  ["quicksand_pit_wall"] = "verdure",
  ["quicksand_unused_floor"] = "sombre",
  ["quicksand_unused_secondary"] = "sombre",
  ["quicksand_unused_wall"] = "volcan",
  ["rescue_team_maze_floor"] = "terre",
  ["rescue_team_maze_secondary"] = "verdure",
  ["rescue_team_maze_wall"] = "terre",
  ["rock_aegis_cave_floor"] = "sombre",
  ["rock_aegis_cave_secondary"] = "sombre",
  ["rock_aegis_cave_wall"] = "volcan",
  ["rock_maze_floor"] = "sable",
  ["rock_maze_secondary"] = "terre",
  ["rock_maze_wall"] = "pierre",
  ["rock_path_rb_floor"] = "sable",
  ["rock_path_rb_secondary"] = "foret",
  ["rock_path_rb_wall"] = "foret",
  ["rock_path_tds_floor"] = "sombre",
  ["rock_path_tds_secondary"] = "sombre",
  ["rock_path_tds_wall"] = "volcan",
  ["sealed_ruin_floor"] = "volcan",
  ["sealed_ruin_secondary"] = "volcan",
  ["sealed_ruin_wall"] = "sombre",
  ["side_path_floor"] = "neige",
  ["side_path_secondary"] = "pierre",
  ["side_path_wall"] = "foret",
  ["silent_chasm_floor"] = "sable",
  ["silent_chasm_secondary"] = "terre",
  ["silent_chasm_wall"] = "sable",
  ["silver_trench_3_floor"] = "bleute",
  ["silver_trench_3_secondary"] = "bleute",
  ["silver_trench_3_wall"] = "bleute",
  ["sky_peak_4th_pass_floor"] = "verdure",
  ["sky_peak_4th_pass_secondary"] = "verdure",
  ["sky_peak_4th_pass_wall"] = "verdure",
  ["sky_peak_7th_pass_floor"] = "neige",
  ["sky_peak_7th_pass_secondary"] = "neige",
  ["sky_peak_7th_pass_wall"] = "neige",
  ["sky_peak_summit_pass_floor"] = "sombre",
  ["sky_peak_summit_pass_secondary"] = "sombre",
  ["sky_peak_summit_pass_wall"] = "sombre",
  ["sky_ruins_area_floor"] = "bleute",
  ["sky_ruins_area_secondary"] = "bleute",
  ["sky_ruins_area_wall"] = "terre",
  ["sky_ruins_floor"] = "pierre",
  ["sky_ruins_secondary"] = "verdure",
  ["sky_ruins_wall"] = "foret",
  ["sky_tower_floor"] = "neige",
  ["sky_tower_secondary"] = "neige",
  ["sky_tower_wall"] = "neige",
  ["snow_path_floor"] = "neige",
  ["snow_path_secondary"] = "bleute",
  ["snow_path_wall"] = "neige",
  ["solar_cave_1_floor"] = "sable",
  ["solar_cave_1_secondary"] = "foret",
  ["solar_cave_1_wall"] = "foret",
  ["southern_cavern_1_floor"] = "neige",
  ["southern_cavern_1_secondary"] = "pierre",
  ["southern_cavern_1_wall"] = "bleute",
  ["southern_cavern_2_floor"] = "neige",
  ["southern_cavern_2_secondary"] = "bleute",
  ["southern_cavern_2_wall"] = "pierre",
  ["southern_jungle_floor"] = "verdure",
  ["southern_jungle_secondary"] = "sombre",
  ["southern_jungle_wall"] = "volcan",
  ["spacial_cliffs_floor"] = "sombre",
  ["spacial_cliffs_secondary"] = "sombre",
  ["spacial_cliffs_wall"] = "sombre",
  ["spacial_rift_1_floor"] = "sombre",
  ["spacial_rift_1_secondary"] = "sombre",
  ["spacial_rift_1_wall"] = "sombre",
  ["spacial_rift_2_floor"] = "sombre",
  ["spacial_rift_2_secondary"] = "sombre",
  ["spacial_rift_2_wall"] = "sombre",
  ["steam_cave_floor"] = "volcan",
  ["steam_cave_secondary"] = "volcan",
  ["steam_cave_wall"] = "volcan",
  ["steel_aegis_cave_floor"] = "sombre",
  ["steel_aegis_cave_secondary"] = "sombre",
  ["steel_aegis_cave_wall"] = "sombre",
  ["stormy_sea_1_floor"] = "bleute",
  ["stormy_sea_1_secondary"] = "bleute",
  ["stormy_sea_1_wall"] = "bleute",
  ["stormy_sea_2_floor"] = "bleute",
  ["stormy_sea_2_secondary"] = "sombre",
  ["stormy_sea_2_wall"] = "bleute",
  ["surrounded_sea_floor"] = "bleute",
  ["surrounded_sea_secondary"] = "bleute",
  ["surrounded_sea_wall"] = "bleute",
  ["tall_grass"] = "verdure",
  ["tall_grass_blue"] = "sombre",
  ["tall_grass_dark"] = "verdure",
  ["tall_grass_white"] = "pierre",
  ["tall_grass_yellow"] = "terre",
  ["temporal_spire_floor"] = "terre",
  ["temporal_spire_secondary"] = "verdure",
  ["temporal_spire_wall"] = "terre",
  ["temporal_tower_floor"] = "terre",
  ["temporal_tower_secondary"] = "terre",
  ["temporal_tower_wall"] = "pierre",
  ["temporal_unused_floor"] = "pierre",
  ["temporal_unused_secondary"] = "bleute",
  ["temporal_unused_wall"] = "terre",
  ["test_dungeon_floor"] = "bleute",
  ["test_dungeon_secondary"] = "bleute",
  ["test_dungeon_wall"] = "bleute",
  ["the_nightmare_floor"] = "bleute",
  ["the_nightmare_secondary"] = "sombre",
  ["the_nightmare_wall"] = "bleute",
  ["thunderwave_cave_floor"] = "sable",
  ["thunderwave_cave_secondary"] = "foret",
  ["thunderwave_cave_wall"] = "sable",
  ["tiny_meadow_floor"] = "foret",
  ["tiny_meadow_secondary"] = "foret",
  ["tiny_meadow_wall"] = "foret",
  ["tiny_woods_floor"] = "sable",
  ["tiny_woods_secondary"] = "foret",
  ["tiny_woods_wall"] = "sable",
  ["treeshroud_forest_1_floor"] = "verdure",
  ["treeshroud_forest_1_secondary"] = "volcan",
  ["treeshroud_forest_1_wall"] = "verdure",
  ["treeshroud_forest_2_floor"] = "terre",
  ["treeshroud_forest_2_secondary"] = "volcan",
  ["treeshroud_forest_2_wall"] = "verdure",
  ["unused_brine_cave_floor"] = "neige",
  ["unused_brine_cave_secondary"] = "bleute",
  ["unused_brine_cave_wall"] = "terre",
  ["unused_steam_cave_floor"] = "terre",
  ["unused_steam_cave_secondary"] = "verdure",
  ["unused_steam_cave_wall"] = "volcan",
  ["unused_waterfall_pond_floor"] = "sable",
  ["unused_waterfall_pond_secondary"] = "foret",
  ["unused_waterfall_pond_wall"] = "terre",
  ["uproar_forest_floor"] = "sable",
  ["uproar_forest_secondary"] = "foret",
  ["uproar_forest_wall"] = "foret",
  ["vast_ice_mountain_floor"] = "sombre",
  ["vast_ice_mountain_peak_floor"] = "bleute",
  ["vast_ice_mountain_peak_secondary"] = "sombre",
  ["vast_ice_mountain_peak_wall"] = "bleute",
  ["vast_ice_mountain_secondary"] = "sombre",
  ["vast_ice_mountain_wall"] = "sombre",
  ["water_maze_floor"] = "bleute",
  ["water_maze_secondary"] = "bleute",
  ["water_maze_wall"] = "verdure",
  ["waterfall_cave_floor"] = "terre",
  ["waterfall_cave_secondary"] = "volcan",
  ["waterfall_cave_wall"] = "bleute",
  ["waterfall_pond_floor"] = "bleute",
  ["waterfall_pond_secondary"] = "bleute",
  ["waterfall_pond_wall"] = "bleute",
  ["wayward_wetlands_1_wall"] = "volcan",
  ["wayward_wetlands_2_wall"] = "volcan",
  ["western_cave_1_floor"] = "sable",
  ["western_cave_1_secondary"] = "pierre",
  ["western_cave_1_wall"] = "foret",
  ["western_cave_2_floor"] = "pierre",
  ["western_cave_2_secondary"] = "bleute",
  ["western_cave_2_wall"] = "terre",
  ["wish_cave_1_floor"] = "bleute",
  ["wish_cave_1_secondary"] = "bleute",
  ["wish_cave_1_wall"] = "pierre",
  ["wish_cave_2_floor"] = "neige",
  ["wish_cave_2_secondary"] = "pierre",
  ["wish_cave_2_wall"] = "foret",
  ["world_abyss_2_floor"] = "sombre",
  ["world_abyss_2_secondary"] = "sombre",
  ["world_abyss_2_wall"] = "sombre",
  ["wyvern_hill_floor"] = "foret",
  ["wyvern_hill_secondary"] = "terre",
  ["wyvern_hill_wall"] = "foret",
  ["zero_isle_east_3_floor"] = "sombre",
  ["zero_isle_east_3_secondary"] = "sombre",
  ["zero_isle_east_3_wall"] = "sombre",
  ["zero_isle_east_4_floor"] = "sombre",
  ["zero_isle_east_4_secondary"] = "sombre",
  ["zero_isle_east_4_wall"] = "sombre",
  ["zero_isle_south_1_floor"] = "sable",
  ["zero_isle_south_1_secondary"] = "bleute",
  ["zero_isle_south_1_wall"] = "verdure",
  ["zero_isle_south_2_floor"] = "pierre",
  ["zero_isle_south_2_secondary"] = "sombre",
  ["zero_isle_south_2_wall"] = "pierre",
}
function BATTLE_SCRIPT.GeoSismiqueV2_Preparer(owner, ownerChar, context, args)
 local map = _ZONE.CurrentMap
 local tile = map:GetTile(context.User.CharLoc)
 local terrain = tile.Data.ID
 if terrain == 'water' or terrain == 'water_poison' then
  _DUNGEON:LogMsg('Impossible de provoquer cette éruption depuis l’eau !')
  context.CancelState.Cancel = true
  PrintInfo('[GEO V2 EAU] refus terrain='..terrain..' pp-inchanges')
  return
 end
 local key = tile.Data.TileTex.AutoTileset
 if key == '' then
  if map.TextureMap:ContainsKey(terrain) then
   local tex = map.TextureMap[terrain]
   if tex then key = tex.AutoTileset end
  end
 end
 local pal = GEO_V2_PALETTES[key] or 'terre'
 context.HitboxAction.PreActions[0].Emitter.Anim.Anim.AnimIndex = 'GeoV2_Fissure_'..pal
 context.Data.HitFX.Emitter.Anim.Anim.AnimIndex = 'GeoV2_Pointe_'..pal
 PrintInfo('[GEO V2 BIOME] autotile='..tostring(key)..' palette='..pal..' terrain='..terrain)
end

end

-- fureur-plumes-v2-charge.lua
do
-- Animation de préparation V2 ; particules petites, le sprite natif reste visible.
function BATTLE_SCRIPT.FureurPlumesV2_Charge(owner, ownerChar, context, args)
 local c=context.User
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('FureurV2_Charge',1),1)
 anim:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Back)
 SOUND:PlayBattleSE('DUN_Dark_Pulse')
 local fly=RogueEssence.Dungeon.CharAnimFly(5);fly.AnimLoc=c.CharLoc;fly.CharDir=c.CharDir
 DUNGEON:CharSetAction(c,fly)
 GAME:WaitFrames(40)
 PrintInfo('[FUREUR PLUMES V2] preparation terminee')
end

end

-- giga-tonnerre-charge.lua
do
function BATTLE_SCRIPT.GigaTonnerre_Charge(owner, ownerChar, context, args)
 local c=context.User
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('GigaTonnerre_Charge',2),1)
 anim:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Charge')
 GAME:WaitFrames(55)
 PrintInfo('[GIGA Z] charge terminée')
end

end

-- helio-v1-effets.lua
do
-- Le filtrage du talent est local au traitement de la touche dans le moteur.
function BATTLE_SCRIPT.HelioV1_Charge(owner,ownerChar,context,args)
 local c=context.User;local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('HelioV1_Charge',1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Charge_Beam');GAME:WaitFrames(64)
end
function BATTLE_SCRIPT.HelioV1_IgnoreTalentEtBreche(owner,ownerChar,context,args)
 local t=context.Target
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('HelioV1_Breche',1),1)
 a:SetupEmitted(RogueElements.Loc(t.CharLoc.X*24+12,t.CharLoc.Y*24+12),0,t.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Flash_Cannon');GAME:WaitFrames(54)
end
function BATTLE_SCRIPT.HelioV1_RestaureTalent(owner,ownerChar,context,args)
 -- Aucun état du Pokémon à restaurer.
end

end

-- impact-choupinova-v2-rotation.lua
do
-- Banc V2 : aura au sol derrière le Pokémon pendant un tour complet de ses huit vues.
function BATTLE_SCRIPT.ChoupinovaV2_Rotation(owner, ownerChar, context, args)
 local c = context.User
 local original = c.CharDir
 local dirs = {Direction.Down, Direction.DownLeft, Direction.Left, Direction.UpLeft, Direction.Up, Direction.UpRight, Direction.Right, Direction.DownRight}
 local start = 1
 for i,v in ipairs(dirs) do if v == original then start = i end end
 local aura = RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('ChoupinovaV2_Aura', 2), 1)
 aura:SetupEmitted(RogueElements.Loc(c.CharLoc.X * 24 + 12, c.CharLoc.Y * 24 + 12), 0, original)
 DUNGEON:PlayVFXAnim(aura, RogueEssence.Content.DrawLayer.Back)
 SOUND:PlayBattleSE('DUN_Charm')
 for i=1,8 do
  DUNGEON:CharSetAction(c, RogueEssence.Dungeon.CharAnimIdle(c.CharLoc, dirs[((start-1+i)%8)+1]))
  GAME:WaitFrames(5)
 end
 DUNGEON:CharSetAction(c, RogueEssence.Dungeon.CharAnimIdle(c.CharLoc, original))
 PrintInfo('[CHOUPINOVA V2] tour complet : direction restaurée='..tostring(c.CharDir))
end

end

-- neuf-pour-un-v2-visuel.lua
do
-- Effet de banc : les huit silhouettes sont des sprites visuels, pas des alliés invoqués.
function BATTLE_SCRIPT.NeufPourUnV2_Visuel(owner, ownerChar, context, args)
 local c=context.User
 local rayons=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('NeufPourUnV2_Rayons',2),1)
 rayons:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(rayons,RogueEssence.Content.DrawLayer.Back)
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('NeufPourUnV2_Evolitions',2),1)
 anim:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Cosmic_Power')
 GAME:WaitFrames(144)
 PrintInfo('[NEUF POUR UN V2] huit évolutions et rayons terminés')
end

end

-- patati-v5-effets.lua
do
-- Le masquage visuel est limité dans le temps par le moteur, sans statut ajouté.
function BATTLE_SCRIPT.Patati_Charge(owner,ownerChar,context,args)
 local c=context.User
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PatatiV5_Yeux',1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Charm');GAME:WaitFrames(60)
end
function BATTLE_SCRIPT.PatatiV5_Sac(owner,ownerChar,context,args)
 local user,target=context.User,context.Target
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PatatiV5_Sac',1),1)
 a:SetupEmitted(RogueElements.Loc(target.CharLoc.X*24+12,target.CharLoc.Y*24+12),0,target.CharDir)
 DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Shadow_Force')
 target:DestinyHideSprite(120)
 user:DestinyHideSprite(120)
 GAME:WaitFrames(120)
end
function BATTLE_SCRIPT.PatatiV5_ChanceKO(owner,ownerChar,context,args)
 local target=context.Target
 local perdu=context:GetContextStateInt(luanet.ctype(PMDC.Dungeon.HPLost),0)
 if perdu>0 and target.HP>0 then
  local jet=_DATA.Save.Rand:Next(1000)
  PrintInfo('[PATATI V5 KO] tirage='..jet..'/1000')
  if jet==0 then
   PrintInfo('[PATATI V5 KO] DECLENCHE')
   TASK:WaitTask(target:InflictDamage(-1,true,false))
  end
 end
end

end

-- pique-supersonique-v2-decollage.lua
do
-- Décollage avec plumes et images rémanentes du véritable sprite du porteur.
function BATTLE_SCRIPT.PiqueSuperV2_Decollage(owner, ownerChar, context, args)
 local c=context.User
 local plume=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PiqueSuperV2_Plumes',2),1)
 plume:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(plume,RogueEssence.Content.DrawLayer.Front)
 local a=RogueEssence.Dungeon.CharAnimFly(5)
 a.AnimLoc=c.CharLoc; a.CharDir=c.CharDir
 SOUND:PlayBattleSE('DUN_Fly')
 DUNGEON:CharSetAction(c,a)
 for i=1,8 do
  GAME:WaitFrames(3)
  local pos=RogueElements.Loc(c.MapLoc.X,c.MapLoc.Y-c.LocHeight)
  local ghost=RogueEssence.Content.CharAfterImage(pos,c.Appearance:ToCharID(),5,0,c.CharDir,0,11,110,0)
  DUNGEON:PlayVFXAnim(ghost,RogueEssence.Content.DrawLayer.Back)
 end
 PrintInfo('[PIQUE V2 Z] décollage plumes et rémanence terminé')
end

end

-- psycho-pli-banc.lua
do
-- Effet de rendu expérimental : déclenché autour de chaque cible du banc.
function BATTLE_SCRIPT.PsychoPli_Concentration(owner, ownerChar, context, args)
 local c=context.User
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PsychoEX_Concentration',2),1)
 anim:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Back)
 SOUND:PlayBattleSE('DUN_Confusion');GAME:WaitFrames(38)
end
function BATTLE_SCRIPT.PsychoPli_Cible(owner, ownerChar, context, args)
 luanet.load_assembly('RogueEssence')
 local pli=luanet.import_type('PliSpatial.Effet')
 assert(pli,'Bibliothèque de pli introuvable')
 PrintInfo('[PLI SPATIAL] cible '..tostring(context.Target.CharLoc))
 pli.Demarrer(context.Target,60)
 SOUND:PlayBattleSE('DUN_Psybeam')
 GAME:WaitFrames(60)
end

end

-- roches-lames-v3-effets.lua
do
-- Hurlement orienté depuis Lougaroc, avant la frappe sur la cible.
function BATTLE_SCRIPT.RochesLames_Hurlement(owner, ownerChar, context, args)
 local c=context.User
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('RochesLamesV3_Onde',1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Hyper_Voice');GAME:WaitFrames(48)
end
function BATTLE_SCRIPT.RochesLames_EffacerChamps(owner, ownerChar, context, args)
 for _,id in ipairs({'electric_terrain','grassy_terrain','misty_terrain','psychic_terrain'}) do
  if _ZONE.CurrentMap.Status:ContainsKey(id) then
   TASK:WaitTask(_DUNGEON:RemoveMapStatus(id))
   PrintInfo('[ROCHES LAMES CHAMP] retire='..id)
  end
 end
end

end

-- symphonie-v2-charge.lua
do
-- Chant suggéré, bulles d'Aria de l'Écume et naissance de la sphère.
function BATTLE_SCRIPT.OndinesV2_Charge(owner, ownerChar, context, args)
 local c=context.User
 local pos=RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12)
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('OndinesV2_Charge',1),1)
 anim:SetupEmitted(pos,0,c.CharDir);DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Bubble')
 for i=1,4 do
  local p=RogueElements.Loc(pos.X+((i%2)*2-1)*(8+i*3),pos.Y-4-i*3)
  local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('Bubble_Pop_Blue',3),1)
  a:SetupEmitted(p,0,c.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
  GAME:WaitFrames(13)
 end
 GAME:WaitFrames(20);PrintInfo('[SYMPHONIE] formation de la sphere terminee')
end

end

-- trois-dernieres-z-v1-effets.lua
do
-- Le moteur filtre le talent de la cible sans en changer l’état.
local function lance(c,nom,layer,frames)
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(nom,1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir);DUNGEON:PlayVFXAnim(a,layer);GAME:WaitFrames(frames)
end
local function charge(context,tag,son)
 SOUND:PlayBattleSE(son);lance(context.User,tag..'V1_Charge',RogueEssence.Content.DrawLayer.Front,54)
end
local function ignore(context,tag,breche)
 local t=context.Target
 if breche then SOUND:PlayBattleSE('DUN_Flash_Cannon');lance(t,'HelioV1_Breche',RogueEssence.Content.DrawLayer.Front,54) end
end
local function restaure(tag)
 -- Aucun état du Pokémon à restaurer.
end
function BATTLE_SCRIPT.SeleneV1_Charge(o,c,ctx,a) charge(ctx,'Selene','DUN_Shadow_Ball') end
function BATTLE_SCRIPT.SeleneV1_Ignore(o,c,ctx,a) ignore(ctx,'Selene',true) end
function BATTLE_SCRIPT.SeleneV1_Restaure(o,c,ctx,a) restaure('Selene') end
function BATTLE_SCRIPT.ApocalypseV1_Charge(o,c,ctx,a) charge(ctx,'Apocalypse','DUN_Charge_Beam') end
function BATTLE_SCRIPT.ApocalypseV1_Ignore(o,c,ctx,a) ignore(ctx,'Apocalypse',false) end
function BATTLE_SCRIPT.ApocalypseV1_Restaure(o,c,ctx,a) restaure('Apocalypse') end
function BATTLE_SCRIPT.FaucheV1_Charge(o,c,ctx,a) charge(ctx,'Fauche','DUN_Shadow_Force') end
function BATTLE_SCRIPT.ApocalypseV1_Categorie(o,c,ctx,a)
 -- Approximation testable : statistiques affichées sans paliers ni talents modificateurs.
 local kind=luanet.import_type('RogueEssence.Data.BattleData+SkillCategory')
 if ctx.User.Atk>ctx.User.MAtk then ctx.Data.Category=kind.Physical else ctx.Data.Category=kind.Magical end
 PrintInfo('[Apocalypse CATEGORIE] atk='..ctx.User.Atk..' matk='..ctx.User.MAtk..' categorie='..tostring(ctx.Data.Category))
end

end

-- trou-noir-v2-effet-terrain.lua
do
-- Prototype de banc : événement appelé par la fiche de la capacité, pas par le script de test.
-- Les murs standard uniquement sont convertis en sol, sans toucher effets ni indestructibles.
function BATTLE_SCRIPT.TrouNoirV2_BriserMurs(owner, ownerChar, context, args)
  local map = _ZONE.CurrentMap
  local origin = context.User.CharLoc
  TASK:BranchCoroutine(function()
    -- Le vortex a le temps de naître avant la destruction. Le hitbox est lancé plus tard.
    GAME:WaitFrames(30)
    -- Une coroutine retardée ne doit jamais modifier une carte quittée.
    local object=luanet.import_type('System.Object')
    if not object.ReferenceEquals(map, _ZONE.CurrentMap) then
      PrintInfo('[TROU NOIR V2 TERRAIN] carte changée : destruction annulée')
      return
    end
    local count = 0
    for dy=-2,2 do
      for dx=-2,2 do
        local x, y = origin.X + dx, origin.Y + dy
        if x > 0 and y > 0 and x < map.Width-1 and y < map.Height-1 then
          local loc = RogueElements.Loc(x,y)
          local tile = map:GetTile(loc)
          if tile.Data.ID == _DATA.GenWall and tile.Effect.ID == '' then
            tile.Data = RogueEssence.Dungeon.TerrainTile(_DATA.GenFloor)
            count = count + 1
          end
        end
      end
    end
    map:MapModified(RogueElements.Loc(origin.X-3,origin.Y-3), RogueElements.Loc(7,7))
    PrintInfo('[TROU NOIR V2 TERRAIN] murs standards détruits='..count..' centre='..tostring(origin))
  end)
end

end

-- z-v3-salle.lua
do
-- Mise en scène de salle V3 des capacités Z : banques centrées sur le lanceur, jouées par étapes.
-- ArgTable = { Nom='...', Etapes={ { Anims={ {'Banque','Back'|'Front', FrameTime, Hauteur} }, Son='DUN_...', Secousse={min,max,durée}, Attente=n } } }
-- Hauteur (facultative) = LocHeight : remonte une cellule haute pour que son sol dessiné tombe sur la case.
-- Options : Cacher / Montrer (sprite du lanceur masqué puis rendu, ex. Giratina qui plonge dans son portail), Voile,
-- Pose (pose PMDO tenue par le sprite moteur, ex. Yveltal Charge puis Shoot) ; Anims[5] = émise N cases devant.
-- Purement visuel, sauf l'option Murs (destruction réelle des murs standards) et l'option Meteores (murs + dégâts
-- des météores de Rayquaza) ; les autres dégâts restent portés par le HitboxAction.
-- Destruction RÉELLE des murs standards pendant le balayage des lasers (Colère du Gardien d'Alola).
-- Même règle que RemoveTerrainStateEvent(WallTerrainState) / TrouNoirV2_BriserMurs : seuls les murs 'wall' sans effet
-- de case, hors bord de carte, deviennent du sol ; les murs indestructibles ne sont jamais touchés.
-- m = { Rayon=4, Debut=6, Duree=58, Sens=1|-1, N=nombre de lasers, Anim='Wall_Break', Son='DUN_Rock_Smash' }
-- ou m = { Ligne={Portee=8, Largeur=1}, Debut, Duree, ... } : couloir devant le lanceur (ultra-laser de Rayquaza).
-- Caméra (Rayon de la Mort : le cratère à 7 cases reste cadré). Décalage Map.ViewOffset, ajouté par DungeonScene au
-- centre de vue du personnage suivi, interpolé image par image pendant les attentes de la mise en scène ; remis à
-- zéro au début et à la fin de chaque mise en scène.
local cam = { x = 0, y = 0, x0 = 0, y0 = 0, tx = 0, ty = 0, n = 0, i = 0 }
local function cam_viser(tx, ty, n)
 cam.x0, cam.y0, cam.tx, cam.ty, cam.n, cam.i = cam.x, cam.y, tx, ty, math.max(1, n or 1), 0
end
local function cam_pas()
 if cam.i >= cam.n then return end
 cam.i = cam.i + 1; local q = cam.i / cam.n; q = q * q * (3 - 2 * q)
 cam.x = math.floor(cam.x0 + (cam.tx - cam.x0) * q + 0.5); cam.y = math.floor(cam.y0 + (cam.ty - cam.y0) * q + 0.5)
 _ZONE.CurrentMap.ViewOffset = RogueElements.Loc(cam.x, cam.y)
end
local function cam_reinit()
 cam = { x = 0, y = 0, x0 = 0, y0 = 0, tx = 0, ty = 0, n = 0, i = 0 }
 _ZONE.CurrentMap.ViewOffset = RogueElements.Loc(0, 0)
end
local function attendre(n)
 for _ = 1, math.floor(n) do cam_pas(); GAME:WaitFrames(1) end
end

local function briser_murs(c, m)
 local map = _ZONE.CurrentMap; local o = c.CharLoc; local liste = {}
 local secteur = 2 * math.pi / (m.N or 1)
 if m.Ligne then
  -- Ligne = { Portee=8, Largeur=1 } : couloir de l'ultra-laser devant le lanceur (direction c.CharDir, diagonales
  -- comprises) ; les murs cassent dans l'ordre où le front du rayon les atteint (q = distance / portée).
  local v = RogueElements.DirExt.GetLoc(c.CharDir); local n2 = v.X * v.X + v.Y * v.Y; local P = m.Ligne.Portee or 8
  local L = (m.Ligne.Largeur or 1) + 0.5
  for dy = -P, P do for dx = -P, P do
   local x, y = o.X + dx, o.Y + dy
   local proj = (dx * v.X + dy * v.Y) / n2; local perp = math.abs(dx * v.Y - dy * v.X) / math.sqrt(n2)
   if proj > 0 and proj <= P and perp <= L and x > 0 and y > 0 and x < map.Width - 1 and y < map.Height - 1 then
    local tile = map:GetTile(RogueElements.Loc(x, y))
    if tile.Data.ID == _DATA.GenWall and tile.Effect.ID == '' then liste[#liste + 1] = { loc = RogueElements.Loc(x, y), q = proj / P } end
   end
  end end
 end
 for dy = -(m.Rayon or 0), (m.Rayon or 0) do for dx = -(m.Rayon or 0), (m.Rayon or 0) do
  local x, y = o.X + dx, o.Y + dy
  if (dx ~= 0 or dy ~= 0) and x > 0 and y > 0 and x < map.Width - 1 and y < map.Height - 1 then
   local tile = map:GetTile(RogueElements.Loc(x, y))
   if tile.Data.ID == _DATA.GenWall and tile.Effect.ID == '' then
    local a = math.atan(dy, dx) * (m.Sens or 1)                      -- balayé quand le laser le plus proche y passe
    liste[#liste + 1] = { loc = RogueElements.Loc(x, y), q = (a % secteur) / secteur }
   end
  end
 end end
 table.sort(liste, function(u, v) return u.q < v.q end)
 attendre(m.Debut or 0)
 local duree = m.Duree or 48; local i = 1; local casses = 0
 for f = 1, duree do
  while i <= #liste and liste[i].q <= f / duree do
   local l = liste[i]; local tile = map:GetTile(l.loc)
   if tile.Data.ID == _DATA.GenWall then
    tile.Data = RogueEssence.Dungeon.TerrainTile(_DATA.GenFloor)
    map:MapModified(RogueElements.Loc(l.loc.X - 2, l.loc.Y - 2), RogueElements.Loc(5, 5))
    local anim = RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(m.Anim or 'Wall_Break', 2), 1)
    anim:SetupEmitted(RogueElements.Loc(l.loc.X * 24 + 12, l.loc.Y * 24 + 12), 0, c.CharDir)
    DUNGEON:PlayVFXAnim(anim, RogueEssence.Content.DrawLayer.Front)
    if casses % 3 == 0 then SOUND:PlayBattleSE(m.Son or 'DUN_Rock_Smash') end
    casses = casses + 1
   end
   i = i + 1
  end
  cam_pas(); GAME:WaitFrames(1)
 end
 PrintInfo('[Z V3] murs détruits : ' .. casses)
end

-- Pluie de météores (Ascension Céleste Ultime, demande utilisateur : « les météores détruisent le donjon et blessent
-- les Pokémon alentour »). Chaque impact (case relative au lanceur, frame depuis le début de l'étape, synchronisé avec
-- la banque de météores) brise RÉELLEMENT les murs standards dans un carré de Rayon cases (même règle que briser_murs)
-- et blesse les ennemis du lanceur qui s'y trouvent. Dégâts : formule PMDC DamageFormulaEvent (niveau, Attaque/Défense,
-- puissance, efficacité du type, aléa 90-100 %), sans STAB ni critique. Bloquant pendant Duree frames.
-- m = { Liste={ {dx,dy,frame}, ... }, Rayon=1, Puissance=40, Element='flying', Categorie=1|2, Duree=n, Anim, Son, SonImpact }
local function degats_meteore(c, t, m)
 local PT = PMDC.Dungeon.PreTypeEvent
 local mult = PT.GetEffectivenessMult(PT.GetDualEffectiveness(c, t, m.Element or 'flying'))
 local neutre = PT.GetEffectivenessMult(PT.NRM_2)
 if mult <= 0 then return 0 end
 local atk, def = c.Atk, t.Def
 if m.Categorie == 2 then atk, def = c.MAtk, t.MDef end
 local dmg = math.floor((math.floor(c.Level / 3) + 6) * atk * (m.Puissance or 40) / math.max(1, def) / 50)
 dmg = math.floor(dmg * mult / neutre * _DATA.Save.Rand:Next(90, 101) / 100)
 return math.max(1, dmg)
end

local function pluie_meteores(c, m)
 local map = _ZONE.CurrentMap; local o = c.CharLoc; local R = m.Rayon or 1
 local liste = {}
 if m.Devant then                           -- Devant : {avant, côté, frame} relatifs à la direction du lanceur (cratère d'Yveltal)
  local v = RogueElements.DirExt.GetLoc(c.CharDir)
  for _, p in ipairs(m.Liste or {}) do liste[#liste + 1] = { dx = v.X * p[1] - v.Y * p[2], dy = v.Y * p[1] + v.X * p[2], f = p[3] } end
 else
  for _, p in ipairs(m.Liste or {}) do liste[#liste + 1] = { dx = p[1], dy = p[2], f = p[3] } end
 end
 table.sort(liste, function(u, v) return u.f < v.f end)
 local i, casses, coups = 1, 0, 0
 for f = 0, (m.Duree or 120) do
  while i <= #liste and liste[i].f <= f do
   local p = liste[i]; local cx, cy = o.X + p.dx, o.Y + p.dy
   for dy = -R, R do for dx = -R, R do                      -- murs du cratère
    local x, y = cx + dx, cy + dy
    if x > 0 and y > 0 and x < map.Width - 1 and y < map.Height - 1 then
     local tile = map:GetTile(RogueElements.Loc(x, y))
     if tile.Data.ID == _DATA.GenWall and tile.Effect.ID == '' then
      tile.Data = RogueEssence.Dungeon.TerrainTile(_DATA.GenFloor)
      map:MapModified(RogueElements.Loc(x - 2, y - 2), RogueElements.Loc(5, 5))
      local anim = RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(m.Anim or 'Wall_Break', 2), 1)
      anim:SetupEmitted(RogueElements.Loc(x * 24 + 12, y * 24 + 12), 0, c.CharDir)
      DUNGEON:PlayVFXAnim(anim, RogueEssence.Content.DrawLayer.Front)
      casses = casses + 1
     end
    end
   end end
   SOUND:PlayBattleSE(m.SonImpact or 'DUN_Explosion')
   DUNGEON:MoveScreen(RogueEssence.Content.ScreenMover(2, 5, 8))
   local touches = {}                                       -- ennemis dans le cratère
   for t in luanet.each(LUA_ENGINE:MakeList(map:IterateCharacters(true, true))) do
    if t ~= c and not t.Dead and math.abs(t.CharLoc.X - cx) <= R and math.abs(t.CharLoc.Y - cy) <= R
       and _DUNGEON:GetMatchup(c, t) == RogueEssence.Dungeon.Alignment.Foe then touches[#touches + 1] = t end
   end
   for _, t in ipairs(touches) do
    local dmg = degats_meteore(c, t, m)
    if dmg > 0 then
     local h = RogueEssence.Dungeon.CharAnimHurt(); h.CharLoc = t.CharLoc; h.CharDir = t.CharDir
     DUNGEON:CharSetAction(t, h)
     TASK:WaitTask(t:InflictDamage(dmg, false, false)); coups = coups + 1
     if m.Petrifier and not t.Dead then DESTINY_STATUE_ATTENTE[#DESTINY_STATUE_ATTENTE + 1] = { t, m.Petrifier } end   -- cratère d'Yveltal : jet différé
    end
   end
   i = i + 1
  end
  cam_pas(); GAME:WaitFrames(1)
 end
 PrintInfo('[Z V3] météores : murs détruits ' .. casses .. ', coups ' .. coups)
end

-- Voile plein écran (BG en mosaïque, OverlayAnim) : « monde obscur » de Giratina. Couche Bottom = sous les Pokémon,
-- au-dessus du sol et des murs. Il reste jusqu'à DestinyZV3_VoileFin (AfterActions) ; Duree = filet de sécurité.
-- v = { Banque='...', FT=3, Entree=30, Sortie=40, Duree=900, Mouvement={x,y} (px/s), Couche='Bottom' }
local voile_actif = nil
local function lancer_voile(c, v)
 local data = RogueEssence.Content.BGAnimData(v.Banque, v.FT or 3)
 local couche = RogueEssence.Content.DrawLayer[v.Couche or 'Bottom']
 local mv = RogueElements.Loc((v.Mouvement or {0, 0})[1], (v.Mouvement or {0, 0})[2])
 local ok, Couleur = pcall(luanet.import_type, 'Microsoft.Xna.Framework.Color')
 if ok and Couleur then
  local a = RogueEssence.Content.OverlayAnim(RogueElements.Loc(0, 0), data, Couleur.White, true, mv, v.Duree or 900, v.Entree or 30, v.Sortie or 40, true, true)
  DUNGEON:PlayVFXAnim(a, couche); voile_actif = a
  PrintInfo('[Z V3] voile : ' .. v.Banque .. ' (OverlayAnim)')
 else                                        -- secours : émetteur à durée fixe (pas de fin pilotée)
  local e = RogueEssence.Content.FiniteOverlayEmitter()
  e.Anim = data; e.TotalTime = v.Secours or 360; e.FadeIn = v.Entree or 30; e.FadeOut = v.Sortie or 40
  e.RepeatX = true; e.RepeatY = true; e.Layer = couche; e.Movement = mv
  DUNGEON:PlayVFX(e, c.CharLoc.X * 24 + 12, c.CharLoc.Y * 24 + 12)
  PrintInfo('[Z V3] voile : ' .. v.Banque .. ' (émetteur de secours)')
 end
end

function BATTLE_SCRIPT.DestinyZV3_VoileFin(owner, ownerChar, context, args)
 if voile_actif ~= nil then voile_actif.FadeOut = (args and args.Sortie) or 40; voile_actif:EndAnim(); voile_actif = nil; PrintInfo('[Z V3] voile terminé') end
end

-- Chrono de la mise en scène : TotalFrameTick (120 ticks par frame) relevé au début de DestinyZV3_Salle. Une étape
-- { Jusqua=n } attend que n frames se soient écoulées depuis ce début (sert en AfterActions, quand les dégâts sont
-- tombés pendant que la banque continuait : on attend la fin de la banque, quelle que soit la durée des coups).
local chrono_salle = nil
local function frames_ecoulees()
 if chrono_salle == nil then return 1e9 end
 return (RogueEssence.Content.GraphicsManager.TotalFrameTick - chrono_salle) / 120
end

local function jouer_etapes(c, etapes)
 local pos = RogueElements.Loc(c.CharLoc.X * 24 + 12, c.CharLoc.Y * 24 + 12)
 for _, e in ipairs(etapes or {}) do
  if e.Jusqua then
   local reste = math.floor(e.Jusqua - frames_ecoulees())
   if reste > 0 and reste < 900 then attendre(reste) end
  end
  for _, a in ipairs(e.Anims or {}) do
   local anim = RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(a[1], a[3] or 2), 1)
   local ici = pos
   if a[5] then                              -- 5e valeur : émise a[5] cases devant le lanceur (cratère d'Yveltal)
    local v = RogueElements.DirExt.GetLoc(c.CharDir)
    ici = RogueElements.Loc(pos.X + v.X * a[5] * 24, pos.Y + v.Y * a[5] * 24)
   end
   anim:SetupEmitted(ici, a[4] or 0, c.CharDir)
   local couche = RogueEssence.Content.DrawLayer.Back
   if a[2] == 'Front' then couche = RogueEssence.Content.DrawLayer.Front end
   DUNGEON:PlayVFXAnim(anim, couche)
  end
  if e.Son then SOUND:PlayBattleSE(e.Son) end
  if e.Secousse then DUNGEON:MoveScreen(RogueEssence.Content.ScreenMover(e.Secousse[1], e.Secousse[2], e.Secousse[3])) end
  if e.Cacher then                            -- sprite masqué (plongée) : DestinyHideSprite (moteur Destiny, borné à 600 frames,
   c:DestinyHideSprite(e.Cacher)             -- non sérialisé) + pose absente qui retire aussi l'ombre du sprite
   -- GarderOmbre : pas de pose absente -> l'ombre réelle reste au sol et le sprite réapparaît seul à l'expiration
   -- (atterrissage dessiné dans la banque), même si les coups durent plus longtemps que la banque.
   if not e.GarderOmbre then DUNGEON:CharSetAction(c, RogueEssence.Dungeon.CharAbsentAnim(c.CharLoc, c.CharDir)) end
  end
  if e.Pose then                              -- pose PMDO tenue par le sprite moteur : Pose={'Charge'|'Shoot', durée (0 = jusqu'à la suite)}
   local idx = RogueEssence.Content.GraphicsManager.GetAnimIndex(e.Pose[1])
   if idx >= 0 then DUNGEON:CharSetAction(c, RogueEssence.Dungeon.CharAnimPose(c.CharLoc, c.CharDir, idx, e.Pose[2] or 0)) end
  end
  if e.Montrer then DUNGEON:CharSetAction(c, RogueEssence.Dungeon.CharAnimIdle(c.CharLoc, c.CharDir)) end     -- sprite de retour
  if e.Camera then                            -- Camera={cases, durée} : la vue glisse vers un point N cases devant le lanceur
   local v = RogueElements.DirExt.GetLoc(c.CharDir); cam_viser(v.X * e.Camera[1] * 24, v.Y * e.Camera[1] * 24, e.Camera[2])
  end
  if e.CameraRetour then cam_viser(0, 0, e.CameraRetour); attendre(e.CameraRetour) end   -- retour bloquant sur le lanceur
  if e.Voile then lancer_voile(c, e.Voile) end
  if e.Murs then briser_murs(c, e.Murs) end
  if e.Meteores then pluie_meteores(c, e.Meteores) end
  if e.Attente and e.Attente > 0 then attendre(e.Attente) end
 end
end

-- Formes (facultatif) : une mise en scène par forme du lanceur, clés 'F0', 'F1'... (Annihilation Ordre-Z : 50 %, 10 %, Parfaite).
-- ArgTable = { Nom='...', Defaut='F0', Formes={ F0={ étapes... }, F2={ étapes... } } }
function BATTLE_SCRIPT.DestinyZV3_Salle(owner, ownerChar, context, args)
 chrono_salle = RogueEssence.Content.GraphicsManager.TotalFrameTick
 cam_reinit()
 local etapes, forme = args.Etapes, ''
 if args.Formes then
  forme = 'F' .. tostring(context.User.CurrentForm.Form)
  etapes = args.Formes[forme] or args.Formes[args.Defaut]
 end
 jouer_etapes(context.User, etapes)
 PrintInfo('[Z V3] mise en scène de salle : ' .. tostring(args.Nom) .. (forme ~= '' and (' / ' .. forme) or ''))
end

-- Fin de mise en scène (AfterActions) : mêmes clés de forme ; les étapes peuvent utiliser Jusqua (chrono de la salle).
-- Pétrification du cratère : différée à la fin de l'attaque, sinon le vrai coup du rayon briserait aussitôt la statue
-- posée pendant la mise en scène. Une cible déjà jugée par le rayon (OnHits) n'a pas de second jet.
DESTINY_STATUE_ATTENTE, DESTINY_STATUE_JUGEES = {}, {}
local function cle_statue(t) return t.CharLoc.X .. ',' .. t.CharLoc.Y end
function BATTLE_SCRIPT.DestinyZV3_SalleFin(owner, ownerChar, context, args)
 local attente = DESTINY_STATUE_ATTENTE; DESTINY_STATUE_ATTENTE = {}
 for _, e in ipairs(attente) do
  local t = e[1]
  if not t.Dead and not DESTINY_STATUE_JUGEES[cle_statue(t)] then BATTLE_SCRIPT.DestinyZV3_Petrifier(nil, nil, { User = context.User, Target = t }, e[2]) end
 end
 DESTINY_STATUE_JUGEES = {}
 local etapes, forme = args.Etapes, ''
 if args.Formes then
  forme = 'F' .. tostring(context.User.CurrentForm.Form)
  etapes = args.Formes[forme] or args.Formes[args.Defaut]
 end
 local avant = frames_ecoulees()
 jouer_etapes(context.User, etapes)
 cam_reinit()
 PrintInfo('[Z V3] fin de mise en scène : ' .. tostring(args.Nom) .. ' / ' .. forme .. string.format(' (coups finis a %d frames)', math.floor(avant)))
 chrono_salle = nil
end

-- Variante par espèce du lanceur (Colère du Gardien d'Alola : une mise en scène par Tapu).
-- ArgTable = { Nom='...', Defaut='espece', Especes={ espece={ étapes... } } }
function BATTLE_SCRIPT.DestinyZV3_SalleEspece(owner, ownerChar, context, args)
 local esp = context.User.CurrentForm.Species
 local etapes = args.Especes[esp] or args.Especes[args.Defaut]
 jouer_etapes(context.User, etapes)
 PrintInfo('[Z V3] mise en scène de salle : ' .. tostring(args.Nom) .. ' / ' .. tostring(esp))
end

-- Impact propre à l'espèce du lanceur, joué sur chaque cible juste avant ses dégâts (BeforeHits).
-- ArgTable = { Defaut='espece', Especes={ espece={ Anims={...}, Son='...', Secousse={...}, Attente=n } } }
function BATTLE_SCRIPT.DestinyZV3_ImpactEspece(owner, ownerChar, context, args)
 local t = context.Target
 if t == nil then return end
 local e = args.Especes[context.User.CurrentForm.Species] or args.Especes[args.Defaut]
 jouer_etapes(t, { e })
end

-- ===== Statue « mort imminente » (Rayon de la Mort d'Yveltal, demande utilisateur V21) =====
-- Chaque ennemi touché qui survit a Chance % (30) de devenir une statue de pierre : PV à 1, immobile 3 tours ; le
-- moindre coup la brise (KO) ; sinon elle se libère avec 1 PV. Boss et légendaires/fabuleux sont immunisés.
-- Statut 'statue_mortelle' (Data/Status) : DrawEffect Stopped + copie « pierre » de la planche (moteur Destiny,
-- Character.DESTINY_STONE_STATUS), soins bloqués (HealMultEvent 0), actions annulées (DestinyStatueBloque).
local LEGENDAIRES = {}
for nom in string.gmatch('articuno zapdos moltres mewtwo mew raikou entei suicune lugia ho_oh celebi regirock regice registeel latias latios kyogre groudon rayquaza jirachi deoxys uxie mesprit azelf dialga palkia heatran regigigas giratina cresselia phione manaphy darkrai shaymin arceus victini cobalion terrakion virizion tornadus thundurus reshiram zekrom landorus kyurem keldeo meloetta genesect xerneas yveltal zygarde diancie hoopa volcanion type_null silvally tapu_koko tapu_lele tapu_bulu tapu_fini cosmog cosmoem solgaleo lunala nihilego buzzwole pheromosa xurkitree celesteela kartana guzzlord necrozma magearna marshadow poipole naganadel stakataka blacephalon zeraora meltan melmetal zacian zamazenta eternatus kubfu urshifu zarude regieleki regidrago glastrier spectrier calyrex enamorus wo_chien chien_pao ting_lu chi_yu koraidon miraidon walking_wake iron_leaves okidogi munkidori fezandipiti ogerpon terapagos pecharunt', '%S+') do LEGENDAIRES[nom] = true end
local TACTIQUES_BOSS = { boss = true, lead_boss = true, staged_boss = true }

local function statue_immunise(t)
 if LEGENDAIRES[t.CurrentForm.Species] then return 'légendaire' end
 if t.Tactic ~= nil and TACTIQUES_BOSS[t.Tactic.ID] then return 'boss' end
 if _ZONE.CurrentMap.Status:ContainsKey('map_clear_check') then return 'combat de boss' end
 return nil
end

local function vfx_sur(t, banque, ft, hauteur)
 local anim = RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(banque, ft or 2), 1)
 anim:SetupEmitted(RogueElements.Loc(t.CharLoc.X * 24 + 12, t.CharLoc.Y * 24 + 12), hauteur or 0, t.CharDir)
 DUNGEON:PlayVFXAnim(anim, RogueEssence.Content.DrawLayer.Front)
end

-- OnHits de la capacité, après DamageFormulaEvent : ArgTable = { Chance=30, Statut='statue_mortelle' }.
-- DESTINY_STATUE_CHANCE_BANC (global, banc uniquement) force la chance pour filmer l'effet.
function BATTLE_SCRIPT.DestinyZV3_Petrifier(owner, ownerChar, context, args)
 local t = context.Target
 if t == nil or t.Dead or t.HP <= 0 then return end
 if _DUNGEON:GetMatchup(context.User, t) ~= RogueEssence.Dungeon.Alignment.Foe then return end
 local statut = args.Statut or 'statue_mortelle'
 if t:GetStatusEffect(statut) ~= nil then return end
 DESTINY_STATUE_JUGEES[cle_statue(t)] = true
 local raison = statue_immunise(t)
 if raison then PrintInfo('[Z V3] statue : ' .. t.CurrentForm.Species .. ' immunisé (' .. raison .. ')') return end
 local chance = DESTINY_STATUE_CHANCE_BANC or args.Chance or 30
 if _DATA.Save.Rand:Next(100) >= chance then return end
 vfx_sur(t, 'YveltalZ_Petrif', 2, 36)
 SOUND:PlayBattleSE('DUN_Petrify_Orb')
 GAME:WaitFrames(14)                                         -- la gangue se referme : le sprite passe en pierre au flash
 local st = RogueEssence.Dungeon.StatusEffect(statut); st:LoadFromData()
 TASK:WaitTask(t:AddStatusEffect(context.User, st, false))
 if t:GetStatusEffect(statut) == nil then return end
 t.HP = 1
 SOUND:PlayBattleSE('DUN_Rock_Tomb')
 DUNGEON:MoveScreen(RogueEssence.Content.ScreenMover(1, 3, 10))
 _DUNGEON:LogMsg(t:GetDisplayName(false) .. ' est changé en statue de pierre ! Mort imminente...')
 PrintInfo('[Z V3] statue : ' .. t.CurrentForm.Species .. ' pétrifié (PV ' .. t.HP .. ')')
 GAME:WaitFrames(10)
end

-- Statut : toute action est annulée (sauf actions forcées), comme FreezeEvent.
function BATTLE_SCRIPT.DestinyStatueBloque(owner, ownerChar, context, args)
 if context.UsageSlot == RogueEssence.Dungeon.BattleContext.FORCED_SLOT then return end
 _DUNGEON:LogMsg(context.User:GetDisplayName(false) .. ' est pétrifié et ne peut pas bouger !')
 context.CancelState.Cancel = true
end

-- Statut, OnDeaths : la statue frappée vole en éclats (le sprite disparaît au lieu de s'évanouir en couleur).
function SINGLE_CHAR_SCRIPT.DestinyStatueBrisee(owner, ownerChar, context, args)
 local t = context.User
 if t == nil then return end
 vfx_sur(t, 'YveltalZ_Bris', 2, 36)
 SOUND:PlayBattleSE('DUN_Rock_Smash')
 DUNGEON:MoveScreen(RogueEssence.Content.ScreenMover(2, 4, 12))
 t:DestinyHideSprite(240)
 _DUNGEON:LogMsg('La statue de ' .. t:GetDisplayName(false) .. ' vole en éclats !')
 PrintInfo('[Z V3] statue brisée : ' .. t.CurrentForm.Species)
 GAME:WaitFrames(18)
end

-- Statut, OnStatusRemoves : fin du compte à rebours, la gangue tombe et le Pokémon reste à 1 PV.
function STATUS_SCRIPT.DestinyStatueFin(owner, ownerChar, context, args)
 local t = context.Target
 if t == nil or t.Dead then return end
 -- OnStatusRemoves voit le retrait de n'importe quel statut du porteur : seul celui de la statue compte
 if context.Status == nil or context.Status.ID ~= owner.ID then return end
 vfx_sur(t, 'YveltalZ_Bris', 2, 36)
 SOUND:PlayBattleSE('DUN_Rock_Smash')
 _DUNGEON:LogMsg(t:GetDisplayName(false) .. ' se libère de sa gangue de pierre.')
 PrintInfo('[Z V3] statue libérée : ' .. t.CurrentForm.Species .. ' (PV ' .. t.HP .. ')')
 GAME:WaitFrames(12)
end

end
