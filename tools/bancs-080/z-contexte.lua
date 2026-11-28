local M={}
function M.jouer()
 local d=RogueEssence.Dungeon
 local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap
 assert(hero,'Donjon requis');GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 -- Vérifier les surcharges .NET et l'isolation entre actions distinctes directement dans NLua.
 local hp=luanet.ctype(PMDC.Dungeon.TotalHPLost)
 local a=d.BattleContext(d.BattleActionType.Skill);local b=d.BattleContext(d.BattleActionType.Skill)
 a:AddContextStateInt(hp,true,4)
 local function bonus(ctx)
  local co=coroutine.create(function() CONDITION_SCRIPT.Dracaco_BonusSiTouche(nil,nil,ctx,{}) end)
  local ok,val=coroutine.resume(co);assert(ok,tostring(val));return val==true
 end
 assert(bonus(a) and not bonus(b),'fuite de contexte entre deux actions')
 PrintInfo('[Z CONTEXTE] appels NLua et deux actions indépendantes OK')
 local center
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-4,4 do for dx=-4,4 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center,'Zone de test introuvable')
 for dy=-4,4 do for dx=-4,4 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-5,center.Y-5),RogueElements.Loc(11,11))
 DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Down));map:UpdateExploration(hero)
 hero:ReplaceSkill('clangorous_soulblaze',0,true)
 local function run() hero:ReplaceSkill('clangorous_soulblaze',0,true);local r=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,r));GAME:WaitFrames(30) end
 run();assert(not hero.StatusEffects:ContainsKey('mod_attack'),'bonus sans cible')
 PrintInfo('[Z CONTEXTE] attaque sans cible : pas de bonus OK')
 local team=d.MonsterTeam();local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
 team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target.CharDir=Direction.Down;target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore()
 local avant=target.HP;run();assert(target.HP<avant,'cible sans dégâts');assert(hero.StatusEffects:ContainsKey('mod_attack'),'bonus absent après dégâts')
 for _,id in ipairs({'mod_attack','mod_defense','mod_special_attack','mod_special_defense','mod_speed'}) do assert(hero.StatusEffects:ContainsKey(id),'statut absent '..id) end
 PrintInfo('[Z CONTEXTE] dégâts et cinq bonus OK')
 -- Trou Noir ne doit toucher que les murs ordinaires sans effet de case.
 local wall=map:GetTile(RogueElements.Loc(center.X+2,center.Y+2));wall.Data=d.TerrainTile(_DATA.GenWall)
 local obj=luanet.import_type('System.Object');assert(obj.ReferenceEquals(map,_ZONE.CurrentMap),'ReferenceEquals NLua incorrect')
 BATTLE_SCRIPT.TrouNoirV2_BriserMurs(nil,nil,{User=hero},{})
 GAME:WaitFrames(40)
 assert(wall.Data.ID==_DATA.GenFloor,'mur standard non détruit')
 PrintInfo('[Z CONTEXTE] Trou Noir : même carte et mur standard OK')
 PrintInfo('[Z CONTEXTE] FIN OK');GAME:CutsceneMode(false)
end
return M
