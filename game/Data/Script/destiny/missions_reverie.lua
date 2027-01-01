-- Tableau officiel de Reverie Town (facade) : le meme systeme quotidien,
-- mais missions OFFICIELLES : PokeDollars, bonus objets, et surtout des
-- POINTS D'EXPLORATEUR qui font monter le rang de l'equipe (badge
-- Bronze -> Grand Maitre), comme dans Explorers of Sky.
-- Types : sauvetage, livraison, prime, exploration, mission speciale.
local missions = {}
local core = require 'destiny.missions_quotidiennes'
local BOARD = 'reverie'

function missions.Jour() return core.Jour() end
function missions.OffresDuJour() return core.Offres(BOARD) end
function missions.Actuelle() return core.Active(BOARD) end
function missions.Accepter(slot) return core.Accepter(BOARD, slot or 0) end
function missions.Verifier() return core.Verifier(BOARD) end
function missions.Reclamer() return core.Reclamer(BOARD) end
function missions.Points() return core.Points() end
function missions.Rang() return core.Rang() end

local function pause()
  pcall(function() GAME:WaitFrames(30) end)
end

local function partenaire_dit(lignes)
  local tp = nil
  pcall(function() tp = CH('Teammate1') end)
  if tp == nil then return end
  pcall(function()
    UI:SetSpeaker(tp)
    for i, ln in ipairs(lignes) do
      if i > 1 then pause() end
      UI:WaitShowDialogue(ln)
    end
    UI:ResetSpeaker()
  end)
end

local function jouer_evenement()
  local ev = core.dernier_evenement
  core.dernier_evenement = nil
  if type(ev) ~= 'table' then return end
  if ev.RangUp then
    local lignes = {
      'Attends... le badge du tableau vient de briller !',
      'Rang ' .. ev.RangUp .. ' ! Nouveau rang d\'explorateur de Reverie.',
    }
    if ev.RecompenseRang then
      lignes[#lignes + 1] = 'La guilde offre : ' .. ev.RecompenseRang .. '.'
    end
    partenaire_dit(lignes)
  elseif (ev.Points or 0) > 0 then
    partenaire_dit({
      ev.Points .. ' points d\'explorateur enregistres au tableau officiel.',
    })
  end
end

function missions.EtudierTableau()
  require('destiny.interface_tableau').Ouvrir(BOARD)
  jouer_evenement()
end

function missions.LireRegles()
  UI:WaitShowDialogue('Tableau officiel de Reverie — jour ' ..
    tostring(core.Jour() + 1) .. '\nTrois offres neuves chaque jour, pour les equipes enregistrees.')
  UI:WaitShowDialogue('Chaque mission officielle rapporte des PokeDollars, parfois un objet bonus, et des points d\'explorateur.\nLes points font grimper le rang : Bronze, Argent, Or, Diamant... jusqu\'a Grand Maitre, avec un cadeau de la guilde a chaque palier.')
  UI:WaitShowDialogue('Prime : le compteur de combat (experience rapportee d\'un donjon) ou le recrutement de la cible.\nExploration : atteindre l\'etage demande, journalise en donjon.\nMission speciale : deux preuves a rapporter au tableau.')
end

function missions.OuvrirTableau()
  UI:ResetSpeaker()
  UI:BeginChoiceMenu('Badge ' .. core.Rang().nom .. ' - ' .. tostring(core.Points()) ..
    ' pts\nQue souhaitez-vous consulter ?', {'Missions', 'Regles de la guilde', 'Fermer'}, 1, 3)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == 1 then missions.EtudierTableau()
  elseif choix == 2 then missions.LireRegles() end
end

return missions
