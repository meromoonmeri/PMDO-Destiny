require 'origin.common'
local suivi=require 'destiny.suivi_interieurs'
local m={}
local sort=false
function m.Init(map) sort=false end
function m.Enter(map) sort=false;suivi.Activer(map);GAME:FadeIn(20) end
function m.GameLoad(map) m.Enter(map) end
function m.GameSave(map) end
function m.Update(map,time) end
function m.Exit(map) end
function m.RetourDojo_Touch(obj,a)
 if sort or (a and a.EntName~='PLAYER') then return end
 sort=true;GAME:FadeOut(false,20)
 GAME:EnterGroundMap('town02_waterfallvillage','dojo_kingambit','MarowakDojoDungeonEntranceMarker')
end
function m.Portail_Action(obj,a)
 UI:ResetSpeaker();UI:WaitShowDialogue('Le reflet du portail tremble au rythme de la source.')
end
return m
