require 'origin.common'
local suivi_interieurs = require 'destiny.suivi_interieurs'
local guilde_decors = require 'destiny.guilde_destiny_decors'
local meteo_reverie = require 'destiny.meteo_reverie'

-- Accueil de la guilde (guilde_destiny_accueil, 64x48 cases) : grille de
-- l'escalier nord (vers la salle des missions) et son bouton.
-- Patron : grille du defile (souterrain_scene.cinematic_defile) et
-- creation runtime des tableaux (guilde_destiny_missions).
-- La grille (objet Destiny_GrilleMarche, 16 frames) est baissee par
-- defaut : elle bloque l'escalier nord (trigger EscalierNord en
-- 232,104,48,16). En entrant dans la zone devant la grille, ou en
-- activant le bouton a droite de l'escalier, une courte cinematique la
-- leve (tremblement, mecanisme, animation 0->15) et l'ouverture est
-- persistee (SV.Destiny.GrilleAccueilOuverte) : a chaque entree dans
-- l'accueil, l'etat est reapplique (frame par defaut, Passable,
-- obstacles de l'empreinte, bouton presse).
local m = {}
local busy, leaving = false, false
local sortie_en_cours = false
local carte = nil

local RECT_GRILLE = {216, 112, 80, 56}
local RECT_ZONE = {216, 200, 80, 40}
local RECT_BOUTON = {304, 160, 16, 16}
local CAMERA_GRILLE = {256, 140}

local function est_ouverte()
  return SV ~= nil and SV.Destiny ~= nil and SV.Destiny.GrilleAccueilOuverte == true
end

local function trouver(map, nom)
  local o = nil
  pcall(function() o = map:FindObject(nom) end)
  return o
end

local function appliquer(map)
  local g = trouver(map, 'GrilleAccueil')
  if g == nil then return end
  local ouverte = est_ouverte()
  pcall(function()
    GROUND:ObjectSetDefaultAnim(g, 'Destiny_GrilleMarche', 60,
      ouverte and 15 or 0, ouverte and 15 or 0, Direction.Down)
  end)
  pcall(function() g.Passable = ouverte end)
  pcall(function()
    for gx = 27, 36 do for gy = 14, 20 do map:SetObstacle(gx, gy, ouverte and 0 or 1) end end
  end)
  if ouverte then
    pcall(function()
      local b = trouver(map, 'BoutonGrilleAccueil')
      if b ~= nil then
        GROUND:ObjectSetDefaultAnim(b, 'Destiny_BoutonGrille', 60, 1, 1, Direction.Down)
      end
    end)
  end
end

local function dire(personnage, emotion, texte, hero)
  if personnage == nil or texte == nil then return end
  local cinematique = require 'destiny.cinematique'
  local placement = 'standard'
  if hero ~= nil and personnage.Position ~= nil and hero.Position ~= nil
      and personnage.Position.X > hero.Position.X then
    placement = 'droite'
  end
  cinematique.Dire(personnage, emotion or 'Normal', texte, placement)
end

local function ouvrir_grille(map)
  if busy or leaving or est_ouverte() then return false end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  local grille = trouver(map, 'GrilleAccueil')
  if hero == nil or grille == nil then return false end
  busy = true
  GAME:CutsceneMode(true)
  if partenaire ~= nil then pcall(function() AI:DisableCharacterAI(partenaire) end) end
  local ok, err = pcall(function()
    local cinematique = require 'destiny.cinematique'
    GAME:MoveCamera(CAMERA_GRILLE[1], CAMERA_GRILLE[2], 1, false)
    GAME:FadeIn(20)
    GAME:WaitFrames(10)
    local actions = {{hero, Direction.Up, 0, 4}}
    if partenaire ~= nil then actions[#actions + 1] = {partenaire, Direction.Up, 6, 4} end
    cinematique.TournerGroupe(actions)
    cinematique.Respirer(12)
    cinematique.Emote(partenaire, 'question', nil)
    cinematique.Respirer(10)
    dire(partenaire, 'Worried', "Une grille… verrouillée ?\nDevant l’escalier des missions ?", hero)
    cinematique.Respirer(16)
    dire(hero, 'Normal', "Alors on l’ouvre.\nDoucement, mais on l’ouvre.", hero)
    cinematique.Respirer(16)
    cinematique.Emote(hero, 'exclaim', 'EVT_Emote_Exclaim')
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(1, 2, 12))
    cinematique.Respirer(14)
    SOUND:PlayBattleSE('EVT_CH02_Guild_Gate_Open')
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(0, 3, 60))
    GROUND:ObjectSetAnim(grille, 5, 0, 15, Direction.Down, 1)
    GAME:WaitFrames(88)
    SOUND:PlayBattleSE('_UNK_DUN_Clank')
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(0, 2, 20))
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.GrilleAccueilOuverte = true
    appliquer(map)
    cinematique.Respirer(16)
  end)
  if not ok then
    print('[Destiny] grille accueil : ' .. tostring(err))
    if est_ouverte() then appliquer(map) end
  end
  -- Restauration propre (meme patron que cinematic_marche) : la scene
  -- se termine dans la meme salle, le partenaire reprend son suivi.
  pcall(function()
    if partenaire ~= nil then
      local team = require 'destiny.equipe_scene'
      team.Suivre(partenaire, hero)
    end
  end)
  pcall(function() GAME:MoveCamera(0, 0, 1, true) end)
  GAME:CutsceneMode(false)
  busy = false
  return true
