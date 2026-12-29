require 'origin.common'
local marche_noir = require('destiny.souterrain_scene').make(2,{
{"Cornebre","La caisse de Corboss a éternué. Je te jure que je l’ai entendue !",253,196,253,196},
{"Gloupti","Si c’est la caisse de pommes, je veux bien enquêter.",224,226,224,226},
{"Farfuret","Le premier qui ouvre cette caisse nettoie la salle !",252,258,252,258},
{"Roublenard","Une gemme contre le plan du passage. Marché conclu ?",407,196,407,196},
{"Scorvol","Pourquoi son plan s’arrête au milieu du lac ?",436,226,436,226},
{"Tenefix","Et pourquoi ma gemme est déjà dans sa poche ?",406,258,406,258},
{"Ectoplasma","Les bonnes affaires se font dans l’ombre. Compare les offres, vérifie ce que tu échanges et garde tes pièces pour le retour.",152,176,152,176},
{"Corboss","Au marché, on négocie les prix, pas les promesses. Et une caisse reste fermée tant que son propriétaire ne l’ouvre pas.",328,160,328,160},
{"Mimiqui","Psst… La galerie de gauche mène à Réverie. Tu peux regarder sans acheter ; écoute les voix pour retrouver ton chemin.",504,176,504,176},
{"CornebreGuet", "Tu vois le tonneau, là ? Il était vide ce matin. Maintenant, il ronfle.", 118, 272, 118, 272},
{"Fouinar", "Chut ! Je cherche la caisse qui sent la Baie Oran… pas celle qui sent les pieds.", 152, 336, 152, 336},
{"Cradopaud", "Miaouss me propose un double des clés. Il a oublié que c’est moi qui ai changé la serrure.", 512, 240, 512, 240},
{"Miaouss", "Bon, la clé ne tourne pas. Mais regarde un peu cette finition !", 494, 230, 494, 230},
{"Crocorible", "Première fois au marché ? Je peux vous faire faire le tour.", 344, 352, 344, 352}
})

require('destiny.marche_noir_actualites').Brancher(marche_noir, {
  'Cornebre', 'Gloupti', 'Farfuret', 'Roublenard', 'Scorvol', 'Tenefix',
  'Ectoplasma', 'Corboss', 'Mimiqui', 'CornebreGuet', 'Fouinar', 'Cradopaud', 'Miaouss', 'Crocorible',
})

local AMBIANCES = {
  jour = '00 Jour — eau animée',
  aube = '01 Aube — eau animée',
  crepuscule = '02 Crépuscule — eau et braseros animés',
  nuit = '03 Nuit — eau et braseros animés',
}
local humeur_precedente = nil
local ok_meteo, meteo = pcall(require, 'destiny.meteo_reverie')
if not ok_meteo then meteo = nil end

local function moment_actuel()
  -- La première visite est une arrivée guidée après le coucher du soleil.
  -- Elle reste au crépuscule même si la météo d'un banc d'essai annonce le jour;
  -- une fois la cinématique terminée, le cycle normal reprend.
  local d = SV ~= nil and SV.Destiny or nil
  if d ~= nil and d.MarcheNoirIntroEnCours == true then return 'crepuscule' end
  local valeur
  if meteo and meteo.Moment then
    pcall(function() valeur = meteo.Moment() end)
  end
  if valeur == nil and d ~= nil then
    valeur = d.MomentScenario or d.MomentReverie
  end
  if AMBIANCES[valeur] ~= nil then return valeur end
  return 'jour'
end

local function appliquer_ambiance(map, forcer)
  if map == nil then return end
  local moment = moment_actuel()
  if not forcer and moment == humeur_precedente then return end
  local calques = map.Layers
  if calques ~= nil and calques.Count ~= nil then
    for i = 0, calques.Count - 1 do
      local ok, couche = pcall(function() return calques[i] end)
      if ok and couche ~= nil then
        local ambiance = nil
        for nom, titre in pairs(AMBIANCES) do
          if couche.Name == titre then ambiance = nom; break end
        end
        if ambiance ~= nil then couche.Visible = ambiance == moment end
      end
    end
  end
  if map.SetDestinyAmbiance ~= nil then
    pcall(function() map:SetDestinyAmbiance(moment, false) end)
  end
  humeur_precedente = moment
end

local init_base = marche_noir.Init
function marche_noir.Init(map)
  init_base(map)
  humeur_precedente = nil
  appliquer_ambiance(map, true)
end

local equipe_scene = require('destiny.equipe_scene')

local cinematique = require('destiny.cinematique')

