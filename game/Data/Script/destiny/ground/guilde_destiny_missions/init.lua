require 'origin.common'
local suivi_interieurs = require 'destiny.suivi_interieurs'
local guilde_decors = require 'destiny.guilde_destiny_decors'

-- Salle des missions de la guilde (guilde_destiny_missions, 72x54 cases).
-- modèle de la guilde de référence (guild_second_floor) : deux tableaux au mur nord
-- (guilde a gauche, primes a droite) et, a l'entree dans la salle comme
-- au comptoir apres consultation, la cinematique de remise d'une mission
-- accomplie : le pokemon commanditaire et le pokemon sauve (ou le
-- hors-la-loi arrete) apparaissent devant les heros, remerciements,
-- recompense, points, puis ils repartent. Patron d'apparition emprunte a
-- souterrain_scene (CreateCharacterFromCharData / RemoveCharacter).
-- Les positions sont des constantes en tete de fichier : a ajuster apres
-- un premier passage en PMDO Dev si le mobilier/escaliers bougent.
local m = {}
local busy, leaving = false, false
local sortie_en_cours = false

local RECT_GUILDE = {286, 138, 64, 13}
local RECT_PRIMES = {802, 138, 64, 13}
local POS_HERO = {560, 648}
local POS_PARTNER = {528, 648}
local POS_CLIENT = {560, 612}
local POS_CLIENT_SEUL = {576, 612}
local POS_SAUVE = {592, 612}
local POS_CAMERA = {576, 612}

local function pause(n)
  pcall(function() GAME:WaitFrames(n or 20) end)
end

local function dire(acteur, txt)
  if acteur == nil then
    UI:WaitShowDialogue(txt)
    return
  end
  UI:SetSpeaker(acteur)
  UI:WaitShowDialogue(txt)
end

local function nom_colore(id, repli)
  local ok, v = pcall(function() return _DATA:GetMonster(id):GetColoredName() end)
  if ok and v ~= nil then return tostring(v) end
  return repli or tostring(id)
end

local function zone_coloree(mission)
  local ok, v = pcall(function()
    return _DATA.DataIndices[RogueEssence.Data.DataManager.DataType.Zone]
      :Get(mission.Donjon):GetColoredName()
  end)
  if ok and v ~= nil then return tostring(v) end
  return mission.NomDonjon or 'le donjon'
end

local function apparaitre(nom, espece, surnom, x, y, dir)
  local ok, act = pcall(function()
    local d = RogueEssence.Dungeon.CharData()
    d.BaseForm = RogueEssence.Dungeon.MonsterID(espece, 0, 'normal', Gender.Male)
    d.Nickname = surnom
    d.Level = 5
    local a = GROUND:CreateCharacterFromCharData(
      nom, RogueEssence.Dungeon.Character(d), x, y, dir)
    AI:DisableCharacterAI(a)
    pcall(function() GROUND:CharSetAnim(a, 'Idle', true) end)
    return a
  end)
  if ok then return act end
  return nil
end

local function aller(char, x, y, dir)
  if char == nil then return end
  pcall(function() GROUND:TeleportTo(char, x, y, dir) end)
end

local function emote(char, nom)
  if char == nil then return end
  pcall(function() GROUND:CharSetEmote(char, nom, 0) end)
end

