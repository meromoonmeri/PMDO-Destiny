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
function missions.Actuelle()
  local m = core.Active(BOARD)
  -- Les scripts ville hérités lisent l'ancienne clé Zone ; le cœur expose
  -- Donjon. Alias posé sur la mission active (table du SV).
  if m ~= nil and m.Zone == nil then m.Zone = m.Donjon end
  return m
end
function missions.Accepter(slot) return core.Accepter(BOARD, slot or 0) end
function missions.Verifier() return core.Verifier(BOARD) end
function missions.Reclamer() return core.Reclamer(BOARD) end

-- Compatibilité avec les scripts hérités (fin de donjon, retour en ville) :
-- Completer était appelé en sortie de donjon pour marquer la mission du
-- tableau Rêverie accomplie. Le cœur actuel vérifie les preuves au tableau
-- (Verifier) ; on rejoue donc la vérification au signal de réussite.
function missions.Completer(zone, reussi)
  local m = missions.Actuelle()
  if m ~= nil and m.Etat == 'en_cours' and m.Donjon == zone and reussi then
    if core.Verifier(BOARD) then
      m.AvisRetour = true
      return true
    end
  end
  return false
end

-- Annonce héritée de retour en ville (scripts ville) : nouveautés
-- débloquées et mission accomplie, une seule fois. La récompense reste
-- remise uniquement au tableau (Reclamer).
function missions.NotifierRetour()
  local d = SV.Destiny
  if d.AvisOuvertureFosse then
    UI:ResetSpeaker(false)
    UI:WaitShowDialogue('La Fosse Cascade est désormais ouverte à l’exploration libre depuis la sortie est de Réverie !')
    d.AvisOuvertureFosse = nil
  end
  local m = missions.Actuelle()
  if m ~= nil and m.Etat == 'reussie' and m.AvisRetour then
    UI:ResetSpeaker(false)
    UI:WaitShowDialogue('Mission accomplie ! Votre récompense vous attend au tableau des missions de Réverie.')
    m.AvisRetour = nil
  end
end
function missions.Points() return core.Points() end
function missions.Rang() return core.Rang() end

-- Zone de l'offre du jour (hérité) : déblocages + parité du jour. Conservé
-- pour les scripts/tests hérités ; le cœur tire les donjons des offres
-- générées (Accepter(slot)).
function missions.ZoneOffre()
  local d = SV.Destiny or {}
  local bois = GAME:DungeonUnlocked('lost_wood')
  local grotte = (d.AlerteShinx == 'termine' or d.GrotteVerdoyanteBossVaincu == true)
    and GAME:DungeonUnlocked('grotte_verdoyante')
  if bois and grotte then
    return (core.Jour() % 2 == 1) and 'grotte_verdoyante' or 'lost_wood'
  elseif grotte then
    return 'grotte_verdoyante'
  elseif bois then
    return 'lost_wood'
  end
  return nil
end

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
