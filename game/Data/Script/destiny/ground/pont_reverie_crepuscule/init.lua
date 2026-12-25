require 'origin.common'
local equipe_scene = require 'destiny.equipe_scene'
local meteo_reverie = require 'destiny.meteo_reverie'
local pont_reverie_crepuscule = {}
local sortie_en_cours = false

function pont_reverie_crepuscule.Init(map)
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
function pont_reverie_crepuscule.Enter(map) entrer() end
function pont_reverie_crepuscule.GameLoad(map) meteo_reverie.Appliquer(map); entrer() end
function pont_reverie_crepuscule.Update(map, time)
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

function pont_reverie_crepuscule.Ouest_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 aller('falaise_promontoire',meteo_reverie.CartePromontoire(),'entrance_plateau')
end
function pont_reverie_crepuscule.Est_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 aller('reverie','rive_est_reverie_crepuscule','pont')
end
return pont_reverie_crepuscule