-- Remise d'une mission accomplie, facon Hand_In_Missions de la guilde de référence.
local function jouer_remise(board_id)
  local core = require 'destiny.missions_quotidiennes'
  local mission = core.Active(board_id)
  if mission == nil or mission.Etat ~= 'reussie' then
    core.demande_remise = nil
    return
  end
  busy = true
  local hero = CH('PLAYER')
  local partner = CH('Teammate1')
  pcall(function() GAME:CutsceneMode(true) end)
  if partner ~= nil then
    pcall(function() AI:DisableCharacterAI(partner) end)
  end
  aller(hero, POS_HERO[1], POS_HERO[2], Direction.Up)
  aller(partner, POS_PARTNER[1], POS_PARTNER[2], Direction.Up)
  pcall(function() GAME:MoveCamera(POS_CAMERA[1], POS_CAMERA[2], 1, false) end)
  pcall(function() SOUND:StopBGM() end)

  local avec_sauve = mission.Type == 'sauvetage' or mission.Type == 'prime'
    or mission.Type == 'arrestation' or mission.Type == 'speciale'
  local pos_client = avec_sauve and POS_CLIENT or POS_CLIENT_SEUL
  local client = apparaitre('GuildeClient', mission.ClientEspece or 'eevee',
    mission.Client or 'Client', pos_client[1], pos_client[2], Direction.Down)
  local sauve = nil
  if avec_sauve then
    sauve = apparaitre('GuildeSauve', mission.Cible, mission.NomCible or 'Sauvé',
      POS_SAUVE[1], POS_SAUVE[2], Direction.Down)
  end

  pcall(function() GAME:FadeIn(40) end)
  pcall(function() SOUND:PlayBGM('Job Clear!.ogg', true) end)
  UI:ResetSpeaker()

  local cible = nom_colore(mission.Cible, mission.NomCible or '?')
  local t = mission.Type
  if t == 'sauvetage' then
    dire(client, 'Merci d\'avoir secouru ' .. cible .. ' !')
  elseif t == 'prime' or t == 'arrestation' then
    dire(client, 'Vous avez arrêté ' .. cible .. ' !')
  elseif t == 'exploration' then
    dire(client, 'Merci de m\'avoir emmené jusqu\'à l\'étage ' ..
      tostring(mission.Etage) .. ' de ' .. zone_coloree(mission) .. ' !')
  elseif t == 'livraison' then
    dire(client, 'Merci pour ce ' .. (mission.NomCible or 'colis') .. ' !')
  elseif t == 'speciale' then
    dire(client, 'Merci pour le sauvetage... et pour le reste !')
  else
    dire(client, 'Merci pour votre travail !')
  end
  pause(20)

  if sauve ~= nil then
    if t == 'prime' or t == 'arrestation' then
      emote(sauve, 'sweating')
      dire(sauve, 'Grr... la guilde m\'aura eu cette fois.')
    else
      emote(sauve, 'happy')
      dire(sauve, 'Merci... je vous dois la vie !')
    end
    pause(20)
  end
  UI:ResetSpeaker()

  dire(client, 'Tenez, ceci est ma récompense :')
  pause(20)
  local reclame = core.Reclamer(board_id)
  if not reclame then
    dire(client, 'Votre sac est plein... revenez me voir plus tard.')
    pause(20)
    if sauve ~= nil then pcall(function() GROUND:RemoveCharacter('GuildeSauve') end) end
    pcall(function() GROUND:RemoveCharacter('GuildeClient') end)
    pcall(function() GAME:CutsceneMode(false) end)
    if partner ~= nil then pcall(function() AI:EnableCharacterAI(partner) end) end
    core.demande_remise = nil
    busy = false
    return
  end
  local ev = core.dernier_evenement
  if mission.ItemBonus then
    dire(client, 'Et ceci, en bonus !')
    pause(20)
  end
  if type(ev) == 'table' and ev.RangUp then
    if partner ~= nil then
      dire(partner, 'Attends... le badge du tableau vient de briller !')
      pause(30)
      dire(partner, 'Rang ' .. ev.RangUp .. ' !')
      pause(20)
    end
  elseif type(ev) == 'table' and (ev.Points or 0) > 0 and partner ~= nil then
    dire(partner, tostring(ev.Points) .. ' points d\'explorateur enregistrés.')
    pause(20)
  end
  UI:ResetSpeaker()

  emote(client, 'happy')
  emote(sauve, 'happy')
  emote(partner, 'happy')
  pause(45)
  emote(client, '')
  emote(sauve, '')
  emote(partner, '')
  pause(20)

  pcall(function() SOUND:FadeOutBGM(40) end)
  if sauve ~= nil then pcall(function() GROUND:RemoveCharacter('GuildeSauve') end) end
  pcall(function() GROUND:RemoveCharacter('GuildeClient') end)
  pcall(function() GAME:CutsceneMode(false) end)
  if partner ~= nil then pcall(function() AI:EnableCharacterAI(partner) end) end
  core.demande_remise = nil
  busy = false
end

