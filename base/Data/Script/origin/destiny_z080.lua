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
-- État de banc séquentiel : un lancement à la fois, remis à zéro avant chaque action.
local touche=false
local cible_avant=nil
local hp_avant=nil
function BATTLE_SCRIPT.Dracaco_Charge(owner,ownerChar,context,args)
 touche=false;cible_avant=nil;hp_avant=nil
 local c=context.User;local v=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('Dracaco_Charge',1),1)
 v:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(v,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('_UNK_DUN_Clank');GAME:WaitFrames(72)
end
function BATTLE_SCRIPT.Dracaco_Avant(owner,ownerChar,context,args)
 cible_avant=context.Target;hp_avant=context.Target.HP
end
function BATTLE_SCRIPT.Dracaco_Apres(owner,ownerChar,context,args)
 if cible_avant==context.Target and hp_avant and context.Target.HP<hp_avant then touche=true end
 PrintInfo('[DRACACO DEGATS] avant='..tostring(hp_avant)..' apres='..tostring(context.Target.HP)..' touche='..tostring(touche))
end
function CONDITION_SCRIPT.Dracaco_BonusSiTouche(owner,ownerChar,context,args)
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
-- Banc séquentiel uniquement. Restaurer le drapeau d'origine après l'action.
local cible=nil
local precedent=nil
function BATTLE_SCRIPT.HelioV1_Charge(owner,ownerChar,context,args)
 assert(cible==nil,'Une suspension précédente n’a pas été nettoyée')
 local c=context.User;local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('HelioV1_Charge',1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Charge_Beam');GAME:WaitFrames(64)
end
function BATTLE_SCRIPT.HelioV1_IgnoreTalentEtBreche(owner,ownerChar,context,args)
 local t=context.Target;cible=t;precedent=t.IntrinsicDisabled;t.IntrinsicDisabled=true
 PrintInfo('[HELIO TALENT] avant='..tostring(precedent)..' suspendu='..tostring(t.IntrinsicDisabled))
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('HelioV1_Breche',1),1)
 a:SetupEmitted(RogueElements.Loc(t.CharLoc.X*24+12,t.CharLoc.Y*24+12),0,t.CharDir);DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Flash_Cannon');GAME:WaitFrames(54)
end
function BATTLE_SCRIPT.HelioV1_RestaureTalent(owner,ownerChar,context,args)
 if cible then cible.IntrinsicDisabled=precedent;PrintInfo('[HELIO TALENT] restaure='..tostring(cible.IntrinsicDisabled));cible=nil;precedent=nil end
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
-- Statut « none » neutre modifié uniquement dans le banc isolé ; l'intégration
-- nécessitera un statut visuel dédié, proprement enregistré dans le jeu.
local patati_hp_avant = nil
local patati_cible = nil
local function masquer(ch)
 if not ch.StatusEffects:ContainsKey('none') then
  ch.StatusEffects:Add('none',RogueEssence.Dungeon.StatusEffect('none'))
  ch:UpdateFrame()
  return true
 end
 return false
end
local function reveler(ch,ajoute)
 if ajoute then ch.StatusEffects:Remove('none');ch:UpdateFrame() end
end
function BATTLE_SCRIPT.Patati_Charge(owner,ownerChar,context,args)
 local c=context.User
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PatatiV5_Yeux',1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir)
 DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Charm');GAME:WaitFrames(60)
end
function BATTLE_SCRIPT.PatatiV5_Sac(owner,ownerChar,context,args)
 local user,target=context.User,context.Target
 patati_hp_avant=target.HP;patati_cible=target
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('PatatiV5_Sac',1),1)
 a:SetupEmitted(RogueElements.Loc(target.CharLoc.X*24+12,target.CharLoc.Y*24+12),0,target.CharDir)
 DUNGEON:PlayVFXAnim(a,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Shadow_Force')
 local ht=masquer(target);local hu=masquer(user)
 PrintInfo('[PATATI V5 VISUEL] debut cible_masquee='..tostring(target.StatusEffects:ContainsKey('none'))..' mimiqui_masque='..tostring(user.StatusEffects:ContainsKey('none')))
 GAME:WaitFrames(100)
 PrintInfo('[PATATI V5 VISUEL] fin_costume cible_masquee='..tostring(target.StatusEffects:ContainsKey('none'))..' mimiqui_masque='..tostring(user.StatusEffects:ContainsKey('none')))
 GAME:WaitFrames(20)
 reveler(target,ht);reveler(user,hu)
 PrintInfo('[PATATI V5 VISUEL] reapparition cible='..tostring(not target.StatusEffects:ContainsKey('none'))..' mimiqui='..tostring(not user.StatusEffects:ContainsKey('none')))

end
function BATTLE_SCRIPT.PatatiV5_ChanceKO(owner,ownerChar,context,args)
 local target=context.Target
 if target==patati_cible and patati_hp_avant and target.HP>0 and target.HP<patati_hp_avant then
  local jet=_DATA.Save.Rand:Next(1000)
  PrintInfo('[PATATI V5 KO] tirage='..jet..'/1000')
  if jet==0 then
   PrintInfo('[PATATI V5 KO] DECLENCHE')
   TASK:WaitTask(target:InflictDamage(-1,true,false))
  end
 end
 patati_hp_avant=nil;patati_cible=nil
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
-- Prototype séquentiel isolé. Suspension temporaire des talents ; non sûre à intégrer.
local sauve={}
local function lance(c,nom,layer,frames)
 local a=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData(nom,1),1)
 a:SetupEmitted(RogueElements.Loc(c.CharLoc.X*24+12,c.CharLoc.Y*24+12),0,c.CharDir);DUNGEON:PlayVFXAnim(a,layer);GAME:WaitFrames(frames)
end
local function charge(context,tag,son)
 assert(sauve[tag]==nil,'Suspension précédente non nettoyée')
 SOUND:PlayBattleSE(son);lance(context.User,tag..'V1_Charge',RogueEssence.Content.DrawLayer.Front,54)
end
local function ignore(context,tag,breche)
 local t=context.Target;sauve[tag]={cible=t,etat=t.IntrinsicDisabled};t.IntrinsicDisabled=true
 PrintInfo('['..tag..' TALENT] suspendu='..tostring(t.IntrinsicDisabled))
 if breche then SOUND:PlayBattleSE('DUN_Flash_Cannon');lance(t,'HelioV1_Breche',RogueEssence.Content.DrawLayer.Front,54) end
end
local function restaure(tag)
 local s=sauve[tag];if s then s.cible.IntrinsicDisabled=s.etat;PrintInfo('['..tag..' TALENT] restaure='..tostring(s.cible.IntrinsicDisabled));sauve[tag]=nil end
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
