require 'origin.common'
local equipe_scene = require 'destiny.equipe_scene'
local meteo_reverie = require 'destiny.meteo_reverie'
local carrefour_falaises_reverie = {}
local sortie_en_cours = false

function carrefour_falaises_reverie.Init(map)
  meteo_reverie.Appliquer(map)
  sortie_en_cours = false
  local hero = CH('PLAYER')
  if hero ~= nil and GAME:GetPlayerPartyCount() > 1 then
    local partenaire = equipe_scene.Partenaire(hero.Position.X + (hero.Position.X<64 and 24 or (hero.Position.X>map.Width*8-64 and -24 or 0)), hero.Position.Y + ((hero.Position.X<64 or hero.Position.X>map.Width*8-64) and 0 or (hero.Position.Y<64 and 24 or -24)), Direction.Down)
    equipe_scene.Suivre(partenaire, hero)
  end
end

local function entrer()
  sortie_en_cours = false
  GAME:FadeIn(20)
  SOUND:PlayBGM("Wigglytuff's Guild.ogg", true)
end
function carrefour_falaises_reverie.Enter(map) entrer() end
function carrefour_falaises_reverie.GameLoad(map) meteo_reverie.Appliquer(map); entrer() end
function carrefour_falaises_reverie.Update(map, time)
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MomentScenario ~= nil
      and SV.Destiny.MomentScenario ~= SV.Destiny.MomentReverie then
    meteo_reverie.Appliquer(map)
  end
end

local function aller(zone, ground, marqueur)
  if sortie_en_cours then return end
  sortie_en_cours = true
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  GAME:FadeOut(false, 20)
  GAME:EnterGroundMap(zone, ground, marqueur)
end

function carrefour_falaises_reverie.Nord_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  if sortie_en_cours then return end
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.VisiteVille == 'terminee' then
    local ground = meteo_reverie.CarteCliff()
    SV.Destiny.FalaiseAmbiance = ground
    aller('destiny_cliff_tests', ground, 'Dazzling_Entry_South')
    return
  end
  aller('destiny_cliff_tests', 'cliffdaytest', 'Dazzling_Entry_South')
end
function carrefour_falaises_reverie.Sud_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 aller('passage_aquatique', meteo_reverie.CartePlageSablefin(), 'entrance')
end
function carrefour_falaises_reverie.Est_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 aller('town02_waterfallvillage','WaterfallVillageCapital','entrance')
end
function carrefour_falaises_reverie.Ouest_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 aller('reverie','sentier_boise_reverie','carrefour')
end
return carrefour_falaises_reverie
