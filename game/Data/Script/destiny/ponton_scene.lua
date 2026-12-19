local meteo=require 'destiny.meteo_reverie'
local equipe=require 'destiny.equipe_scene'
local S={}
local mer='Destiny_Falaise_Mer'
function S.make(carte)
 local m={};local sortie=false
 function m.Init(map)
  sortie=false
  map.EdgeView=RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  local hero=CH('PLAYER')
  if hero and GAME:GetPlayerPartyCount()>1 then
   local x,y=hero.Position.X,hero.Position.Y
   local px,py=require('destiny.plage_sablefin_scene').PositionPartenaire(map,x,y)
   equipe.Suivre(equipe.Partenaire(px,py,hero.Direction),hero)
  end
 end
 function m.Enter(map)
  sortie=false;SOUND:StopBattleSE(mer);SOUND:FadeInBattleSE(mer,90);GAME:FadeIn(20)
 end
 function m.GameLoad(map) m.Init(map);m.Enter(map) end
 function m.GameSave(map) end
 function m.Exit(map) SOUND:FadeOutBattleSE(mer,45) end
 function m.Update(map,time) end
 function m.VersSablefin_Touch(obj,hero)
  if sortie or (hero and hero.EntName~='PLAYER') then return end
  sortie=true;GAME:FadeOut(false,20)
  GAME:EnterGroundMap('passage_aquatique',meteo.CartePlageSablefin(),'retour_ponton')
 end
 function m.Lokhlass_Action(a,hero)
  UI:SetSpeaker(a);UI:WaitShowDialogue('Bonjour ! Je transporte les équipes entre les îles. Pour l’instant, les traversées sont suspendues. Revenez me voir plus tard !');UI:ResetSpeaker()
 end
 function m.AppelerLokhlass_Action(obj,hero) m.Lokhlass_Action(CH('Lokhlass'),hero) end
 return m
end
return S
