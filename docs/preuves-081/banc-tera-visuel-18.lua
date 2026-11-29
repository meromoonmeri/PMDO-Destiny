local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local c=RogueEssence.Content;local h=_DUNGEON.FocusedCharacter;local map=_ZONE.CurrentMap;local tera=require('destiny.tera_080')
 GAME:CutsceneMode(true);map.MapTeams:Clear();map.AllyTeams:Clear();map.Items:Clear()
 local center=nil
 for y=7,map.Height-8 do for x=7,map.Width-8 do local good=true
  for dy=-4,4 do for dx=-4,4 do local t=map:GetTile(RogueElements.Loc(x+dx,y+dy));if t.Effect.ID~='' or (t.Data.ID~=_DATA.GenWall and t.Data.ID~=_DATA.GenFloor) then good=false end end end
  if good then center=RogueElements.Loc(x,y);break end end if center then break end end
 assert(center,'pas de zone libre')
 for dy=-4,4 do for dx=-4,4 do map:GetTile(RogueElements.Loc(center.X+dx,center.Y+dy)).Data=d.TerrainTile(_DATA.GenFloor) end end
 map:MapModified(RogueElements.Loc(center.X-5,center.Y-5),RogueElements.Loc(11,11))
 local dirs={{'bas',Direction.Down},{'bas-gauche',Direction.DownLeft},{'gauche',Direction.Left},{'haut-gauche',Direction.UpLeft},{'haut',Direction.Up},{'haut-droite',Direction.UpRight},{'droite',Direction.Right},{'bas-droite',Direction.DownRight}}
 local types={{'normal','TeraGen_Normal'},{'fire','TeraGen_Feu'},{'water','TeraGen_Eau'},{'grass','TeraGen_Plante'},{'electric','TeraV7_CouronneElectrik'},{'ice','TeraGen_Glace'},{'fighting','TeraGen_Combat'},{'poison','TeraGen_Poison'},{'ground','TeraGen_Sol'},{'flying','TeraGen_Vol'},{'psychic','TeraGen_Psy'},{'bug','TeraGen_Insecte'},{'rock','TeraGen_Roche'},{'ghost','TeraGen_Spectre'},{'dragon','TeraGen_Dragon'},{'dark','TeraGen_Tenebres'},{'steel','TeraGen_Acier'},{'fairy','TeraGen_Fee'}}
 for _,typ in ipairs(types) do
  TASK:WaitTask(h:DequipItem());TASK:WaitTask(h:EquipItem(d.InvItem('held_tera_'..typ[1])))
  local s=c.GraphicsManager.GetAttackSheet(typ[2]);assert(s.TotalFrames==32,'banque invalide '..typ[2])
  local ok,why=tera.activer(h);assert(ok,'activation '..typ[1]..' '..tostring(why));assert(h.DestinyTeraVisual==typ[1]);assert(h.Element1==typ[1])
  PrintInfo('[TERA VISUEL 081] TYPE '..typ[1]..' BANQUE '..typ[2]..' DEBUT')
  for _,dir in ipairs(dirs) do DUNGEON:CharSetAction(h,d.CharAnimIdle(center,dir[2]));map:UpdateExploration(h);GAME:WaitFrames(15);PrintInfo('[TERA VISUEL 081] TYPE '..typ[1]..' '..dir[1]..' OK') end
  local result=tera.desactiver(h);assert(result and h.DestinyTeraVisual==nil,'nettoyage visuel '..typ[1])
  PrintInfo('[TERA VISUEL 081] TYPE '..typ[1]..' FIN OK')
 end
 TASK:WaitTask(h:DequipItem());PrintInfo('[TERA VISUEL 081] FIN OK 18 types x 8 directions, recoloration individuelle');GAME:CutsceneMode(false)
end
return M
