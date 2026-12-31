-- Missions quotidiennes des tableaux de Reverie Town (officiel) et du
-- Marche Noir : memes tableaux qu'avant, mais chaque jour de NOUVELLES
-- offres sont affichees (3 par tableau), generees de facon deterministe
-- a partir du jour en ville. Types de missions inspires des postes
-- d'Explorers of Sky (Skytemple) :
--   Reverie (officiel) : sauvetage, livraison, prime, exploration,
--     mission speciale (composition de 2 objectifs).
--   Marche Noir (BT) : capture, vol, prime noire, contrat anonyme...
--     dont certains sont des PIEGES (recompense maudite, determinee
--     a l'avance par le jour : jamais au hasard au moment du claim).
-- Les missions officielles de Reverie rapportent des POINTS
-- D'EXPLORATEUR et font monter le RANG (badge), comme dans EoS.
-- Preuves verifiees au tableau par instantanes (equipe / sac /
-- experience de combat / etage max atteint en donjon via service),
-- jamais ailleurs. Une mission active a la fois par tableau.
local M = {}

local monnaie = require 'destiny.black_ticket'

-- ---------------------------------------------------------------- patrons
local function destiny()
  SV.Destiny = SV.Destiny or {}
  return SV.Destiny
end

function M.Jour()
  return math.max(0, math.floor(tonumber(destiny().JourneeVille) or 0))
end

-- Hash deterministe (petits multiplicateurs : exacts en double Lua).
local function h1(jour, graine, slot)
  return (jour * 73856093 + graine * 19349663 + slot * 83492791) % 1000003
end
local function h2(jour, graine, slot)
  return (jour * 472882049 + graine * 2654435761 + slot * 1234567) % 999983
end

local POINTS_DIFF = {E = 10, D = 15, C = 25, B = 40, A = 70, S = 120}
local LETTRES = {'E', 'D', 'C', 'B', 'A', 'S'}
local SEUIL_EXP = {E = 150, D = 250, C = 400, B = 650, A = 1000, S = 1500}

local ESPECES = {
  {id = 'pidgey', nom = 'Roucool'}, {id = 'rattata', nom = 'Rattata'},
  {id = 'caterpie', nom = 'Chenipan'}, {id = 'weedle', nom = 'Aspicot'},
  {id = 'spearow', nom = 'Piafabec'}, {id = 'ekans', nom = 'Ekans'},
  {id = 'sandshrew', nom = 'Sabelette'}, {id = 'zubat', nom = 'Nosferapti'},
  {id = 'geodude', nom = 'Racaillou'}, {id = 'machop', nom = 'Machoc'},
  {id = 'bellsprout', nom = 'Chetiflor'}, {id = 'koffing', nom = 'Smogo'},
  {id = 'rhyhorn', nom = 'Rhinocorne'}, {id = 'staryu', nom = 'Stari'},
  {id = 'magikarp', nom = 'Magicarpe'}, {id = 'eevee', nom = 'Evoli'},
  {id = 'gastly', nom = 'Fantominus'}, {id = 'duskull', nom = 'Skelenox'},
  {id = 'shuppet', nom = 'Ponchirac'}, {id = 'poochyena', nom = 'Medhyena'},
  {id = 'zigzagoon', nom = 'Zigzaton'}, {id = 'lotad', nom = 'Grainipiot'},
  {id = 'seedot', nom = 'Glainswint'}, {id = 'surskit', nom = 'Arakdo'},
  {id = 'corphish', nom = 'Ecrapince'}, {id = 'carvanha', nom = 'Carvanha'},
  {id = 'aron', nom = 'Galekid'}, {id = 'ralts', nom = 'Tarsal'},
  {id = 'wurmple', nom = 'Chenipotte'}, {id = 'nincada', nom = 'Ningale'},
}
local OBJETS = {
  {id = 'orb_escape', nom = 'Orbe Evasion'},
  {id = 'orb_luminous', nom = 'Orbe Lumineuse'},
  {id = 'orb_scanner', nom = 'Orbe Scanner'},
  {id = 'orb_totter', nom = 'Orbe Vertige'},
  {id = 'seed_reviver', nom = 'Graine Revivante'},
  {id = 'gummi_red', nom = 'Gummi Rouge'},
  {id = 'gummi_blue', nom = 'Gummi Bleu'},
  {id = 'berry_leppa', nom = 'Baie Leppa'},
  {id = 'medicine_potion', nom = 'Potion'},
  {id = 'medicine_full_heal', nom = 'Remede total'},
}
local NOM_OBJET = {}
for _, o in ipairs(OBJETS) do NOM_OBJET[o.id] = o.nom end

local CLIENTS = {
  'Mamie Rosee', 'Pepe Barnabe', 'Lina la cueilleuse',
  'Capitaine Brume', 'Petit Milo', 'Soeur Aurore', 'Vieux Tafin',
  'Nina l\'herboriste',
}
local DONJONS = {
  {id = 'lost_wood', nom = 'Bois Perdu', etages = 7},
  {id = 'falaises', nom = 'Falaises du Nord', etages = 9},
  {id = 'grotte_cascade', nom = 'Grotte de la Cascade', etages = 5},
}

-- Rangs d'explorateur (seuils adaptes a Destiny, badges EoS inspirent).
local RANGS = {
  {nom = 'Normal', seuil = 0},
  {nom = 'Bronze', seuil = 100, recompense = {'berry_leppa', 2}},
  {nom = 'Argent', seuil = 300, recompense = {'gummi_blue', 2}},
  {nom = 'Or', seuil = 700, recompense = {'orb_scanner', 1}},
  {nom = 'Diamant', seuil = 1300, recompense = {'seed_reviver', 1}},
  {nom = 'Super', seuil = 2100, recompense = {'medicine_full_heal', 1}},
  {nom = 'Ultra', seuil = 3200, recompense = {'orb_escape', 1}},
  {nom = 'Hyper', seuil = 4600, recompense = {'tm_thief', 1}},
  {nom = 'Master', seuil = 6500, recompense = {'seed_reviver', 2}},
  {nom = 'Grand Maitre', seuil = 9000, recompense = {'orb_luminous', 2}},
}
M.RANGS = RANGS

function M.Points()
  return math.floor(tonumber(destiny().PointsExplorateur) or 0)
end

function M.RangIndex(points)
  local pts = points or M.Points()
  local idx = 1
  for i, r in ipairs(RANGS) do
    if pts >= r.seuil then idx = i end
  end
  return idx
end

function M.Rang()
  return RANGS[M.RangIndex()]
end

function M.ProchainRang()
  local idx = M.RangIndex()
  if idx >= #RANGS then return nil end
  return RANGS[idx + 1]
end

-- Pose par l'interface quand une mission officielle reussie doit etre
-- remise au comptoir de la guilde (cinematique), jamais payee au tableau.
M.demande_remise = nil

-- ------------------------------------------------------------ tableaux
M.TABLEAUX = {
  reverie = {
    id = 'reverie', cle = 'Reverie',
    titre = 'Tableau officiel de Reverie',
    monnaie = 'poke', points = true, graine = 101, remise = 'guilde',
    types = {'sauvetage', 'livraison', 'prime', 'exploration', 'speciale'},
  },
  marche_noir = {
    id = 'marche_noir', cle = 'MarcheNoir',
    titre = 'Tableau du Marche Noir',
    monnaie = 'bt', points = false, graine = 707,
    types = {'capture', 'vol', 'prime_noire', 'contrat'},
  },
  primes_guilde = {
    id = 'primes_guilde', cle = 'PrimesGuilde',
    titre = 'Tableau des primes',
    monnaie = 'poke', points = true, graine = 555, remise = 'guilde',
    types = {'prime', 'arrestation'},
  },
}

local TITRES = {
  sauvetage = 'Sauvetage', livraison = 'Livraison', prime = 'Prime',
  exploration = 'Exploration', speciale = 'Mission speciale',
  capture = 'Capture', vol = 'Vol recuperation',
  prime_noire = 'Prime noire', contrat = 'Contrat anonyme',
  arrestation = 'Arrestation',
}
M.Titres = TITRES

local function prendre(liste, h)
  return liste[h % #liste + 1]
end

local function donjon_de(h)
  return DONJONS[h % #DONJONS + 1]
end

local function offre(jour, tab, slot)
  local a, b = h1(jour, tab.graine, slot), h2(jour, tab.graine * 3 + 1, slot)
  local typ = tab.types[a % #tab.types + 1]
  -- Le 3e emplacement met en valeur la mission du jour : donjon ou prime.
  if slot == 2 then
    if tab.id == 'reverie' then typ = (b % 2 == 0) and 'exploration' or 'prime'
    elseif tab.id == 'primes_guilde' then typ = (b % 2 == 0) and 'arrestation' or 'prime'
    else typ = (b % 2 == 0) and 'prime_noire' or 'contrat' end
  end
  local lettre = LETTRES[(b % 3) + slot + 1]
  local idx = (b % 3) + slot + 1
  if idx > #LETTRES then idx = #LETTRES end
  lettre = LETTRES[idx]
  local o = {
    Slot = slot, Type = typ, Titre = TITRES[typ],
    Difficulte = lettre, Points = tab.points and POINTS_DIFF[lettre] or 0,
    Jour = jour, Tableau = tab.id,
  }
  local dj = donjon_de(b)
  o.Donjon = dj.id; o.NomDonjon = dj.nom
  if typ == 'sauvetage' or typ == 'capture' then
    local c = prendre(ESPECES, a)
    o.Cible, o.NomCible = c.id, c.nom
    o.Poke = 150 + idx * 60 + (a % 90)
    o.BT = math.floor(10 * (1 + idx * 0.4) + 0.5)
  elseif typ == 'livraison' or typ == 'vol' then
    local c = prendre(OBJETS, a)
    o.Cible, o.NomCible = c.id, c.nom
    local cl = CLIENTS[b % #CLIENTS + 1]
    o.Client = cl
    o.Poke = 120 + idx * 50 + (a % 80)
    o.BT = math.floor(7 * (1 + idx * 0.4) + 0.5)
  elseif typ == 'arrestation' then
    local c = prendre(ESPECES, a * 13 + 7)
    o.Cible, o.NomCible = c.id, c.nom
    o.SeuilExp = 1500
    o.Poke = 900 + idx * 150 + (a % 120)
  elseif typ == 'prime' or typ == 'prime_noire' then
    local c = prendre(ESPECES, a * 7 + 3)
    o.Cible, o.NomCible = c.id, c.nom
    o.Surnom = c.nom .. ' le redoute' -- affiche en extra, jamais en preuve
    o.SeuilExp = SEUIL_EXP[lettre]
    o.Poke = 300 + idx * 110 + (a % 120)
    o.BT = math.floor(18 * (1 + idx * 0.45) + 0.5)
  elseif typ == 'exploration' then
    local etage = 2 + (a % math.max(1, dj.etages - 1))
    if etage > dj.etages then etage = dj.etages end
    o.Etage = etage
    o.SeuilExp = math.floor(SEUIL_EXP[lettre] * 1.5)
    o.Poke = 250 + idx * 90 + (a % 100)
  elseif typ == 'speciale' or typ == 'contrat' then
    local c1, c2 = prendre(ESPECES, a), prendre(OBJETS, b)
    o.Cible, o.NomCible = c1.id, c1.nom
    o.Cible2, o.NomCible2 = c2.id, c2.nom
    o.Client = CLIENTS[(a + b) % #CLIENTS + 1]
    o.Poke = 450 + idx * 130 + (a % 150)
    o.BT = 40
    -- Piege du Marche Noir : decide a l'avance (jour + emplacement),
    -- imprime dans la mission ; deux contrats le meme jour peuvent
    -- differer (l'un honnete, l'autre piege).
    if typ == 'contrat' then o.Piege = ((jour + slot) % 2 == 0) end
  end
  if o.Client == nil then o.Client = CLIENTS[(a + b) % #CLIENTS + 1] end
  o.ClientEspece = prendre(ESPECES, b * 11 + 5).id
  -- Bonus objet, Reverie seulement, deterministe (environ 1 fois sur 3).
  if tab.id == 'reverie' and a % 3 == 0 then
    local bonus = prendre(OBJETS, a * 5 + 1)
    o.ItemBonus = {id = bonus.id, nom = bonus.nom, montant = 1 + (idx > 4 and 1 or 0)}
  end
  return o
end

function M.Offres(board_id)
  local tab = M.TABLEAUX[board_id]
  local jour = M.Jour()
  local res = {}
  for slot = 0, 2 do res[#res + 1] = offre(jour, tab, slot) end
  return res
end

-- ------------------------------------------------------------ etat
local function etat_tableau(board_id)
  local d = destiny()
  d.Missions = d.Missions or {}
  local cle = M.TABLEAUX[board_id].cle
  if type(d.Missions[cle]) ~= 'table' then d.Missions[cle] = {} end
  return d.Missions[cle]
end

-- Migration de l'ancien systeme du Marche Noir (1 mission capture/vol).
local function migrer_ancien()
  local d = destiny()
  if d.MissionsMigree then return end
  d.MissionsMigree = true
  local old = d.MissionMarcheNoir
  if type(old) ~= 'table' then return end
  local etat = etat_tableau('marche_noir')
  if etat.Active == nil and (old.Type == 'capture' or old.Type == 'vol') then
    etat.Active = {
      Type = old.Type, Titre = TITRES[old.Type],
      Cible = old.Cible, NomCible = old.NomCible,
      BT = tonumber(old.Recompense) or 8, Poke = 0, Points = 0,
      Difficulte = 'E', Slot = 0, Etat = old.Etat or 'en_cours',
      Jour = tonumber(old.Jour) or M.Jour(), Tableau = 'marche_noir',
      DepartEquipe = old.Type == 'capture' and (old.Depart or {}) or {},
      DepartSac = old.Type == 'vol' and (old.Depart or {}) or {},
      DepartExp = 0, DepartEtage = 0,
    }
  end
  d.MissionMarcheNoir = nil
end

function M.Active(board_id)
  migrer_ancien()
  local m = etat_tableau(board_id).Active
  if type(m) ~= 'table' or m.Cible == nil and m.Type ~= 'exploration' then
    return nil
  end
  if m.Etat ~= 'en_cours' and m.Etat ~= 'reussie' then return nil end
  return m
end

-- ------------------------------------------------------------ instantanes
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

local function pour_chaque_membre(fn)
  local function ajouter(liste)
    local ok, n = pcall(function() return liste.Count end)
    if not ok or n == nil then return end
    for i = 0, n - 1 do
      local ok2, ch = pcall(function() return liste[i] end)
      if ok2 and ch ~= nil then fn(ch) end
    end
  end
  pcall(function() ajouter(_DATA.Save.ActiveTeam.Players) end)
  pcall(function() ajouter(_DATA.Save.ActiveTeam.Assembly) end)
end

local function instantane_equipes()
  local comptes = {}
  pour_chaque_membre(function(ch)
    local esp = espece_de(ch)
    if esp ~= nil then comptes[esp] = (comptes[esp] or 0) + 1 end
  end)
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

-- Compteur de combat des primes : experience totale de l'equipe
-- (niveau pondere + experience), mesuree en differentiel depuis
-- l'acceptation. Un recrutement de la cible vaut preuve directe.
local function champ_nombre(ch, nom)
  local ok, v = pcall(function() return ch[nom] end)
  if ok and type(v) == 'number' then return v end
  ok, v = pcall(function() return ch.CurrentForm[nom] end)
  if ok and type(v) == 'number' then return v end
  ok, v = pcall(function() return ch.Data[nom] end)
  if ok and type(v) == 'number' then return v end
  return 0
end

local function instantane_exp()
  local total = 0
  pour_chaque_membre(function(ch)
    total = total + champ_nombre(ch, 'Level') * 100000 + champ_nombre(ch, 'Exp')
  end)
  return total
end

local function etages_max(zone)
  local d = destiny()
  if type(d.EtagesMax) ~= 'table' then return 0 end
  return tonumber(d.EtagesMax[zone]) or 0
end

local function pris_instantanes(o)
  o.DepartEquipe = instantane_equipes()
  o.DepartSac = instantane_sac()
  o.DepartExp = instantane_exp()
  o.DepartEtage = o.Donjon and etages_max(o.Donjon) or 0
end

-- ------------------------------------------------------------ cycle de vie
function M.Accepter(board_id, slot)
  slot = math.max(0, math.min(2, math.floor(tonumber(slot) or 0)))
  if M.Active(board_id) ~= nil then return false end
  local tab = M.TABLEAUX[board_id]
  local o = offre(M.Jour(), tab, slot)
  o.Etat = 'en_cours'
  pris_instantanes(o)
  etat_tableau(board_id).Active = o
  return true
end

local function a_gagne_equipe(m, cible)
  if cible == nil then return false end
  local maintenant = instantane_equipes()
  return (maintenant[cible] or 0) > ((m.DepartEquipe or {})[cible] or 0)
end

local function a_gagne_sac(m, cible)
  if cible == nil then return false end
  local maintenant = instantane_sac()
  return (maintenant[cible] or 0) > ((m.DepartSac or {})[cible] or 0)
end

local function preuve_prime(m)
  if a_gagne_equipe(m, m.Cible) then return true end
  local gain = instantane_exp() - (m.DepartExp or 0)
  return gain >= (m.SeuilExp or 150)
end

local function preuve_exploration(m)
  local actuel = etages_max(m.Donjon)
  if actuel > (m.DepartEtage or 0) and actuel >= (m.Etage or 99) then
    return true
  end
  local gain = instantane_exp() - (m.DepartExp or 0)
  return gain >= (m.SeuilExp or 225)
end

function M.Verifier(board_id)
  local m = M.Active(board_id)
  if m == nil then return false end
  if m.Etat == 'reussie' then return true end
  local ok = false
  local t = m.Type
  if t == 'capture' or t == 'sauvetage' then
    ok = a_gagne_equipe(m, m.Cible)
  elseif t == 'vol' or t == 'livraison' then
    ok = a_gagne_sac(m, m.Cible)
  elseif t == 'prime' or t == 'prime_noire' or t == 'arrestation' then
    ok = preuve_prime(m)
  elseif t == 'exploration' then
    ok = preuve_exploration(m)
  elseif t == 'speciale' or t == 'contrat' then
    ok = a_gagne_equipe(m, m.Cible) and a_gagne_sac(m, m.Cible2)
  end
  if ok then m.Etat = 'reussie' end
  return ok
end

local function donner_objet(id, montant, maudit)
  montant = montant or 1
  local ok = pcall(function() GAME:GivePlayerItem(id, montant, maudit == true) end)
  if ok then return true end
  -- Repli securise : la valeur part en pokedollars.
  pcall(function() GAME:AddToPlayerMoney(100 * montant) end)
  return false
end

function M.Reclamer(board_id)
  if not M.Verifier(board_id) then return false end
  local tab = M.TABLEAUX[board_id]
  local m = M.Active(board_id)
  local evenement = {
    Type = m.Type, Points = m.Points or 0, Piege = m.Piege == true,
    Jour = m.Jour,
  }
  if tab.monnaie == 'bt' then
    local montant = m.BT or 8
    if evenement.Piege then
      -- Le contrat etait un piege : presque rien, et un cadeau maudit.
      montant = 5
      evenement.CadeauMaudit = NOM_OBJET['gummi_red'] or 'Gummi Rouge'
    end
    if not monnaie.Recevoir(montant) then return false end -- sac plein : gardee 'reussie'
    evenement.BT = montant
    if evenement.Piege then donner_objet('gummi_red', 1, true) end
  else
    local poke = m.Poke or 0
    pcall(function() GAME:AddToPlayerMoney(poke) end)
    evenement.Poke = poke
    if m.ItemBonus then
      donner_objet(m.ItemBonus.id, m.ItemBonus.montant, false)
      evenement.ItemBonus = m.ItemBonus.nom
    end
    if (m.Points or 0) > 0 then
      local avant = M.RangIndex()
      local d = destiny()
      d.PointsExplorateur = M.Points() + m.Points
      d.MissionsTerminees = (tonumber(d.MissionsTerminees) or 0) + 1
      local apres = M.RangIndex()
      if apres > avant then
        evenement.RangUp = RANGS[apres].nom
        local rec = RANGS[apres].recompense
        if rec then
          donner_objet(rec[1], rec[2], false)
          evenement.RecompenseRang = NOM_OBJET[rec[1]] or rec[1]
        end
      end
    end
  end
  etat_tableau(board_id).Active = nil
  M.dernier_evenement = evenement
  return true
end

-- ------------------------------------------------------------ textes
function M.Lignes(m)
  local t = m.Type
  if t == 'capture' then
    return 'Mission : capture', 'Objectif : capturer un ' .. m.NomCible,
      'Preuve : un nouvel allie dans l\'equipe'
  elseif t == 'sauvetage' then
    return 'Mission : sauvetage', 'Objectif : retrouver un ' .. m.NomCible ..
      ' en donjon (' .. m.NomDonjon .. ')',
      'Preuve : il se joint a l\'equipe ou l\'assemblee'
  elseif t == 'vol' then
    return 'Mission : vol', 'Objectif : rapporter un ' .. m.NomCible,
      'Preuve : l\'objet, derobe en donjon, dans le sac'
  elseif t == 'livraison' then
    return 'Mission : livraison', 'Objectif : retrouver un ' .. m.NomCible ..
      ' pour ' .. (m.Client or 'un client'),
      'Preuve : l\'objet en poche, rapporte au tableau'
  elseif t == 'arrestation' then
    return 'Mission : arrestation', 'Objectif : arreter un ' .. m.NomCible ..
      ' en donjon (' .. m.NomDonjon .. ')',
      'Preuve : compteur de combat au maximum, ou cible recrutee'
  elseif t == 'prime' or t == 'prime_noire' then
    return 'Mission : prime', 'Objectif : vaincre un ' .. m.NomCible ..
      ' en donjon (' .. m.NomDonjon .. ')',
      'Preuve : compteur de combat rempli, ou cible recrutee'
  elseif t == 'exploration' then
    return 'Mission : exploration', 'Objectif : atteindre l\'etage ' ..
      tostring(m.Etage) .. ' du donjon ' .. m.NomDonjon,
      'Preuve : l\'etage atteint journalise en donjon'
  elseif t == 'speciale' then
    return 'Mission speciale', 'Objectif : recruter un ' .. m.NomCible ..
      ' ET rapporter un ' .. m.NomCible2,
      'Preuve : les deux changements constates au tableau'
  elseif t == 'contrat' then
    return 'Contrat anonyme', 'Objectif : recruter un ' .. m.NomCible ..
      ' ET rapporter un ' .. m.NomCible2,
      'Preuve : les deux changements constates au tableau'
  end
  return 'Mission', 'Objectif : ?', 'Preuve : a verifier au tableau'
end


-- ------------------------------------------------------------ affichage EoS
-- Titre court d'une annonce (style "Deliver Decoy Orb.").
function M.TitreCourt(m)
  local t = m.Type
  if t == 'sauvetage' then return 'Retrouver un ' .. m.NomCible .. '.'
  elseif t == 'capture' then return 'Capturer un ' .. m.NomCible .. '.'
  elseif t == 'livraison' then return 'Rapporter : ' .. m.NomCible .. '.'
  elseif t == 'vol' then return 'Derober : ' .. m.NomCible .. '.'
  elseif t == 'arrestation' then
    return 'Arrêter un ' .. m.NomCible .. ' !'
  elseif t == 'prime' or t == 'prime_noire' then
    return 'Vaincre un ' .. m.NomCible .. ' !'
  elseif t == 'exploration' then
    return 'B' .. tostring(m.Etage) .. 'F : ' .. m.NomDonjon .. '.'
  elseif t == 'speciale' then return 'Double demande de ' .. (m.Client or 'un client') .. '.'
  elseif t == 'contrat' then return 'Contrat anonyme.'
  end
  return m.Titre or 'Mission'
end

-- Petite phrase du client, comme le "Job Summary" d'Explorers of Sky.
function M.Resume(m)
  local t = m.Type
  if t == 'livraison' then
    return {"Je cherche un " .. m.NomCible .. "...",
      "Quelqu'un peut-il l'apporter ?"}
  elseif t == 'sauvetage' then
    return {"Un " .. m.NomCible .. " est perdu en donjon...",
      "Il faut le retrouver, vite !"}
  elseif t == 'arrestation' then
    return {"Cet individu est recherché par la guilde...",
      "Vif de préférence."}
  elseif t == 'prime' or t == 'prime_noire' then
    return {"Ce " .. m.NomCible .. " terrorise le donjon...",
      "Qui s'en charge ?"}
  elseif t == 'exploration' then
    return {"L'étage " .. tostring(m.Etage) .. " n'a jamais été atteint...",
      "Il faut voir là-haut."}
  elseif t == 'capture' then
    return {"Je rêve d'un " .. m.NomCible .. " en équipe...",
      "Qui peut m'en capturer un ?"}
  elseif t == 'vol' then
    return {"Il me faut un " .. m.NomCible .. "...",
      "En donjon, discrètement."}
  elseif t == 'speciale' or t == 'contrat' then
    return {"Deux choses me manquent...",
      "Un " .. m.NomCible .. " ET un " .. m.NomCible2 .. "."}
  end
  return {"Quelqu'un peut-il m'aider ?"}
end

-- Champs de la fiche "Resume de la mission" (ordre d'EoS), codes couleur :
-- 1 = cyan (noms/recompense, comme EoS), 2 = jaune-orange (lieu), 0 = blanc.
function M.Champs(board_id, m)
  local _, objectif = M.Lignes(m)
  local lieu = m.NomDonjon or 'En donjon'
  if m.Etage then lieu = lieu .. ' B' .. tostring(m.Etage) .. 'F' end
  local recompense
  if M.TABLEAUX[board_id].monnaie == 'bt' then
    recompense = tostring(m.BT or 0) .. ' Black Tickets'
    if m.Type == 'contrat' then recompense = recompense .. ' (annonces)' end
  else
    recompense = tostring(m.Poke or 0) .. ' PokeDollars'
    if m.ItemBonus then recompense = recompense .. ' + ' .. m.ItemBonus.nom end
  end
  local points = M.TABLEAUX[board_id].points and (m.Points or 0) or 0
  return {
    {lib = 'Client', val = m.Client or '?', coul = 1},
    {lib = 'Objectif', val = objectif, coul = 0},
    {lib = 'Lieu', val = lieu, coul = 2},
    {lib = 'Restrictions', val = 'Aucune', coul = 0},
    {lib = 'Difficulte', val = (m.Difficulte or 'E') .. ' (' .. tostring(points) .. ')', coul = 0},
    {lib = 'Recompense', val = recompense, coul = 1},
  }
end

return M
