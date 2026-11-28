local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local c=RogueEssence.Content;local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap
 assert(hero,'Donjon requis');GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 local center=nil
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-6,6 do for dx=-6,6 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center,'Aucune zone de test');for dy=-6,6 do for dx=-6,6 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-7,center.Y-7),RogueElements.Loc(15,15));map.ViewOffset=RogueElements.Loc(0,0)
 DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Down));map:UpdateExploration(hero)
 local spots={{-3,-2},{3,-2},{0,-3},{-3,2},{3,2},{0,3},{5,0}}
 local targets={}
 local function spawn(x,y,faction)
  local team=d.MonsterTeam();local e=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
  team.Players:Add(e);e.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));e.Tactic:Initialize(e);e.CharLoc=RogueElements.Loc(center.X+x,center.Y+y);e.CharDir=Direction.Down;e:UpdateFrame();_DUNGEON:AddTeam(faction,team);e:RefreshTraits();e:FullRestore();return e
 end
 for i,p in ipairs(spots) do targets[i]=spawn(p[1],p[2],d.Faction.Foe) end
 local ally=spawn(2,0,d.Faction.Friend)
 local tera=require('destiny.tera_080')
 local tbl=LTBL(hero)
 local variants={{false,'fire','normal'},{true,'fire','fire'},{true,'water','water'},{true,'ghost','ghost'},{true,'stellar','normal'},{false,'water','normal'}}
 local sd=_DATA:GetSkill('tera_blast');assert(sd,'fiche introuvable')
 for _,v in ipairs(variants) do
  for _,e in ipairs(targets) do e:FullRestore() end;ally:FullRestore();hero:ReplaceSkill('tera_blast',0,true)
  tbl.Tera080Actif=v[1];tbl.Tera080Type=v[2]
  local selected=tera.selection(hero);assert(selected==v[3],'mauvaise selection')
  local hp={};for i,e in ipairs(targets) do hp[i]=e.HP end;local hpally=ally.HP;local own=hero.HP
  local result=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,result));GAME:WaitFrames(100)
  for i=1,6 do assert(targets[i].HP<hp[i],v[3]..' cible '..i..' non touchee') end
  assert(targets[7].HP==hp[7] and ally.HP==hpally and hero.HP==own,'temoins incorrects')
  assert(sd.Data.Element=='normal','fiche globale modifiee')
  assert(sd.HitboxAction.PreActions[0].Emitter.Anim.Anim.AnimIndex=='Teraz_Charge_Normal','charge globale modifiee')
  PrintInfo('[TERA 080 TEST] OK input='..v[2]..' actif='..tostring(v[1])..' attendu='..v[3]..' six-cibles témoins cache')
 end
 tbl.Tera080Actif=nil;tbl.Tera080Type=nil
 PrintInfo('[TERA 080 TEST] FIN OK : selection et 6 actions');GAME:CutsceneMode(false)
end
return M