local function parler(acteur, emotion, texte, placement)
  cinematique.Dire(acteur, emotion, texte, placement or 'standard')
  -- Les boîtes PMDO se ferment au rythme du joueur ; ce petit silence fixe
  -- laisse aussi retomber chaque réplique avant le plan ou le locuteur suivant.
  GAME:WaitFrames(20)
end

-- Comme dans le prologue Destiny, le héros ne parle pas à voix haute : ses
-- répliques restent des pensées entre parenthèses, accompagnées d’un geste.
local function penser(hero, emotion, texte)
  parler(hero, emotion, '(' .. texte .. ')', 'standard')
end

local function regarder(a, b)
  if a == nil or b == nil then return end
  pcall(function()
    if GROUND.CharTurnToCharAnimated ~= nil then
      GROUND:CharTurnToCharAnimated(a, b, 4)
    else
      GROUND:CharTurnToChar(a, b)
    end
  end)
end

local chemin = require('destiny.chemin')

local function premiere_arrivee(map)
  local d = SV.Destiny
  if d == nil or d.MarcheNoirIntroEnCours ~= true then return false end
  -- Le banc d'essai PMDO expose parfois le partenaire sous le nom `Partner`,
  -- alors que la sauvegarde joueur emploie `Teammate1`.
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1') or CH('Partner')
  if hero == nil or partenaire == nil then return false end
  local guide = CH('Crocorible')
  local corboss, ecto, mimi, roub = CH('Corboss'), CH('Ectoplasma'), CH('Mimiqui'), CH('Roublenard')
  local cornebre, gloupti = CH('Cornebre'), CH('Gloupti')

  local figes, blocs = {}, {}
  for _, nom in ipairs({'Cornebre', 'Gloupti', 'Farfuret', 'Roublenard', 'Scorvol', 'Tenefix',
    'Ectoplasma', 'Corboss', 'Mimiqui', 'CornebreGuet', 'Fouinar', 'Cradopaud', 'Miaouss', 'Crocorible'}) do
    local c = CH(nom)
    if c ~= nil then
      if c.AIEnabled ~= false then figes[#figes + 1] = c end
      if nom ~= 'Crocorible' then blocs[#blocs + 1] = {c.Position.X, c.Position.Y} end
    end
  end

  -- Les trois marcheurs avancent ensemble, avec de petits décalages.
  local function deplacer(g, h, p)
    local taches = {}
    for i, t in ipairs({{guide, g}, {hero, h}, {partenaire, p}}) do
      if t[1] ~= nil then
        taches[#taches + 1] = TASK:BranchCoroutine(function()
          GAME:WaitFrames((i - 1) * 14)
          chemin.Marcher(t[1], t[2], blocs, 1)
        end)
      end
    end
    TASK:JoinCoroutines(taches)
  end

  local function face(cible)
    if cible == nil then return end
    regarder(guide, cible)
    regarder(partenaire, cible)
    regarder(hero, cible)
  end

  local function plan(x, y, duree) GAME:MoveCamera(x, y, duree, false) end

  local function dire(acteur, emotion, texte, pause)
    if acteur == nil then return end
    cinematique.Dire(acteur, emotion, texte, 'standard')
    GAME:WaitFrames(pause or 10)
  end

  marche_noir.SetBusy(true)
  GAME:CutsceneMode(true)
  local ok, erreur = pcall(function()
    AI:DisableCharacterAI(partenaire)
    for _, c in ipairs(figes) do AI:DisableCharacterAI(c) end
    GROUND:TeleportTo(hero, 320, 384, Direction.Up)
    GROUND:TeleportTo(partenaire, 344, 384, Direction.Up)
    plan(340, 250, 1)
    GAME:WaitFrames(30)
    plan(336, 360, 90)

    cinematique.Emote(partenaire, 'exclaim', 'EVT_Emote_Exclaim_2')
    dire(partenaire, 'Surprised', 'Attends… C’est ÇA, le marché noir ?', 6)
    dire(partenaire, 'Normal', 'J’imaginais un type louche derrière une caisse. Pas tout un village !', 20)
    face(guide)
    regarder(guide, partenaire)
    dire(guide, 'Happy', 'Il y a aussi un type louche derrière une caisse. Plusieurs, même.')
    dire(guide, 'Normal', 'Par ici… Restez près de moi, je vous conduis au marché noir.')

    plan(336, 232, 110)
    deplacer({360, 200}, {312, 208}, {336, 216})
    face(corboss)
    regarder(corboss, partenaire)
    dire(guide, 'Normal', 'Corboss. Si deux clients se disputent, c’est lui qu’on va voir.')
    dire(corboss, 'Normal', 'Et quand j’arrive, bizarrement, ils sont déjà d’accord.', 20)
    dire(partenaire, 'Worried', 'On… on peut juste regarder ?')
    dire(corboss, 'Happy', 'Regarde tant que tu veux, petit. Touche pas aux caisses, c’est tout.')
    if cornebre ~= nil then
      plan(264, 212, 40)
      cinematique.Emote(cornebre, 'exclaim', 'EVT_Emote_Exclaim_2')
      dire(cornebre, 'Worried', 'Surtout celle du fond ! Elle a éternué !')
      dire(corboss, 'Normal', '…C’est une caisse, Cornebre.', 30)
    end

    plan(184, 208, 80)
    deplacer({200, 200}, {152, 208}, {176, 216})
    face(ecto)
    regarder(ecto, partenaire)
    dire(ecto, 'Happy', 'Hé hé… Des nouveaux. J’adore les nouveaux.')
    GROUND:CharSetEmote(partenaire, 'sweating', 1)
    dire(partenaire, 'Worried', 'C’est censé me rassurer ?')
    dire(ecto, 'Normal', 'Pas vraiment. Tiens, ça, par exemple. Tu sais ce que c’est ?', 6)
    dire(partenaire, 'Normal', 'Euh… une graine ?')
    dire(ecto, 'Happy', 'Perdu. Demande avant d’acheter, ça t’évitera des surprises.', 20)
    if gloupti ~= nil then
      regarder(gloupti, partenaire)
      dire(gloupti, 'Happy', 'Moi, je l’ai goûtée. C’était pas une graine.')
      dire(guide, 'Normal', 'On ne te demande pas, Gloupti.')
    end

    plan(472, 212, 110)
    deplacer({456, 208}, {504, 208}, {456, 232})
    face(mimi)
    regarder(mimi, partenaire)
    dire(mimi, 'Normal', 'Psst. Vous avez déjà l’air perdus.', 16)
    dire(partenaire, 'Surprised', 'On vient d’arriver !')
    dire(mimi, 'Happy', 'Justement. La galerie de gauche remonte à Réverie. Retenez au moins ça.')
    dire(partenaire, 'Happy', 'Gauche, Réverie. Ça, je peux.')
    if roub ~= nil then
      plan(428, 216, 40)
      dire(roub, 'Happy', 'Et pour le reste, j’ai un plan. Une petite gemme et il est à vous !')
      dire(guide, 'Normal', 'Son plan s’arrête au milieu d’un lac.', 14)
      dire(roub, 'Worried', 'Au milieu d’un très BEAU lac.', 24)
    end

    plan(336, 300, 100)
    deplacer({344, 296}, {312, 296}, {376, 296})
    regarder(guide, partenaire)
    regarder(partenaire, guide)
    regarder(hero, guide)
    dire(guide, 'Happy', 'Voilà, vous connaissez les têtes. Le reste, ça s’apprend en traînant.')
    dire(partenaire, 'Happy', 'Merci. Franchement, sans vous, j’aurais fait demi-tour.')
    dire(guide, 'Normal', 'La prochaine fois, c’est vous qui ferez la visite.', 16)
    penser(hero, 'Happy', 'Bizarre, bruyant… mais je crois que je vais revenir.')
    UI:ResetSpeaker()
  end)

  UI:ResetSpeaker()
  if not ok then print('[Destiny] Première arrivée au Marché noir interrompue : ' .. tostring(erreur)) end
  for _, c in ipairs(figes) do
    pcall(function() AI:EnableCharacterAI(c) end)
  end
  d.MarcheNoirIntroEnCours = nil
  d.MarcheNoirVisite = true
  pcall(function() equipe_scene.Suivre(partenaire, hero) end)
  pcall(function() GAME:MoveCamera(0, 0, 1, true) end)
  marche_noir.SetBusy(false)
  GAME:CutsceneMode(false)
  return true
end

local enter_base = marche_noir.Enter
function marche_noir.Enter(map)
  local intro = SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MarcheNoirIntroEnCours == true
  if intro and CH('PLAYER') ~= nil and (CH('Teammate1') or CH('Partner')) ~= nil then GAME:CutsceneMode(true) end
  enter_base(map)
  appliquer_ambiance(map, true)
  if not pcall(premiere_arrivee, map) then GAME:CutsceneMode(false) end
end

local game_load_base = marche_noir.GameLoad
function marche_noir.GameLoad(map)
  game_load_base(map)
  appliquer_ambiance(map, true)
end

local update_base = marche_noir.Update
function marche_noir.Update(map, time)
  update_base(map, time)
  appliquer_ambiance(map, false)
end

return marche_noir
