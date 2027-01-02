-- Couloir de Rêverie — scène du ground et cinématique du portail.
--
-- Qualité Reverie : même patron que destiny.souterrain_scene (Init /
-- Enter / Exit / Update, acteurs PNJ, hooks d'action, partenaire qui
-- suit) et dialogues via la bibliothèque partagée destiny.cinematique
-- (portraits PMDO/EoS, rotations désynchronisées, respirations de
-- 10 à 30 frames). Tous les appels moteur incertains sont protégés par
-- pcall : la scène ne doit jamais bloquer le jeu (le passage reste
-- fonctionnel même si l'animation du portail n'est pas reconnue).
--
-- La cinématique du portail (première arrivée devant l'arche) suit le
-- squelette de la cinématique de la grille du Marché noir :
--   héros immobiles face au portail, gardes (PNJ les plus proches)
--   pivotés vers eux, échanges dialogués, portail qui tremble puis
--   s'ouvre (objet PortailCouloir : Passable + EndFrame, comme la
--   grille), gardes écartés, centre libéré. Une seule fois par
--   sauvegarde (SV.Destiny.PortailCouloirOuvertV2 == 'oui').
--
-- Les PNJ interactifs viennent de destiny.couloir_pnj_data (produit par
-- construire_couloir.py à partir de la disposition de l'éditeur) :
-- { ent = 'Mascaïman', espece = 'sandile', x = ..., y = ..., dir = ...,
--   texte = '...' }. Leurs dialogues génériques sont éditables dans ce
-- fichier produit (réproduit à chaque cuisson) ou dans la table
-- DIALOGUES_PNJ ci-dessous si le fichier est absent.
--
-- Voir docs/GUIDE_CUTSCENE_COULOIR.md pour le réglage fin (timings,
-- textes, seuil de déclenchement, destinations des sorties).

local cinematique = require 'destiny.cinematique'

-- ---------------------------------------------------------------- réglages
local M = {}

-- Ancrage du portail (centre bas de l'arche, pixels PMDO) et caméra.
M.PORTAIL = { x = 192, y = 132, cam_y = 110 }
-- Déclenchement : héros dans cette zone devant l'arche (sud du portail).
M.SEUIL = { y_max = 172, x_half = 56 }

-- Dialogues de la cinématique (portraits standard PMDO, \n = retour ligne).
-- Ton aligné sur la cinématique de la grille (destiny.souterrain_scene).
M.DIALOGUES_PORTAIL = {
  garde = "STOP ! Le portail s'ouvre pas comme ça, les ptits !\nRègle du couloir : doucement...\net en silence !",
  garde2 = "Chef, ils ont l'air bien élevés…\nOn laisse passer ?",
  heros = "On vient en paix !\nOn veut juste traverser.",
  partenaire = "Oui ! Promis, on touche à rien !",
  ouverture = "Bon... passez. Mais doucement, hein !\nEt sans courir !",
}

-- Répliques génériques au clic (repli si couloir_pnj_data.lua est absent).
M.DIALOGUES_PNJ = {
  default = "Chut… surveille ton pas, le couloir écoute.",
}

local REACTIONS = { 'question', 'exclaim', 'happy', 'sweating', 'question', 'exclaim' }

-- ------------------------------------------------------------- utilitaires
local function dire(locuteur, hero, emotion, texte)
  if locuteur == nil or texte == nil then return end
  local placement = 'standard'
  if hero ~= nil and locuteur.Position ~= nil and hero.Position ~= nil
      and locuteur.Position.X > hero.Position.X then
    placement = 'droite'
  end
  cinematique.Dire(locuteur, emotion or 'Normal', texte, placement)
end

local function ligne_libre(map, x1, y1, x2, y2)
  local dx, dy = x2 - x1, y2 - y1
  local dist = math.sqrt(dx * dx + dy * dy)
  local etapes = math.max(1, math.floor(dist / 4))
  for i = 1, etapes - 1 do
    local x = math.floor((x1 + dx * i / etapes) / 8)
    local y = math.floor((y1 + dy * i / etapes) / 8)
    if map:GetObstacle(x, y) ~= 0 then return false end
  end
  return true
end

local function portail_ouvert_sv()
  return SV ~= nil and SV.Destiny ~= nil and SV.Destiny.PortailCouloirOuvertV2 == 'oui'
end

-- Ouverture du portail : même patron que ouvrir_grille (souterrain_scene).
-- L'objet PortailCouloir est une planche .dir 16 frames (0-7 fermé,
-- 8-15 ouvert, bascule brutale validée dans l'éditeur) : EndFrame=15
-- fait défiler la planche jusqu'à l'état ouvert.
local function ouvrir_portail(map, animer)
  local portail = nil
  pcall(function() portail = map:FindObject('PortailCouloir') end)
  if portail == nil then return end
  pcall(function() portail.Passable = true end)
  pcall(function() portail.CurrentAnim.EndFrame = 15 end)
  pcall(function() portail.ObjectAnim.EndFrame = 15 end)
  if animer then pcall(function() GROUND:CharSetAnim(portail, 'Open', true) end) end
end

-- ------------------------------------------------------------------- scène
function M.make(defs)
  defs = defs or {}
  local m, actors = {}, {}
  local tick, busy, leaving = 0, false, false
  local map_ref = nil
  local cinematic_portail = nil

  local function stop(a, s)
    if s and s.walk then TASK:StopEntityTask(a); s.walk = false; GROUND:CharEndAnim(a) end
  end

  local function acteur_proche_portail(n)
    -- Les PNJ les plus proches de l'arche (les « gardes » de la scène),
    -- triés par distance croissante depuis leur position de définition.
    local px, py = M.PORTAIL.x, M.PORTAIL.y
    local tries = {}
    for _, d in ipairs(defs) do
      local dx, dy = d.x - px, d.y - py
      table.insert(tries, { d = d, dist = dx * dx + dy * dy })
    end
    table.sort(tries, function(a, b) return a.dist < b.dist end)
    local out = {}
    for i = 1, math.min(n, #tries) do
      local c = CH(tries[i].d.ent)
      if c ~= nil then table.insert(out, c) end
    end
    return out
  end

  function m.Init(map)
    actors = {}; tick = 0; busy = false; leaving = false; map_ref = map
    if portail_ouvert_sv() then pcall(function() ouvrir_portail(map, false) end) end
    map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
    for i, d in ipairs(defs) do actors[d.ent] = { next = 45 * i + 90, walk = false } end
    local hero = CH('PLAYER')
    -- Une cinématique précédente peut avoir laissé le héros sans collision.
    if hero then hero.CollisionDisabled = false end
    if hero and GAME:GetPlayerPartyCount() > 1 then
      local team = require 'destiny.equipe_scene'
      local x, y = hero.Position.X, hero.Position.Y
      for _, v in ipairs({ { 16, 0 }, { -16, 0 }, { 0, 16 }, { 0, -16 } }) do
        local u, w = x + v[1], y + v[2]
        local ok = true
        for i = math.floor(u / 8), math.floor((u + 15) / 8) do
          for j = math.floor(w / 8), math.floor((w + 15) / 8) do
            if map:GetObstacle(i, j) ~= 0 then ok = false end
          end
        end
        if ok then
          local partner = team.Partenaire(u, w, hero.Direction)
          if partner then team.Suivre(partner, hero); partner.CollisionDisabled = true end
          break
        end
      end
    end
  end

  function m.Enter(map)
    if synchroniser_ambiance_couloir(false) then return end
    restaurer_passage_couloir(map)
    GAME:FadeIn(20)
  end

  function m.GameLoad(map) m.Init(map); m.Enter(map) end
  function m.GameSave(map) end

  function m.Exit(map)
    leaving = true
    for name, s in pairs(actors) do stop(CH(name), s) end
  end

  -- PNJ interactifs : dialogue au clic (même patron que le Marché noir).
  -- Le catalogue dialogues_pnj_data.lua fournit accueil/cutscene/variantes ;
  -- le texte de couloir_pnj_data.lua reste le repli.
  local function jouer_dialogue(a, ent, espece, repli)
    pcall(function() local hero=CH('PLAYER'); if hero then GROUND:CharTurnToCharAnimated(a,hero,8) end end)
    pcall(function() local tp=CH('Teammate1'); if tp then GROUND:CharTurnToCharAnimated(tp,a,8) end end)
    local ok, res = pcall(function() return require('destiny.dialogues_pnj_data').Choisir(ent, espece) end)
    if ok and res and res.lignes then
      if res.emote then
        pcall(function() GROUND:CharSetEmote(a, res.emote, 1); GAME:WaitFrames(10) end)
      end
      UI:SetSpeaker(a)
      for _, ln in ipairs(res.lignes) do UI:WaitShowDialogue(ln) end
      UI:ResetSpeaker()
      return true
    end
    if repli and repli ~= '' then
      UI:SetSpeaker(a)
      UI:WaitShowDialogue(repli)
      UI:ResetSpeaker()
      return true
    end
    return false
  end
  -- Le texte de repli vient de couloir_pnj_data.lua.
  for _, d in ipairs(defs) do
    m[d.ent .. '_Action'] = function(a, hero)
      if busy or leaving then return end
      busy = true
      local s = actors[d.ent]
      stop(a, s)
      jouer_dialogue(a, d.ent, d.espece, d.texte or M.DIALOGUES_PNJ.default)
      s.next = tick + 105
      busy = false
    end
  end

  -- Cinématique du portail (première arrivée devant l'arche).
  cinematic_portail = function(map)
    if busy or leaving or portail_ouvert_sv() then return false end
    local hero = CH('PLAYER')
    if hero == nil then return false end
    local partenaire = CH('Teammate1')
    local gardes = acteur_proche_portail(2)
    local garde1 = gardes[1]
    busy = true
    GAME:CutsceneMode(true)
    if partenaire ~= nil then pcall(function() AI:DisableCharacterAI(partenaire) end) end
    for _, g in ipairs(gardes) do
      pcall(function() GROUND:CharSetAnim(g, 'Idle', true) end)
    end
    local ok, err = pcall(function()
      -- Caméra centrée sur le portail, au-dessus de la boîte de dialogue.
      GAME:MoveCamera(M.PORTAIL.x, M.PORTAIL.cam_y, 1, false)
      GAME:FadeIn(20)
      GAME:WaitFrames(30)
      -- Les héros ne bougent pas : ils pivotent vers le portail et les gardes.
      local tours = { { hero, Direction.Up, 6, 5 } }
      if partenaire ~= nil then tours[#tours + 1] = { partenaire, Direction.Up, 0, 5 } end
      for i, g in ipairs(gardes) do
        tours[#tours + 1] = { g, Direction.Down, (i - 1) * 6, 5 }
      end
      cinematique.TournerGroupe(tours)
      cinematique.Respirer(20)
      if garde1 ~= nil then
        cinematique.Emote(garde1, 'exclaim', 'EVT_Emote_Exclaim')
        cinematique.Respirer(12)
        dire(garde1, hero, 'Normal', M.DIALOGUES_PORTAIL.garde)
        cinematique.Respirer(20)
        if gardes[2] ~= nil then
          cinematique.TournerGroupe({ { gardes[2], Direction.DownRight, 0, 5 } })
          cinematique.Emote(gardes[2], 'question', nil)
          cinematique.Respirer(12)
          dire(gardes[2], hero, 'Worried', M.DIALOGUES_PORTAIL.garde2)
          cinematique.Respirer(16)
        end
        cinematique.Emote(garde1, 'sweating', nil)
        cinematique.Respirer(10)
        dire(garde1, hero, 'Normal', M.DIALOGUES_PORTAIL.ouverture)
        cinematique.Respirer(20)
      end
      if partenaire ~= nil then
        cinematique.Emote(partenaire, 'sweatdrop', nil)
        cinematique.Respirer(10)
        dire(partenaire, hero, 'Worried', M.DIALOGUES_PORTAIL.partenaire)
        cinematique.Respirer(16)
      end
      cinematique.Emote(hero, 'sweatdrop', nil)
      cinematique.Respirer(10)
      dire(hero, hero, 'Normal', M.DIALOGUES_PORTAIL.heros)
      cinematique.Respirer(16)
      -- Le portail tremble, puis s'ouvre (bascule brutale de la planche).
      local portail = nil
      pcall(function() portail = map:FindObject('PortailCouloir') end)
      if portail ~= nil then
        local gx = nil
        pcall(function() gx = portail.Position.X end)
        if gx ~= nil then
          for i = 1, 3 do
            local dx = (i % 2 == 0) and -4 or 4
            pcall(function() portail.Position.X = gx + dx end)
            GAME:WaitFrames(6)
          end
          pcall(function() portail.Position.X = gx end)
        end
      end
      cinematique.Respirer(10)
      ouvrir_portail(map, true)
      GAME:WaitFrames(30)
      -- Les gardes s'écartent de 24 px, le centre est libéré pour le passage.
      for _, g in ipairs(gardes) do
        local gx, gy = g.Position.X, g.Position.Y
        for _, v in ipairs({ { -24, 0 }, { 24, 0 }, { 0, 24 } }) do
          if ligne_libre(map, gx, gy, gx + v[1], gy + v[2]) then
            local tx, ty = gx + v[1], gy + v[2]
            pcall(function() GROUND:MoveToPosition(g, tx, ty, false, 1) end)
            break
          end
        end
      end
      cinematique.Respirer(20)
      if partenaire ~= nil then cinematique.Emote(partenaire, 'happy', nil) end
      cinematique.Respirer(14)
    end)
    if ok then
      SV.Destiny = SV.Destiny or {}
      SV.Destiny.PortailCouloirOuvertV2 = 'oui'
    end
    UI:ResetSpeaker()
    pcall(function()
      local team = require 'destiny.equipe_scene'
      if partenaire ~= nil then team.Suivre(partenaire, hero) end
    end)
    pcall(function() GAME:MoveCamera(0, 0, 1, true) end)
    GAME:CutsceneMode(false)
    busy = false
    if not ok then print('[Destiny] portail couloir : ' .. tostring(err)) end
    return true
  end

  -- Boucle de jeu : émotes d'ambiance des PNJ + seuil du portail.
  -- Le déclenchement de la cinématique est testé par position du héros
  -- (patron Update de souterrain_scene, aucun hook d'objet requis).
  function m.Update(map, time)
    if leaving or busy then return end
    tick = tick + 1
    for i, d in ipairs(defs) do
      local s = actors[d.ent]
      if s and not s.walk and tick >= s.next then
        local a = CH(d.ent)
        if a and not a.IsInteracting then
          GROUND:CharSetEmote(a, REACTIONS[((i - 1) % #REACTIONS) + 1], 1)
          s.next = tick + 540
        end
      end
    end
    if tick % 15 == 0 then pcall(function()
      local hero = CH('PLAYER')
      if hero then
        local dlg = require 'destiny.dialogues_pnj_data'
        local jour = dlg.Journee()
        for _, sc in ipairs(dlg.SCENES_COULOIR or {}) do
          if not dlg.SceneDejaVue(sc.id, jour) then
            local dx = hero.Position.X - sc.x; local dy = hero.Position.Y - sc.y
            if dx*dx + dy*dy <= sc.rayon * sc.rayon then
              local a1 = CH(sc.a); local a2 = CH(sc.b)
              if a1 and a2 then
                dlg.MarquerScene(sc.id, jour)
                busy = true
                local s1 = actors[sc.a]; local s2 = actors[sc.b]
                if s1 then stop(a1, s1) end
                if s2 then stop(a2, s2) end
                local ok = pcall(function()
                  local version = sc.versions[(dlg.NuitActuelle() % 2) + 1]
                  for _, ln in ipairs(version) do
                    local spk = ln[1] == 'a' and a1 or a2
                    pcall(function() GROUND:CharSetEmote(spk, ln[2], 1) end)
                    UI:SetSpeaker(spk); UI:WaitShowDialogue(ln[3]); UI:ResetSpeaker()
                    GAME:WaitFrames(8)
                  end
                end)
                if not ok then print('[Destiny] scene couloir: ' .. sc.id) end
                if s1 then s1.next = tick + 105 end
                if s2 then s2.next = tick + 105 end
                busy = false
                break
              end
            end
          end
        end
      end
    end) end
    if not portail_ouvert_sv() then
      local hero = CH('PLAYER')
      if hero ~= nil and hero.Position.Y <= M.SEUIL.y_max
          and math.abs(hero.Position.X - M.PORTAIL.x) <= M.SEUIL.x_half then
        cinematic_portail(map)
      end
    end
  end

  -- Sorties du couloir (GUIDE_CUTSCENE_COULOIR §6) : nord, par le
  -- portail ouvert, vers le Marché noir dans la variante d'ambiance
  -- courante ; sud, retour au centre de Réverie (même destination que
  -- la sortie sud du défilé dans souterrain_scene).
  function m.PassageNord_Touch(obj, hero)
    if busy or leaving or (hero and hero.EntName ~= 'PLAYER') then return end
    leaving = true
    GAME:FadeOut(false, 20)
    GAME:EnterGroundMap('reverie', meteo_reverie.CarteMarcheNoir(), 'entrance')
  end

  function m.PassageSud_Touch(obj, hero)
    if busy or leaving or (hero and hero.EntName ~= 'PLAYER') then return end
    leaving = true
    GAME:FadeOut(false, 20)
    GAME:EnterGroundMap('town02_waterfallvillage', 'reverie_centre', 'entrance')
  end

  return m
end

return M
