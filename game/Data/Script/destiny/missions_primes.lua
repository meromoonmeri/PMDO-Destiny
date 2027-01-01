-- Tableau des primes de la guilde (facade) : le deuxieme tableau de la
-- salle des missions (modèle Outlaw Notice Board de la guilde de référence). Primes et
-- arrestations officielles : Pokedollars + points d'explorateur.
-- La remise se fait au comptoir (cinematique de la salle), jamais ici.
local missions = {}
local core = require 'destiny.missions_quotidiennes'
local BOARD = 'primes_guilde'

function missions.Jour() return core.Jour() end
function missions.OffresDuJour() return core.Offres(BOARD) end
function missions.Actuelle() return core.Active(BOARD) end
function missions.Accepter(slot) return core.Accepter(BOARD, slot or 0) end
function missions.Verifier() return core.Verifier(BOARD) end
function missions.Points() return core.Points() end
function missions.Rang() return core.Rang() end

function missions.LireRegles()
  UI:WaitShowDialogue('Tableau des primes de la guilde — jour ' ..
    tostring(core.Jour() + 1) .. '\nLes hors-la-loi recherches par la guilde, remises en Pokedollars et en points.')
  UI:WaitShowDialogue('Prime : vaincre la cible en donjon (compteur de combat) ou la recruter.\nArrestation : meme preuve, compteur au maximum — la plus grosse prime de la guilde.')
  UI:WaitShowDialogue('Quand une prime est reussie, rapporte-toi au comptoir de cette salle : le commanditaire et le fugitif seront presents pour la remise.')
end

function missions.OuvrirTableau()
  UI:ResetSpeaker()
  UI:BeginChoiceMenu('Badge ' .. core.Rang().nom .. ' - ' .. tostring(core.Points()) ..
    ' pts\nQue souhaitez-vous consulter ?', {'Missions', 'Regles des primes', 'Fermer'}, 1, 3)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == 1 then
    require('destiny.interface_tableau').Ouvrir(BOARD)
  elseif choix == 2 then missions.LireRegles() end
end

return missions
