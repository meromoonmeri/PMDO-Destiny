require 'origin.common'
local equipe_scene = require 'destiny.equipe_scene'
local meteo_reverie = require 'destiny.meteo_reverie'
local sentier_boise_reverie = {}
local sortie_en_cours = false
local frames_depuis_entree = 0

function sentier_boise_reverie.Init(map)
  meteo_reverie.Appliquer(map)
  sortie_en_cours = false
  frames_depuis_entree = 0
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
function sentier_boise_reverie.Enter(map) entrer() end
function sentier_boise_reverie.GameLoad(map) meteo_reverie.Appliquer(map); entrer() end
function sentier_boise_reverie.Update(map, time)
  frames_depuis_entree = frames_depuis_entree + 1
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

function sentier_boise_reverie.Est_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 if frames_depuis_entree < 45 then return end
 aller('reverie','carrefour_falaises_reverie','sentier')
end
function sentier_boise_reverie.Nord_Touch(obj,activator)
 if activator and activator.EntName~='PLAYER' then return end
 if frames_depuis_entree < 45 then return end
 local carte=meteo_reverie.CarteEtangDoyen()
 SV.Destiny=SV.Destiny or {}
 SV.Destiny.PassageAmbianceEtangDoyen={carte=carte,x=376,y=512,dir=Direction.Up}
 aller('reverie',carte,'entrance')
end
return sentier_boise_reverie
