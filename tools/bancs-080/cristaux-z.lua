local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local z=require('destiny.z_regles_080')
 GAME:CutsceneMode(true);hero:ReplaceSkill('thunderbolt',0,true)
 for _,r in ipairs(z.regles) do
  local item=_DATA:GetItem(r.cristal);assert(item and not item.Released,'fiche '..r.cristal)
  local summary=_DATA.DataIndices[RogueEssence.Data.DataManager.DataType.Item]:Get(r.cristal)
  assert(summary and not summary.Released,'index '..r.cristal)
  local sprite=RogueEssence.Content.GraphicsManager.GetItem(item.Sprite);assert(sprite and sprite.TileWidth>0,'sprite '..r.cristal)
  TASK:WaitTask(hero:EquipItem(d.InvItem(r.cristal)));assert(hero.EquippedItem.ID==r.cristal,'équipement '..r.cristal)
  if r.cristal=='held_z_electric' then local options=z.options(hero,0);assert(#options==1 and options[1]=='gigavolt_havoc','option électrique') end
  PrintInfo('[CRISTAUX Z] '..r.cristal..' fiche index sprite équipement OK')
 end
 TASK:WaitTask(hero:DequipItem());assert(hero.EquippedItem.ID=='','déséquipement')
 PrintInfo('[CRISTAUX Z] FIN OK 35 équipements ; activation et acquisition non incluses');GAME:CutsceneMode(false)
end
return M
