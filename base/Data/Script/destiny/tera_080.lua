-- 0.8.0, brique expérimentale : sélection par action, sans modifier la fiche mise en cache.
-- L'activation de l'état Tera080Actif n'est PAS encore une commande joueur.
local M = {}
local noms = {
 normal='Normal', fire='Feu', water='Eau', grass='Plante', electric='Electrik',
 ice='Glace', fighting='Combat', poison='Poison', ground='Sol', flying='Vol',
 psychic='Psy', bug='Insecte', rock='Roche', ghost='Spectre', dragon='Dragon',
 dark='Tenebres', steel='Acier', fairy='Fee'
}
function M.selection(ch)
 local tbl=LTBL(ch)
 -- Sans état actif, Téra Explosion reste du type Normal, quelle que soit
 -- l'espèce, l'équipement, ou un éventuel type mémorisé précédemment.
 if tbl.Tera080Actif ~= true then return 'normal','Normal' end
 local elem=tbl.Tera080Type
 -- Fail closed: l'élément absent ou Stellaire n'est jamais injecté au moteur.
 if not noms[elem] then return 'normal','Normal' end
 return elem,noms[elem]
end
-- Téra Explosion est spéciale hors Téra. En Téra, comparer les deux
-- attaques avec leurs paliers standards ; une égalité reste spéciale.
-- Les modificateurs indirects d'objets ou talents restent à vérifier.
function M.categorie(ch)
 local kind=luanet.import_type('RogueEssence.Data.BattleData+SkillCategory')
 if LTBL(ch).Tera080Actif ~= true then return kind.Magical end
 local function palier(id)
  local st=ch:GetStatusEffect(id)
  if not st then return 0 end
  local state=st.StatusStates:Get(luanet.ctype(RogueEssence.Dungeon.StackState))
  return state and state.Stack or 0
 end
 local niveaux=_DATA.UniversalEvent.UniversalStates:Get(luanet.ctype(PMDC.Dungeon.AtkDefLevelTableState))
 local atk=niveaux:AtkLevelMult(ch.Atk,palier('mod_attack'))
 local special=niveaux:AtkLevelMult(ch.MAtk,palier('mod_special_attack'))
 if atk>special then return kind.Physical end
 return kind.Magical
end
function BATTLE_SCRIPT.Tera080_Preparer(owner,ownerChar,context,args)
 local elem,nom=M.selection(context.User)
 -- Ces objets appartiennent au contexte de l'action : pas de mutation du cache
 -- global SkillData, ni recoloration des sprites du Pokémon.
 context.Data.Element=elem
 context.Data.Category=M.categorie(context.User)
 -- LoopingAnim.CloneIEmittable copie la référence d'AnimData : il faut
 -- remplacer explicitement celle-ci avant d'écrire l'index.
 local charge=context.HitboxAction.PreActions[0].Emitter.Anim
 charge.Anim=RogueEssence.Content.AnimData(charge.Anim)
 charge.Anim.AnimIndex='Teraz_Charge_'..nom
 local pluie=context.HitboxAction.ActionFX.Emitter
 pluie.Anim=RogueEssence.Content.BGAnimData(pluie.Anim)
 pluie.Anim.AnimIndex='Teraz_Pluie_'..nom
 local impact=context.Data.HitFX.Emitter.Anim
 impact.Anim=RogueEssence.Content.AnimData(impact.Anim)
 impact.Anim.AnimIndex='Teraz_Impact_'..nom
 PrintInfo('[TERA 080] PREPARER actif='..tostring(LTBL(context.User).Tera080Actif)..' element='..elem..' variante='..nom..' categorie='..tostring(context.Data.Category))
end
return M
