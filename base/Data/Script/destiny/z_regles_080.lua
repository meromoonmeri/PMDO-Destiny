-- Règles d'admissibilité Z : aucune action ne lance ou ne consomme une capacité.
-- Les cristaux sont distribués par la Source ; la conversion est par action.
local M={}
M.regles={}
M.regles[#M.regles+1]={id="corkscrew_crash",genre="generic",cristal="held_z_steel",element="steel"}
M.regles[#M.regles+1]={id="all_out_pummeling",genre="generic",cristal="held_z_fighting",element="fighting"}
M.regles[#M.regles+1]={id="devastating_drake",genre="generic",cristal="held_z_dragon",element="dragon"}
M.regles[#M.regles+1]={id="hydro_vortex",genre="generic",cristal="held_z_water",element="water"}
M.regles[#M.regles+1]={id="gigavolt_havoc",genre="generic",cristal="held_z_electric",element="electric"}
M.regles[#M.regles+1]={id="twinkle_tackle",genre="generic",cristal="held_z_fairy",element="fairy"}
M.regles[#M.regles+1]={id="inferno_overdrive",genre="generic",cristal="held_z_fire",element="fire"}
M.regles[#M.regles+1]={id="subzero_slammer",genre="generic",cristal="held_z_ice",element="ice"}
M.regles[#M.regles+1]={id="savage_spin_out",genre="generic",cristal="held_z_bug",element="bug"}
M.regles[#M.regles+1]={id="breakneck_blitz",genre="generic",cristal="held_z_normal",element="normal"}
M.regles[#M.regles+1]={id="bloom_doom",genre="generic",cristal="held_z_grass",element="grass"}
M.regles[#M.regles+1]={id="acid_downpour",genre="generic",cristal="held_z_poison",element="poison"}
M.regles[#M.regles+1]={id="shattered_psyche",genre="generic",cristal="held_z_psychic",element="psychic"}
M.regles[#M.regles+1]={id="continental_crush",genre="generic",cristal="held_z_rock",element="rock"}
M.regles[#M.regles+1]={id="tectonic_rage",genre="generic",cristal="held_z_ground",element="ground"}
M.regles[#M.regles+1]={id="never_ending_nightmare",genre="generic",cristal="held_z_ghost",element="ghost"}
M.regles[#M.regles+1]={id="black_hole_eclipse",genre="generic",cristal="held_z_dark",element="dark"}
M.regles[#M.regles+1]={id="supersonic_skystrike",genre="generic",cristal="held_z_flying",element="flying"}
M.regles[#M.regles+1]={id="catastropika",genre="signature",cristal="held_z_catastropika",element="electric",base="volt_tackle",formes={["pikachu"]={0}}}
M.regles[#M.regles+1]={id="ten_million_volt_thunderbolt",genre="signature",cristal="held_z_ten_million_volt_thunderbolt",element="electric",base="thunderbolt",formes={["pikachu"]={0}}}
M.regles[#M.regles+1]={id="stoked_sparksurfer",genre="signature",cristal="held_z_stoked_sparksurfer",element="electric",base="thunderbolt",formes={["raichu"]={1}}}
M.regles[#M.regles+1]={id="extreme_evoboost",genre="signature",cristal="held_z_extreme_evoboost",element="normal",base="last_resort",formes={["eevee"]={0}}}
M.regles[#M.regles+1]={id="pulverizing_pancake",genre="signature",cristal="held_z_pulverizing_pancake",element="normal",base="giga_impact",formes={["snorlax"]={0}}}
M.regles[#M.regles+1]={id="genesis_supernova",genre="signature",cristal="held_z_genesis_supernova",element="psychic",base="psychic",formes={["mew"]={0}}}
M.regles[#M.regles+1]={id="sinister_arrow_raid",genre="signature",cristal="held_z_sinister_arrow_raid",element="ghost",base="spirit_shackle",formes={["decidueye"]={0}}}
M.regles[#M.regles+1]={id="malicious_moonsault",genre="signature",cristal="held_z_malicious_moonsault",element="dark",base="darkest_lariat",formes={["incineroar"]={0}}}
M.regles[#M.regles+1]={id="oceanic_operetta",genre="signature",cristal="held_z_oceanic_operetta",element="water",base="sparkling_aria",formes={["primarina"]={0}}}
M.regles[#M.regles+1]={id="splintered_stormshards",genre="signature",cristal="held_z_splintered_stormshards",element="rock",base="stone_edge",formes={["lycanroc"]={0,1,2}}}
M.regles[#M.regles+1]={id="lets_snuggle_forever",genre="signature",cristal="held_z_lets_snuggle_forever",element="fairy",base="play_rough",formes={["mimikyu"]={0,1}}}
M.regles[#M.regles+1]={id="clangorous_soulblaze",genre="signature",cristal="held_z_clangorous_soulblaze",element="dragon",base="clanging_scales",formes={["kommo_o"]={0}}}
M.regles[#M.regles+1]={id="guardian_of_alola",genre="signature",cristal="held_z_guardian_of_alola",element="fairy",base="natures_madness",formes={["tapu_koko"]={0},["tapu_lele"]={0},["tapu_bulu"]={0},["tapu_fini"]={0}}}
M.regles[#M.regles+1]={id="searing_sunraze_smash",genre="signature",cristal="held_z_searing_sunraze_smash",element="steel",base="sunsteel_strike",formes={["solgaleo"]={0},["necrozma"]={1}}}
M.regles[#M.regles+1]={id="menacing_moonraze_maelstrom",genre="signature",cristal="held_z_menacing_moonraze_maelstrom",element="ghost",base="moongeist_beam",formes={["lunala"]={0},["necrozma"]={2}}}
M.regles[#M.regles+1]={id="light_that_burns_the_sky",genre="signature",cristal="held_z_light_that_burns_the_sky",element="psychic",base="photon_geyser",formes={["necrozma"]={3}}}
M.regles[#M.regles+1]={id="soul_stealing_7_star_strike",genre="signature",cristal="held_z_soul_stealing_7_star_strike",element="ghost",base="spectral_thief",formes={["marshadow"]={0}}}
M.regles[#M.regles+1]={id="distortion_world_rupture",genre="signature",cristal="held_z_distortion_world_rupture",element="ghost",base="shadow_force",formes={["giratina"]={0,1}}}
M.regles[#M.regles+1]={id="z_order_annihilation",genre="signature",cristal="held_z_z_order_annihilation",element="ground",base="lands_wrath",formes={["zygarde"]={0,1,2}}}
M.regles[#M.regles+1]={id="absolute_truth_blaze",genre="signature",cristal="held_z_absolute_truth_blaze",element="fire",base="blue_flare",formes={["reshiram"]={0}}}
M.regles[#M.regles+1]={id="supreme_ideal_thunderstrike",genre="signature",cristal="held_z_supreme_ideal_thunderstrike",element="electric",base="bolt_strike",formes={["zekrom"]={0}}}
M.regles[#M.regles+1]={id="primal_continent_cataclysm",genre="signature",cristal="held_z_primal_continent_cataclysm",element="ground",base="precipice_blades",formes={["groudon"]={0,1}}}
M.regles[#M.regles+1]={id="primal_ocean_deluge",genre="signature",cristal="held_z_primal_ocean_deluge",element="water",base="origin_pulse",formes={["kyogre"]={0,1}}}
M.regles[#M.regles+1]={id="ultimate_sky_ascension",genre="signature",cristal="held_z_ultimate_sky_ascension",element="flying",base="dragon_ascent",formes={["rayquaza"]={0,1}}}
M.regles[#M.regles+1]={id="oblivion_death_ray",genre="signature",cristal="held_z_oblivion_death_ray",element="dark",base="oblivion_wing",formes={["yveltal"]={0}}}

-- category : 1 physique, 2 spécial, 3 statut (enum BattleData.SkillCategory).
-- Si une propriété est inconnue, on refuse plutôt que d'autoriser une attaque.
function M.compatible(regle, cristal, espece, forme, base, element, category)
 if not regle or regle.cristal~=cristal or type(base)~='string' or base=='' then return false end
 if regle.genre=='generic' then
  return (category==1 or category==2) and element==regle.element
 end
 if regle.genre~='signature' or regle.blocage or base~=regle.base then return false end
 local formes=regle.formes[espece]
 if not formes then return false end
 for _,f in ipairs(formes) do if f==forme then return true end end
 return false
end

-- Énumère les options compatibles d'un personnage et d'un slot de compétence.
-- Aucun changement de PP, d'équipement ou d'état n'est effectué ici.
function M.options(ch,slot)
 if not ch or ch.Dead or not ch.EquippedItem or slot<0 or slot>=ch.Skills.Count then return {} end
 local skill=ch.Skills[slot].Element
 if not skill or skill.SkillNum=='' or skill.Sealed or skill.Charges<=0 then return {} end
 local entry=_DATA:GetSkill(skill.SkillNum)
 if not entry or not entry.Data then return {} end
 local form=ch.CurrentForm
 local category=tonumber(entry.Data.Category:ToString('D'))
 local options={}
 for _,r in ipairs(M.regles) do
  if M.compatible(r,ch.EquippedItem.ID,form.Species,form.Form,skill.SkillNum,entry.Data.Element,category) then
   options[#options+1]=r.id
  end
 end
 return options
end
return M
