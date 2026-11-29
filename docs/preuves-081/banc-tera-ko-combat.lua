local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local h=_DUNGEON.FocusedCharacter;local map=_ZONE.CurrentMap;local t=require('destiny.tera_080');GAME:CutsceneMode(true)
 map.MapTeams:Clear();map.AllyTeams:Clear()
 local team=d.MonsterTeam();local e=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),50,'',0)
 team.Players:Add(e);e.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));e.Tactic:Initialize(e);e.CharLoc=RogueElements.Loc(h.CharLoc.X+1,h.CharLoc.Y);e:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);e:RefreshTraits();e:FullRestore()
 TASK:WaitTask(e:EquipItem(d.InvItem('held_tera_water')));local ok=t.activer(e);assert(ok and e.DestinyTeraVisual=='water')
 PrintInfo('[TERA KO COMBAT] AVANT '..tostring(e.Element1)..' '..tostring(LTBL(e).Tera080Actif))
 TASK:WaitTask(e:InflictDamage(-1,false))
 PrintInfo('[TERA KO COMBAT] APRES dead='..tostring(e.Dead)..' actif='..tostring(LTBL(e).Tera080Actif)..' visuel='..tostring(e.DestinyTeraVisual))
 assert(e.Dead and not LTBL(e).Tera080Actif and e.DestinyTeraVisual==nil,'échec nettoyage KO combat')
 e:FullRestore();assert(not e.Dead and e.Element1~='water');PrintInfo('[TERA KO COMBAT] FIN OK')
 GAME:CutsceneMode(false)
end
return M
