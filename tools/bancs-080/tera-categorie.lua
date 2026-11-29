local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local map=_ZONE.CurrentMap
 assert(hero);GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 local tera=require('destiny.tera_080');local K=luanet.import_type('RogueEssence.Data.BattleData+SkillCategory');local tbl=LTBL(hero)
 hero.ProxyAtk=200;hero.ProxyMAtk=100;tbl.Tera080Actif=false;assert(tera.categorie(hero)==K.Magical,'hors Téra doit être spéciale')
 tbl.Tera080Actif=true;tbl.Tera080Type='fire';assert(tera.categorie(hero)==K.Physical,'attaque supérieure')
 hero.ProxyAtk=100;assert(tera.categorie(hero)==K.Magical,'égalité doit rester spéciale')
 hero.ProxyMAtk=200;assert(tera.categorie(hero)==K.Magical,'attaque spéciale supérieure')
 local function status(id,level)
  local s=d.StatusEffect(id);s:LoadFromData();s.StatusStates:Get(luanet.ctype(d.StackState)).Stack=level
  TASK:WaitTask(hero:AddStatusEffect(hero,s,false))
 end
 status('mod_attack',6);assert(tera.categorie(hero)==K.Physical,'palier attaque ignoré')
 PrintInfo('[TERA CATEGORIE] hors Téra, égalité, physique, spéciale, palier attaque OK')
 TASK:WaitTask(hero:RemoveStatusEffect('mod_attack',false))
 hero.ProxyAtk=300;hero.ProxyMAtk=200;status('mod_special_attack',6);assert(tera.categorie(hero)==K.Magical,'palier spéciale ignoré')
 TASK:WaitTask(hero:RemoveStatusEffect('mod_special_attack',false))
 PrintInfo('[TERA CATEGORIE] palier attaque spéciale OK')
 local center
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-5,5 do for dx=-5,5 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center);for dy=-5,5 do for dx=-5,5 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-6,center.Y-6),RogueElements.Loc(13,13));DUNGEON:CharSetAction(hero,d.CharAnimIdle(center,Direction.Down));map:UpdateExploration(hero)
 local team=d.MonsterTeam();local target=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('mew',0,'normal',Gender.Genderless),100,'',0)
 team.Players:Add(target);target.Tactic=RogueEssence.Data.AITactic(_DATA:GetAITactic('wait_only'));target.Tactic:Initialize(target);target.CharLoc=RogueElements.Loc(center.X+1,center.Y);target.CharDir=Direction.Down;target:UpdateFrame();_DUNGEON:AddTeam(d.Faction.Foe,team);target:RefreshTraits();target:FullRestore()
 local sd=_DATA:GetSkill('tera_blast');assert(sd.Data.Category==K.Magical,'cache initial invalide')
 hero.ProxyAtk=200;hero.ProxyMAtk=100
 for _,active in ipairs({false,true}) do
  tbl.Tera080Actif=active;hero:ReplaceSkill('tera_blast',0,true);target:FullRestore();local hp=target.HP
  local result=d.ActionResult();TASK:WaitTask(_DUNGEON:ProcessUseSkill(hero,0,result));GAME:WaitFrames(30)
  assert(target.HP<hp,'pas de dégâts action réelle');assert(sd.Data.Category==K.Magical,'catégorie globale modifiée')
  PrintInfo('[TERA CATEGORIE] action réelle active='..tostring(active)..' dégâts et cache OK')
 end
 hero.ProxyAtk=-1;hero.ProxyMAtk=-1;tbl.Tera080Actif=nil;tbl.Tera080Type=nil
 PrintInfo('[TERA CATEGORIE] FIN OK');GAME:CutsceneMode(false)
end
return M
