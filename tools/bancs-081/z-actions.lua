local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=_DUNGEON.FocusedCharacter;local map=_ZONE.CurrentMap;local z=require('destiny.z_joueur_081');GAME:CutsceneMode(true)
 map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 assert(type(BATTLE_SCRIPT.Z081_Preparer)=='function','script Z non chargé')
 hero:ReplaceSkill('flamethrower',0,true);TASK:WaitTask(hero:EquipItem(d.InvItem('held_z_fire')))
 local opts=require('destiny.z_regles_080').options(hero,0);assert(#opts==1 and opts[1]=='inferno_overdrive','option incompatible')
 local center
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-4,4 do for dx=-4,4 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center)
 for dy=-4,4 do for dx=-4,4 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-5,center.Y-5),RogueElements.Loc(11,11));DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Right));map:UpdateExploration(hero)
 local team=d.MonsterTeam();local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
 team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore();local hp=target.HP
 z.reinitialiser()
 local function use(base,crystal,zid)
  TASK:WaitTask(hero:DequipItem());hero:ReplaceSkill(base,0,true);TASK:WaitTask(hero:EquipItem(d.InvItem(crystal)))
  local opts=require('destiny.z_regles_080').options(hero,0);assert(#opts==1 and opts[1]==zid,'option incorrecte '..zid)
  local charges=hero.Skills[0].Element.Charges;target:FullRestore();local hp=target.HP
  local action=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,action,true))
  assert(z.utilisee(),'usage non mémorisé '..zid);assert(hero.Skills[0].Element.Charges==charges-1,'PP incorrect '..zid)
  assert(target.HP<hp,'pas de dégâts '..zid);PrintInfo('[Z 081] action et dégâts OK '..zid)
 end
 use('flamethrower','held_z_fire','inferno_overdrive')
 local again=hero.Skills[0].Element.Charges;local r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,r,true));assert(hero.Skills[0].Element.Charges==again,'PP sur deuxième action')
 PrintInfo('[Z 081] seconde action refusée')
 z.reinitialiser();assert(not z.utilisee());PrintInfo('[Z 081] réinitialisation manuelle du compteur')
 hero:Transform(d.MonsterID('pikachu',0,'normal',Gender.Genderless));hero:RefreshTraits()
 use('thunderbolt','held_z_ten_million_volt_thunderbolt','ten_million_volt_thunderbolt')
 TASK:WaitTask(hero:DequipItem());z.reinitialiser();PrintInfo('[Z 081] FIN OK');GAME:CutsceneMode(false)
end
return M
