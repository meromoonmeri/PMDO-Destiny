local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap
 assert(hero);GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 local center
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-4,4 do for dx=-4,4 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center)
 for dy=-4,4 do for dx=-4,4 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-5,center.Y-5),RogueElements.Loc(11,11))
 DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Right));map:UpdateExploration(hero)
 local team=d.MonsterTeam();local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
 team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target.CharDir=Direction.Down;target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore()
 assert(not hero.DestinySpriteHidden and not target.DestinySpriteHidden)
 hero:DestinyHideSprite(12);assert(hero.DestinySpriteHidden,'masquage non actif');GAME:WaitFrames(15)
 assert(not hero.DestinySpriteHidden,'masquage non expiré');assert(not hero.StatusEffects:ContainsKey('none'),'statut none altéré')
 PrintInfo('[PATATI INTEGREE] masquage borné sans statut OK')
 TASK:BranchCoroutine(function() BATTLE_SCRIPT.PatatiV5_Sac(nil,nil,{User=hero,Target=target},{}) end)
 GAME:WaitFrames(10);assert(hero.DestinySpriteHidden and target.DestinySpriteHidden,'participants non masqués')
 assert(not hero.StatusEffects:ContainsKey('none') and not target.StatusEffects:ContainsKey('none'),'statut none contaminé')
 GAME:WaitFrames(120);assert(not hero.DestinySpriteHidden and not target.DestinySpriteHidden,'participants restés invisibles')
 PrintInfo('[PATATI INTEGREE] deux participants réapparaissent sans statut OK')
 hero:ReplaceSkill('lets_snuggle_forever',0,true);local hp=target.HP
 local r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,r));GAME:WaitFrames(20)
 assert(target.HP<hp,'pas de dégâts réels');assert(not hero.DestinySpriteHidden and not target.DestinySpriteHidden,'masquage persistant après attaque')
 assert(not hero.StatusEffects:ContainsKey('none') and not target.StatusEffects:ContainsKey('none'),'statut none modifié')
 PrintInfo('[PATATI INTEGREE] attaque complète, dégâts et nettoyage OK')
 PrintInfo('[PATATI INTEGREE] FIN OK');GAME:CutsceneMode(false)
end
return M
