local M={}
function M.jouer()
 local d=RogueEssence.Dungeon
 local hero=_DUNGEON.FocusedCharacter
 local map=_ZONE.CurrentMap
 local z=require('destiny.z_joueur_081')
 local floor=_ZONE.CurrentMapID.ID
 PrintInfo('[TRANSITION 081] ENTER segment='.._ZONE.CurrentMapID.Segment..' floor='..floor..' Z='..tostring(z.utilisee())..' Tera='..tostring(LTBL(hero).Tera080Actif))
 if floor>0 then
  assert(z.utilisee(),'Z devrait rester utilisée dans le même segment')
  assert(not LTBL(hero).Tera080Actif,'Téra encore actif après changement naturel étage')
  PrintInfo('[TRANSITION 081] FIN OK escalier naturel : Z conservée, Téra retirée')
  return
 end
 GAME:CutsceneMode(true)
 hero:ReplaceSkill('flamethrower',0,true)
 TASK:WaitTask(hero:EquipItem(d.InvItem('held_z_fire')))
 local center=nil
 for y=7,map.Height-8 do for x=7,map.Width-8 do
  local good=true
  for dy=-3,3 do for dx=-3,3 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end
 end if center then break end end
 assert(center,'terrain test manquant')
 for dy=-3,3 do for dx=-3,3 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-4,center.Y-4),RogueElements.Loc(9,9))
 DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Right));map:UpdateExploration(hero)
 local team=d.MonsterTeam()
 local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
 team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore()
 z.reinitialiser()
 local r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,r,true));assert(z.utilisee(),'Z échouée')
 TASK:WaitTask(hero:DequipItem());TASK:WaitTask(hero:EquipItem(d.InvItem('held_tera_fire')))
 r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseItem(hero,-1,-1,r));assert(LTBL(hero).Tera080Actif,'Téra échouée')
 local stairs=nil
 for y=1,map.Height-2 do for x=1,map.Width-2 do
  local t=map:GetTile(RogueElements.Loc(x,y))
  if t.Effect.ID=='stairs_go_up' or t.Effect.ID=='stairs_go_down' then stairs=RogueElements.Loc(x,y);break end
 end if stairs then break end end
 assert(stairs,'escaliers introuvables')
 local left=RogueElements.Loc(stairs.X-1,stairs.Y);local tile=map:GetTile(left);tile.Data=d.TerrainTile(_DATA.GenFloor)
 map:MapModified(RogueElements.Loc(stairs.X-2,stairs.Y-1),RogueElements.Loc(5,3))
 DUNGEON:CharSetAction(hero,d.CharAnimIdle(left,Direction.Right));map:UpdateExploration(hero)
 PrintInfo('[TRANSITION 081] PRET : marcher à droite vers escalier natif '..stairs.X..','..stairs.Y..' puis confirmer')
 GAME:CutsceneMode(false)
end
return M
