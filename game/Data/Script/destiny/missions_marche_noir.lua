-- Tableau du Marche Noir (facade) : menus et dialogues autour du systeme
-- quotidien partage (missions_quotidiennes.lua). Chaque jour, 3 offres
-- nouvelles : capture, vol, prime noire et contrat anonyme — dont
-- certains contrats sont des pieges (recompense maudite).
-- API conservee de l'ancien systeme (migration des missions en cours
-- assuree dans le module partage).
local missions = {}
local core = require 'destiny.missions_quotidiennes'
local BOARD = 'marche_noir'

function missions.Jour() return core.Jour() end
function missions.OffreDuJour() return core.Offres(BOARD)[1] end
function missions.Actuelle() return core.Active(BOARD) end
function missions.OffreDisponible() return core.Active(BOARD) == nil end
function missions.Accepter(slot) return core.Accepter(BOARD, slot or 0) end
function missions.Verifier() return core.Verifier(BOARD) end
function missions.Reclamer() return core.Reclamer(BOARD) end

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
  if ev.Piege then
    partenaire_dit({
      '(voix basse) C\'etait un piege ! Le client anonyme a disparu...',
      'Et ce ' .. tostring(ev.CadeauMaudit or 'cadeau') ..
        ' est maudit. Au Marche Noir, les contrats trop beaux se paient comptant.',
    })
  elseif ev.Type == 'contrat' then
    partenaire_dit({
      'Contrat anonyme rempli, et paye en entier. Etonnant, pour le Marche Noir.',
    })
  end
end

function missions.EtudierTableau()
  require('destiny.interface_tableau').Ouvrir(BOARD)
  jouer_evenement()
end

function missions.LireRegles()
  UI:WaitShowDialogue('Tableau du Marche Noir — jour ' ..
    tostring(core.Jour() + 1) .. '\nTrois offres neuves chaque jour : capture, vol, prime noire, contrat anonyme.')
  UI:WaitShowDialogue('La recompense se reclame ici meme, en Black Tickets. Une mission a la fois, elles ne periment pas.')
  UI:WaitShowDialogue('Prime noire : le compteur de combat se remplit en donjon (experience rapportee), ou recrute la cible.\nContrat anonyme : deux preuves demandees... et certains jours, c\'est un piege. A toi de flairer les clients trop genereux.')
end

function missions.OuvrirTableau()
  UI:ResetSpeaker()
  UI:BeginChoiceMenu('Que souhaitez-vous consulter ?', {'Missions', 'Regles du marche noir', 'Fermer'}, 1, 3)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == 1 then missions.EtudierTableau()
  elseif choix == 2 then missions.LireRegles() end
end

return missions