local function verifier_remises()
  local core = require 'destiny.missions_quotidiennes'
  for _, b in ipairs({'reverie', 'primes_guilde'}) do
    core.Verifier(b)
    local a = core.Active(b)
    if a ~= nil and a.Etat == 'reussie' then
      jouer_remise(b)
      return true
    end
  end
  return false
end

local function creer_tableau(map, nom, rect)
  if map:FindObject(nom) then return end
  local o = RogueEssence.Ground.GroundObject()
  o.EntName = nom
  o.Collider = RogueElements.Rect(rect[1], rect[2], rect[3], rect[4])
  o.Passable = false
  o:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Action)
  o:OnMapInit()
  map:AddObject(o)
end

function m.Init(map)
  creer_tableau(map, 'TableauGuilde', RECT_GUILDE)
  creer_tableau(map, 'TableauPrimes', RECT_PRIMES)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_missions')
  if map ~= nil and RogueEssence ~= nil and RogueEssence.Dungeon ~= nil and RogueEssence.Dungeon.BaseMap ~= nil then
    map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  end
end

function m.Enter(map)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_missions')
  suivi_interieurs.Activer(map)
  sortie_en_cours = false; GAME:FadeIn(20)
  if busy or leaving then return end
  local ok, err = pcall(function() verifier_remises() end)
  if not ok then print('[Destiny] guilde, remise auto : ' .. tostring(err)) end
end

function m.GameLoad(map)
  m.Init(map)
  pcall(guilde_decors.AppliquerAmbianceEtFenetres, map, 'guilde_destiny_missions')
  suivi_interieurs.Activer(map)
  sortie_en_cours = false; GAME:FadeIn(20)
  if busy or leaving then return end
  local ok, err = pcall(function() verifier_remises() end)
  if not ok then print('[Destiny] guilde, remise auto : ' .. tostring(err)) end
end

function m.GameSave(map) end

function m.Exit(map)
  leaving = true
  sortie_en_cours = true
end

function m.EscalierSud_Touch(obj, activator)
  if sortie_en_cours then return end
  if activator == nil or activator.EntName ~= 'PLAYER' then return end
  sortie_en_cours = true
  GAME:FadeOut(false, 20)
  if GAME.EnterGroundMap ~= nil then
    GAME:EnterGroundMap('guilde_destiny_interieur', 'guilde_destiny_accueil', 'EscalierNordMarker', true)
  else
    GAME:EnterZone('guilde_destiny_interieur', -1, 0, 0)
  end
end

function m.EscalierNord_Touch(obj, activator)
  if sortie_en_cours then return end
  if activator == nil or activator.EntName ~= 'PLAYER' then return end
  sortie_en_cours = true
  GAME:FadeOut(false, 20)
  if GAME.EnterGroundMap ~= nil then
    GAME:EnterGroundMap('guilde_destiny_interieur', 'guilde_destiny_grand_salon', 'ArriveeSudMarker', true)
  else
    GAME:EnterZone('guilde_destiny_interieur', -1, 2, 0)
  end
end

function m.TableauGuilde_Action(obj, hero)
  if busy or leaving then return end
  busy = true
  local ok, err = pcall(function() require('destiny.missions_reverie').OuvrirTableau() end)
  if not ok then print('[Destiny] Tableau Guilde : ' .. tostring(err)) end
  local ok2, err2 = pcall(function()
    local core = require 'destiny.missions_quotidiennes'
    if core.demande_remise == 'reverie' then jouer_remise('reverie') end
  end)
  if not ok2 then print('[Destiny] Guilde, remise : ' .. tostring(err2)) end
  busy = false
end

function m.TableauPrimes_Action(obj, hero)
  if busy or leaving then return end
  busy = true
  local ok, err = pcall(function() require('destiny.missions_primes').OuvrirTableau() end)
  if not ok then print('[Destiny] Tableau Primes : ' .. tostring(err)) end
  local ok2, err2 = pcall(function()
    local core = require 'destiny.missions_quotidiennes'
    if core.demande_remise == 'primes_guilde' then jouer_remise('primes_guilde') end
  end)
  if not ok2 then print('[Destiny] Primes, remise : ' .. tostring(err2)) end
  busy = false
end

return m
