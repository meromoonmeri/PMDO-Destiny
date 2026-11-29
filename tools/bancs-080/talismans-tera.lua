local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter
 assert(hero and hero.BaseForm.Species=='pikachu','Pikachu requis')
 GAME:CutsceneMode(true)
 local types={'normal','fire','water','grass','electric','ice','fighting','poison','ground','flying','psychic','bug','rock','ghost','dragon','dark','steel','fairy','stellar'}
 local function activer_manuellement(ch)
  local id=ch.EquippedItem.ID;local tp=string.match(id,'^held_tera_(%a+)$')
  if not tp then return false,'objet absent' end
  if tp=='stellar' then return false,'Stellaire absent du moteur' end
  local known=false;for _,t in ipairs(types) do if t==tp then known=true end end
  if not known then return false,'type inconnu' end
  TASK:WaitTask(ch:ChangeElement(tp,_DATA.DefaultElement,false,false))
  return true,tp
 end
 local count=0
 for _,tp in ipairs(types) do
  TASK:WaitTask(hero:ChangeElement('normal',_DATA.DefaultElement,false,false))
  local id='held_tera_'..tp;local entry=_DATA:GetItem(id);assert(entry,'fiche absente '..id)
  local summary=_DATA.DataIndices[RogueEssence.Data.DataManager.DataType.Item]:Get(id);assert(summary and not summary.Released,'index incohérent '..id)
  local sprite=RogueEssence.Content.GraphicsManager.GetItem(entry.Sprite);assert(sprite.TileWidth==16 and sprite.TileHeight==16,'icône V2 incorrecte '..id)
  TASK:WaitTask(hero:EquipItem(d.InvItem(id)));assert(hero.EquippedItem.ID==id,'objet non equipe '..id)
  assert(hero.Element1=='normal','activation non manuelle '..id)
  local ok,why=activer_manuellement(hero)
  if tp=='stellar' then assert(not ok and why=='Stellaire absent du moteur');PrintInfo('[TERA OBJETS] stellaire equipe; activation non prise en charge')
  else assert(ok and hero.Element1==tp,'type incorrect '..tp);count=count+1;PrintInfo('[TERA OBJETS] '..tp..' equipe; activation manuelle -> '..hero.Element1) end
 end
 assert(count==18,'types incomplets');TASK:WaitTask(hero:DequipItem());TASK:WaitTask(hero:ChangeElement('normal',_DATA.DefaultElement,false,false));PrintInfo('[TERA OBJETS V2] FIN OK 19 equipes; 18 types changes en banc, stellaire indisponible');GAME:CutsceneMode(false)
end
return M
