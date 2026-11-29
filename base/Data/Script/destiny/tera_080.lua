-- 0.8.0 : état Téra et sélection par action, sans modifier la fiche mise en cache.
-- Les talismans tenus activent cet état pour l'étage via l'action d'objet native.
local M = {}
local noms = {
 normal='Normal', fire='Feu', water='Eau', grass='Plante', electric='Electrik',
 ice='Glace', fighting='Combat', poison='Poison', ground='Sol', flying='Vol',
 psychic='Psy', bug='Insecte', rock='Roche', ghost='Spectre', dragon='Dragon',
 dark='Tenebres', steel='Acier', fairy='Fee'
}
-- Transforme le porteur d'un talisman reconnu. Les règles de fréquence et le
-- déclenchement par le joueur seront gérés par le système de commandes.
-- L'état ne change qu'après la transformation de type réussie.
function M.activer(ch)
 if not ch or ch.Dead then return false,'Pokémon indisponible' end
 local tbl=LTBL(ch)
 if not tbl then return false,'Données personnelles indisponibles' end
 if tbl.Tera080Actif == true then return false,'Déjà téracristallisé' end
 local item=ch.EquippedItem
 local id=item and item.ID or ''
 local elem=string.match(id,'^held_tera_(%a+)$')
 if not elem or not noms[elem] then return false,'Talisman Téra non pris en charge' end
 local original1,original2=ch.Element1,ch.Element2
 TASK:WaitTask(ch:ChangeElement(elem,_DATA.DefaultElement,false,false))
 if ch.Element1~=elem or ch.Element2~=_DATA.DefaultElement then return false,'Changement de type refusé' end
 tbl.Tera080Original1,tbl.Tera080Original2=original1,original2
 tbl.Tera080Type=elem
 tbl.Tera080Actif=true
 ch.DestinyTeraVisual=elem
 return true,elem
end

-- Rend le type antérieur uniquement s'il n'a pas été modifié depuis Téra.
-- Cela évite d'écraser un changement de type effectué par un autre effet.
function M.desactiver(ch)
 if not ch then return false,'Pokémon indisponible' end
 local tbl=LTBL(ch)
 if not tbl or tbl.Tera080Actif~=true then return false,'Téra inactive' end
 local a,b=tbl.Tera080Original1,tbl.Tera080Original2
 local restore=a and b and ch.Element1==tbl.Tera080Type and ch.Element2==_DATA.DefaultElement
 if restore then TASK:WaitTask(ch:ChangeElement(a,b,false,false)) end
 ch.DestinyTeraVisual=nil
 tbl.Tera080Actif=nil;tbl.Tera080Type=nil
 tbl.Tera080Original1=nil;tbl.Tera080Original2=nil
 return true,restore and 'type restauré' or 'type ultérieur conservé'
end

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
-- Utilisation rejouable via l'action native de l'objet tenu.
function BATTLE_SCRIPT.Tera080_ValiderObjet(owner,ownerChar,context,args)
 local ch=context.User
 if not ch or context.UsageSlot~=-1 or not ch.EquippedItem or context.Item.ID~=ch.EquippedItem.ID or LTBL(ch).Tera080Actif==true then
  context.CancelState.Cancel=true
  _DUNGEON:LogMsg("Il faut tenir un talisman Téra et ne pas être déjà téracristallisé.")
 end
end
function BATTLE_SCRIPT.Tera080_ActiverObjet(owner,ownerChar,context,args)
 local ok,why=M.activer(context.User)
 if ok then _DUNGEON:LogMsg(context.User:GetDisplayName(false).." s'est téracristallisé !")
 else _DUNGEON:LogMsg("Téracristallisation impossible : "..why) end
end
-- La sortie d'étage appelle ensuite Character.OnRemove et restaure les types
-- de forme. On retire aussi les données Lua persistantes, avant la sauvegarde.
function M.nettoyer_equipe(team)
 if not team then return end
 for _,group in ipairs({team.Players,team.Guests}) do
  for i=0,group.Count-1 do
   group[i].DestinyTeraVisual=nil
   local t=LTBL(group[i]);if t then
    t.Tera080Actif=nil;t.Tera080Type=nil;t.Tera080Original1=nil;t.Tera080Original2=nil
   end
  end
 end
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
