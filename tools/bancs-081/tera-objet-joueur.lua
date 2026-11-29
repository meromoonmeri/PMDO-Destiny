local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap;local tera=require('destiny.tera_080');GAME:CutsceneMode(true)
 assert(_DATA:GetItem('held_tera_fire').Released and _DATA:GetSkill('tera_blast').Released)
 local former1,former2=hero.Element1,hero.Element2
 TASK:WaitTask(hero:EquipItem(d.InvItem('held_tera_fire')));local r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseItem(hero,-1,-1,r))
 assert(LTBL(hero).Tera080Actif and hero.Element1=='fire','activation objet échouée');assert(hero.EquippedItem.ID=='held_tera_fire','objet consommé')
 PrintInfo('[TERA JOUEUR] objet tenu utilisé, Téra Feu actif, talisman conservé')
 r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseItem(hero,-1,-1,r));assert(LTBL(hero).Tera080Actif,'double utilisation a détruit Téra')
 PrintInfo('[TERA JOUEUR] seconde utilisation refusée')
 TASK:WaitTask(map:OnExit());assert(not LTBL(hero).Tera080Actif,'callback de sortie absent');hero:OnRemove();assert(not LTBL(hero).Tera080Actif,'état restant');assert(hero.Element1==former1 and hero.Element2==former2,'types non restaurés')
 PrintInfo('[TERA JOUEUR] nettoyage et OnRemove fin étage OK');TASK:WaitTask(hero:DequipItem())
 PrintInfo('[TERA JOUEUR] FIN OK');GAME:CutsceneMode(false)
end
return M