end

local function creer_objet(map, nom, rect, passable, trigger)
  local o = trouver(map, nom)
  if o ~= nil then return o end
  o = RogueEssence.Ground.GroundObject()
  o.EntName = nom
  o.Collider = RogueElements.Rect(rect[1], rect[2], rect[3], rect[4])
  o.Passable = passable
  if trigger ~= nil then o:SetTriggerType(trigger) end
  o:OnMapInit()
  map:AddObject(o)
  return o
end

function m.Init(map)
  carte = map
  creer_objet(map, 'GrilleAccueil', RECT_GRILLE, false, nil)
  creer_objet(map, 'ZoneGrilleAccueil', RECT_ZONE, true,
    RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
  local b = creer_objet(map, 'BoutonGrilleAccueil', RECT_BOUTON, true,
    RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Action)
  if b ~= nil then
    pcall(function()
      GROUND:ObjectSetDefaultAnim(b, 'Destiny_BoutonGrille', 60, 0, 0, Direction.Down)
    end)
  end
  appliquer(map)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_accueil')
  if map ~= nil and RogueEssence ~= nil and RogueEssence.Dungeon ~= nil and RogueEssence.Dungeon.BaseMap ~= nil then
    map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  end
end

function m.Enter(map)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_accueil')
  suivi_interieurs.Activer(map)
  sortie_en_cours = false; GAME:FadeIn(20)
  appliquer(map)
end

function m.GameLoad(map)
  m.Init(map)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_accueil')
  suivi_interieurs.Activer(map)
  sortie_en_cours = false; GAME:FadeIn(20)
  appliquer(map)
end

function m.GameSave(map) end

function m.Exit(map)
  leaving = true
  sortie_en_cours = true
end

function m.ZoneGrilleAccueil_Touch(obj, hero)
  if busy or leaving or est_ouverte() then return end
  if hero == nil or hero.EntName ~= 'PLAYER' then return end
  ouvrir_grille(carte)
end

function m.BoutonGrilleAccueil_Action(obj, hero)
  if busy or leaving or est_ouverte() then return end
  ouvrir_grille(carte)
end

function m.EscalierNord_Touch(obj, activator)
  if sortie_en_cours then return end
  if activator == nil or activator.EntName ~= 'PLAYER' then return end
  sortie_en_cours = true
  GAME:FadeOut(false, 20)
  if GAME.EnterGroundMap ~= nil then
    GAME:EnterGroundMap('guilde_destiny_interieur', 'guilde_destiny_missions', 'ArriveeDepuisAccueilMarker', true)
  else
    GAME:EnterZone('guilde_destiny_interieur', -1, 1, 0)
  end
end

function m.SortieGuilde_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  if sortie_en_cours then return end
  sortie_en_cours = true
  if meteo_reverie ~= nil and meteo_reverie.SynchroniserZone ~= nil then
    meteo_reverie.SynchroniserZone()
  end
  local carte = (meteo_reverie ~= nil and meteo_reverie.CarteGuilde ~= nil and meteo_reverie.CarteGuilde()) or 'guilde_cliff_jour'
  local idx = (meteo_reverie ~= nil and meteo_reverie.IndexGuilde ~= nil and meteo_reverie.IndexGuilde()) or 23
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.PassageAmbiance = {
    carte = carte,
    x = 232,
    y = 282,
    dir = (Direction ~= nil and Direction.Down) or 0,
  }
  GAME:FadeOut(false, 20)
  GAME:EnterZone('town02_waterfallvillage', -1, idx, 0)
end

return m
