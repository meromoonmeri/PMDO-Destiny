local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap;local tera=require('destiny.tera_080');local types={'normal','fire','water','grass','electric','ice','fighting','poison','ground','flying','psychic','bug','rock','ghost','dragon','dark','steel','fairy'}
 GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 TASK:WaitTask(hero:ChangeElement('water','flying',false,false));local a,b=hero.Element1,hero.Element2
 local ok=tera.activer(hero);assert(not ok and not LTBL(hero).Tera080Actif,'activation sans talisman')
 for _,tp in ipairs(types) do
  TASK:WaitTask(hero:EquipItem(d.InvItem('held_tera_'..tp)));local worked,reason=tera.activer(hero)
  assert(worked and reason==tp and hero.Element1==tp and hero.Element2==_DATA.DefaultElement,'activation '..tp)
  assert(LTBL(hero).Tera080Actif and LTBL(hero).Tera080Type==tp,'état '..tp)
  assert(not tera.activer(hero),'double activation '..tp)
  local off,why=tera.desactiver(hero);assert(off and why=='type restauré' and hero.Element1==a and hero.Element2==b,'restauration '..tp)
  assert(not LTBL(hero).Tera080Actif and not LTBL(hero).Tera080Type,'état résiduel '..tp)
  PrintInfo('[TERA ETAT] '..tp..' activation, double refus et restauration OK')
 end
 TASK:WaitTask(hero:EquipItem(d.InvItem('held_tera_stellar')));assert(not tera.activer(hero),'Stellaire non pris en charge')
 TASK:WaitTask(hero:EquipItem(d.InvItem('held_tera_fire')));assert(tera.activer(hero));TASK:WaitTask(hero:ChangeElement('grass',_DATA.DefaultElement,false,false))
 local off,why=tera.desactiver(hero);assert(off and why=='type ultérieur conservé' and hero.Element1=='grass','changement ultérieur écrasé')
 TASK:WaitTask(hero:ChangeElement(a,b,false,false));assert(tera.activer(hero));hero.ProxyAtk=200;hero.ProxyMAtk=100
 local center
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-5,5 do for dx=-5,5 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center);for dy=-5,5 do for dx=-5,5 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-6,center.Y-6),RogueElements.Loc(13,13));DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Down));map:UpdateExploration(hero)
 local team=d.MonsterTeam();local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0);team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target.CharDir=Direction.Down;target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore()
 hero:ReplaceSkill('tera_blast',0,true);local hp=target.HP;local result=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,result));assert(target.HP<hp,'Téra Explosion sans dégâts')
 assert(tera.desactiver(hero) and hero.Element1==a and hero.Element2==b,'restauration après combat')
 hero.ProxyAtk=-1;hero.ProxyMAtk=-1;TASK:WaitTask(hero:DequipItem())
 PrintInfo('[TERA ETAT] changement ultérieur préservé ; attaque Téra Feu réelle et restauration OK')
 PrintInfo('[TERA ETAT] FIN OK 18 types ; Stellaire refusé ; commande et cycle de sortie non raccordés');GAME:CutsceneMode(false)
end
return M
