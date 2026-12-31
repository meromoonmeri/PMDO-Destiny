-- Missions du tableau du Marche Noir : capture et vol.
-- Modele des missions de Reverie (missions_reverie.lua), applique a ce tableau :
-- une mission par jour (capture un jour, vol le lendemain), fiche au
-- tableau, recompense seulement reclamee au tableau. Ici la recompense
-- est en Black Tickets, la monnaie des services du Marche Noir.
-- Preuves verifiees au retour au tableau, par comparaison avec l'instantane
-- pris a l'acceptation :
--  - capture : un nouveau membre de l'espece cible dans l'equipe ou
--    l'assemblee (recrutement en donjon) ;
--  - vol : l'objet cible en plus dans le sac (derobe / trouve en donjon,
--    rapporte au tableau).
local missions = {}
local monnaie = require 'destiny.black_ticket'

local RECOMPENSE_CAPTURE = 12
local RECOMPENSE_VOL = 8

local CIBLES_CAPTURE = {
  {id = 'pidgey', nom = 'Roucool'}, {id = 'rattata', nom = 'Rattata'},
  {id = 'caterpie', nom = 'Chenipan'}, {id = 'weedle', nom = 'Aspicot'},
  {id = 'spearow', nom = 'Piafabec'}, {id = 'ekans', nom = 'Ekans'},
  {id = 'sandshrew', nom = 'Sabelette'}, {id = 'zubat', nom = 'Nosferapti'},
  {id = 'geodude', nom = 'Racaillou'}, {id = 'machop', nom = 'Machoc'},
  {id = 'bellsprout', nom = 'Chetiflor'}, {id = 'koffing', nom = 'Smogo'},
  {id = 'rhyhorn', nom = 'Rhinocorne'}, {id = 'staryu', nom = 'Stari'},
  {id = 'magikarp', nom = 'Magicarpe'}, {id = 'eevee', nom = 'Evoli'},
}
local CIBLES_VOL = {
  {id = 'orb_escape', nom = 'Orbe Evasion'},
  {id = 'orb_luminous', nom = 'Orbe Lumineuse'},
  {id = 'gummi_red', nom = 'Gummi Rouge'},
  {id = 'gummi_blue', nom = 'Gummi Bleu'},
  {id = 'seed_reviver', nom = 'Graine Revivante'},
  {id = 'medicine_potion', nom = 'Potion'},
  {id = 'berry_leppa', nom = 'Baie Leppa'},
  {id = 'orb_scanner', nom = 'Orbe Scanner'},
}

local function destiny()
  SV.Destiny = SV.Destiny or {}
  return SV.Destiny
end

function missions.Jour()
  return math.max(0, math.floor(tonumber(destiny().JourneeVille) or 0))
end

function missions.OffreDuJour()
  local jour = missions.Jour()
  if jour % 2 == 0 then
    local cible = CIBLES_CAPTURE[(jour * 37 + 11) % #CIBLES_CAPTURE + 1]
    return {Type = 'capture', Cible = cible.id, NomCible = cible.nom, Recompense = RECOMPENSE_CAPTURE}
  end
  local cible = CIBLES_VOL[(jour * 53 + 7) % #CIBLES_VOL + 1]
  return {Type = 'vol', Cible = cible.id, NomCible = cible.nom, Recompense = RECOMPENSE_VOL}
end

function missions.Actuelle()
  local m = destiny().MissionMarcheNoir
  if type(m) == 'table'
    and (m.Type == 'capture' or m.Type == 'vol')
    and type(m.Cible) == 'string'
    and (m.Etat == 'en_cours' or m.Etat == 'reussie') then
    return m
  end
  return nil
end

function missions.OffreDisponible()
  return missions.Actuelle() == nil
    and destiny().DernierJourMissionMarcheNoir ~= missions.Jour()
end

local function espece_de(ch)
  if ch == nil then return nil end
  local ok, esp = pcall(function() return ch.CurrentForm.Species end)
  if ok and esp ~= nil then return tostring(esp) end
  ok, esp = pcall(function() return ch.Data.BaseForm.Species end)
  if ok and esp ~= nil then return tostring(esp) end
  ok, esp = pcall(function() return ch.BaseForm.Species end)
  if ok and esp ~= nil then return tostring(esp) end
  ok, esp = pcall(function() return ch.Species end)
  if ok and esp ~= nil then return tostring(esp) end
  return nil
end

local function instantane_equipes()
  local comptes = {}
  local function ajouter(liste)
    local ok, n = pcall(function() return liste.Count end)
    if not ok or n == nil then return end
    for i = 0, n - 1 do
      local ok2, ch = pcall(function() return liste[i] end)
      if ok2 then
        local esp = espece_de(ch)
        if esp ~= nil then comptes[esp] = (comptes[esp] or 0) + 1 end
      end
    end
  end
  pcall(function() ajouter(_DATA.Save.ActiveTeam.Players) end)
  pcall(function() ajouter(_DATA.Save.ActiveTeam.Assembly) end)
  return comptes
end

local function instantane_sac()
  local comptes = {}
  for i = 0, GAME:GetPlayerBagCount() - 1 do
    local item = GAME:GetPlayerBagItem(i)
    if item ~= nil then
      comptes[item.ID] = (comptes[item.ID] or 0) + (item.Amount or 0)
    end
  end
  return comptes
end

function missions.Accepter()
  if not missions.OffreDisponible() then return false end
  local offre = missions.OffreDuJour()
  local jour = missions.Jour()
  destiny().MissionMarcheNoir = {
    Type = offre.Type, Cible = offre.Cible, NomCible = offre.NomCible,
    Recompense = offre.Recompense, Etat = 'en_cours', Jour = jour,
    Depart = offre.Type == 'capture' and instantane_equipes() or instantane_sac(),
  }
  destiny().DernierJourMissionMarcheNoir = jour
  return true
end

-- La preuve se verifie au tableau, jamais ailleurs : comparer l'equipe /
-- le sac actuels a l'instantane d'acceptation.
function missions.Verifier()
  local m = missions.Actuelle()
  if m == nil then return false end
  if m.Etat == 'reussie' then return true end
  local maintenant = m.Type == 'capture' and instantane_equipes() or instantane_sac()
  local avant = (m.Depart or {})[m.Cible] or 0
  if (maintenant[m.Cible] or 0) > avant then
    m.Etat = 'reussie'
  end
  return m.Etat == 'reussie'
end

function missions.Reclamer()
  if not missions.Verifier() then return false end
  local m = missions.Actuelle()
  -- Sac plein : la mission reste 'reussie' et reclamable plus tard.
  if not monnaie.Recevoir(m.Recompense) then return false end
  destiny().MissionMarcheNoir = nil
  return true
end

function missions.EtudierTableau()
  missions.Verifier()
  require('destiny.interface_tableau_marche_noir').Ouvrir(missions)
end

function missions.LireRegles()
  UI:WaitShowDialogue('Tableau du Marche Noir — jour ' .. tostring(missions.Jour() + 1) .. '\nUn jour sur deux : capture, puis vol. Une mission a la fois.')
  UI:WaitShowDialogue('La recompense se reclame ici meme, en Black Tickets. Elle paie les comptoirs et les caisses de Mimiqui.')
  UI:WaitShowDialogue('Capture : recrute l’espece demande en donjon, puis reviens montrer ton equipe.\nVol : rapporte l’objet demande, derobe en donjon.')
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
