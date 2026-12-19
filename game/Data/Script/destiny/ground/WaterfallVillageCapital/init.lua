-- Réverie Town : arrivée après les Bois Perdus et présentation des lieux existants.
-- La version town02 étendue contient ses habitants, objets et marqueurs ;
-- Kecleon et Kangourex sérialisés sont réutilisés, avec création en repli
-- uniquement si une ancienne sauvegarde/carte ne les fournit pas.
require 'origin.common'
require 'origin.menu.skill.SkillSelectMenu'
require 'origin.menu.team.AssemblySelectMenu'
local equipe_scene = require 'destiny.equipe_scene'
local cinematique = require 'destiny.cinematique'
local meteo_reverie = require 'destiny.meteo_reverie'
local missions_reverie = require 'destiny.missions_reverie'
local boutiques_kecleon = require 'destiny.boutiques_kecleon'
local recit_reverie = require 'destiny.reverie_recit'
local saynetes_reverie = require 'destiny.reverie_saynetes'
local itinerants = require 'destiny.reverie_itinerants'

local ville = {}
local ENTREE_X, ENTREE_Y = 800, 1320
local PLACE_X, PLACE_Y = 800, 1160

-- Habitants sérialisés dans la carte town02 étendue.  Leurs positions
-- initiales sont relevées à l'Init afin que chacun déambule autour de son
-- propre quartier sans traverser toute la ville.
local habitants_vivants = {
  'Kecleon', 'Kecleon_Violet', 'NewObject_3', 'NewObject_4', 'Kangourex',
  'NewObject_6', 'NewObject_7', 'NewObject_8', 'NewObject_9', 'NewObject_10',
  'NewObject_12', 'NewObject_13', 'NewObject_14', 'Doyen', 'Drifloon',
  'NewObject_16', 'NewObject_11', 'NewObject_18', 'NewObject_20',
  'NewObject_21', 'NewObject_15', 'NewObject_17', 'NewObject_22',
  'NewObject_23', 'NewObject_24',
  'Pijako_Livreur', 'Cradopaud_Pecheur', 'Roserade_Fleuriste',
  'Magneton_Garde', 'Babimanta_Enfant', 'Goinfrex_Voyageur',
  'Bellossom_Boutique', '', 'Nilo_Shinx',
}
local positions_habitants = {}
local vie_ville_activee = false
local horloge_ambiance, prochain_geste_ambiance, rotation_ambiance = 0, 132, 0
local reponse_ambiante
local function reinitialiser_ambiance()
  horloge_ambiance, prochain_geste_ambiance, rotation_ambiance = 0, 132, 0
  reponse_ambiante = nil
end

-- Services extérieurs : ils restent à leur comptoir ou devant leur bâtiment,
-- sans routine de déambulation, donc dans leur idle par défaut.
local marchands_fixes = {
  Kecleon = true,          -- boutique verte
  Kecleon_Violet = true,   -- boutique violette
  Kangourex = true,        -- réserve d'objets
  NewObject_3 = true,      -- Mordudor, banque
  NewObject_4 = true,      -- Alakazam, souvenirs de capacités
  NewObject_24 = true,     -- Forgelina, ouverture des boîtes
  Bellossom_Boutique = true, -- Joliflor, tente florale et gelées
}

-- Habitants en poste fixe (garde, pêcheur, dormeur, voisinage immédiat) :
-- ne quittent pas leur emplacement ni leur petit groupe.
local postes_fixes = {
  Roserade_Fleuriste = true, -- Rose sur la place, avec Margot/Nino/Marcel
  NewObject_18 = true,       -- Gaston (Ronflex) endormi sur sa place
  Magneton_Garde = true,     -- Volt en faction devant le pont sud
  Cradopaud_Pecheur = true,  -- Marius au bord de l'eau
  Goinfrex_Voyageur = true,  -- Moka devant le café Spinda avec Suzie/Capucine
  [''] = true,             -- Nuage, l'autre Baudrive de la carte publiée
  Nilo_Shinx = true,
}

-- Discussions réelles : dialogues partagés (Lombre/Ludicolo, Luxio/Luxray)
-- ou duos placés côte à côte qui se font face sans s'éloigner.
local paires_discussion = {
  {'NewObject_7', 'NewObject_8'},   -- Lombre et Ludicolo
  {'NewObject_10', 'NewObject_9'},  -- Luxio et Luxray
  {'Doyen', 'Drifloon'},            -- le Doyen et Baudrive
  {'NewObject_12', 'NewObject_15'}, -- Mackogneur et Écrémeuh sur la place
  {'NewObject_16', 'NewObject_14'}, -- Dracaufeu et Tyranocif à l'entrée
  {'NewObject_11', 'NewObject_20'}, -- Sillage (Carchacrok) et Atlas (Drattak)
  {'NewObject_21', 'NewObject_23'}, -- Suzie (Cupcanaille) et Capucine (Charmilly)
}
local partenaires_discussion = {}
for _, paire in ipairs(paires_discussion) do
  partenaires_discussion[paire[1]] = paire[2]
  partenaires_discussion[paire[2]] = paire[1]
end

local function est_fixe(nom)
  return marchands_fixes[nom] == true or postes_fixes[nom] == true or partenaires_discussion[nom] ~= nil
    or (positions_habitants[nom] ~= nil and positions_habitants[nom].ancre == true)
end

local function tourner_vers(acteur, cible)
  if acteur == nil or cible == nil or acteur == cible then return end
  if GROUND.CharTurnToCharAnimated ~= nil then
    pcall(function() GROUND:CharTurnToCharAnimated(acteur, cible, 4) end)
  elseif GROUND.CharTurnToChar ~= nil then
    pcall(function() GROUND:CharTurnToChar(acteur, cible) end)
  end
end

local function orienter_discussion(nom)
  local autre_nom = partenaires_discussion[nom]
  if autre_nom == nil then return end
  local acteur, autre = CH(nom), CH(autre_nom)
  if acteur == nil or autre == nil or acteur.EntEnabled == false or autre.EntEnabled == false then return end
  tourner_vers(acteur, autre)
  tourner_vers(autre, acteur)
end

local function restaurer_orientation(nom, acteur)
  acteur = acteur or CH(nom)
  if nom == nil or acteur == nil then return end
  if partenaires_discussion[nom] ~= nil then
    orienter_discussion(nom)
    return
  end
  if est_fixe(nom) then
    local depart = positions_habitants[nom]
    if depart ~= nil and depart.dir ~= nil then
      if GROUND.CharAnimateTurnTo ~= nil then
        pcall(function() GROUND:CharAnimateTurnTo(acteur, depart.dir, 4) end)
      else
        pcall(function() GROUND:EntTurn(acteur, depart.dir) end)
      end
    end
  end
end

local function figer_habitant(nom, acteur)
  acteur = acteur or CH(nom)
  if nom == nil or acteur == nil then return end
  pcall(function()
    AI:DisableCharacterAI(acteur)
    GROUND:CharEndAnim(acteur) -- idle par défaut, sans déplacement
  end)
  restaurer_orientation(nom, acteur)
end

-- Tout habitant abordé se tourne vers le joueur avant la première boîte.
-- Les marchands et les duos en discussion reprennent ensuite leur
-- orientation normale ; les promeneurs sont rendus à leur routine.
local function commencer_dialogue(personnage, activator)
  local joueur = CH('PLAYER') or activator
  tourner_vers(personnage, joueur)
  if personnage ~= nil then GROUND:CharSetAnim(personnage, 'Idle', true) end
end

local function terminer_dialogue(personnage, nom)
  if personnage ~= nil then GROUND:CharEndAnim(personnage) end
  restaurer_orientation(nom, personnage)
end

-- Jour de ville courant : la sieste au café Spinda fait passer au jour
-- suivant (même compteur que la rotation des étals Kecleon).
local function jour_actuel()
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.JourneeVille ~= nil then
    return SV.Destiny.JourneeVille
  end
  return 0
end

-- Choisit la variante de dialogue du jour parmi une liste de variantes.
local function repliques_du_jour(variantes)
  if variantes == nil or #variantes == 0 then return {} end
  return variantes[(jour_actuel() % #variantes) + 1]
end

-- La carte sérialise la plupart des habitants sous des noms d'entité
-- génériques (NewObject_*) : on leur donne leur vrai nom affiché en
-- dialogue, sans toucher à la carte.
local noms_habitants = {
  Kecleon = 'Zig', Kecleon_Violet = 'Zag',
  NewObject_3 = 'Écu', NewObject_4 = '', Kangourex = 'Mado',
  NewObject_6 = 'Céleste', NewObject_7 = 'Nino', NewObject_8 = 'Marcel',
  NewObject_9 = 'Lyra', NewObject_10 = 'Léo', NewObject_12 = 'Hector',
  Nilo_Shinx = 'Nilo',
  NewObject_13 = 'Azur', NewObject_14 = '', Doyen = 'Aurèle',
  Drifloon = 'Plume', NewObject_16 = '', NewObject_11 = 'Sillage',
  NewObject_18 = 'Gaston', NewObject_20 = 'Atlas', NewObject_21 = 'Suzie',
  NewObject_15 = 'Margot', NewObject_17 = 'Gustave', NewObject_22 = 'Ophélie',
  NewObject_23 = 'Capucine', NewObject_24 = 'Iris',
  Pijako_Livreur = 'Pip', Cradopaud_Pecheur = 'Marius',
  Roserade_Fleuriste = 'Rose', Magneton_Garde = 'Volt',
  Babimanta_Enfant = 'Ondine', Goinfrex_Voyageur = 'Moka',
  Bellossom_Boutique = 'Joliflor',
}

-- Une Baudrive de la carte publiée n’a pas d’identifiant d’entité. Lui
-- donner un prénom sans changer son identité technique ni ses événements.
local function nommer_baudrive_sans_identifiant(map)
  if map == nil or map.Entities == nil then return end
  for couche in luanet.each(map.Entities) do
    for acteur in luanet.each(couche.MapChars) do
      if acteur.EntName == '' and acteur.Data ~= nil and acteur.Data.BaseForm ~= nil
        and acteur.Data.BaseForm.Species == 'drifloon' then
        acteur.Data.Nickname = 'Nuage'
      end
    end
  end
end

local function nommer_habitants(map)
  for nom, prenom in pairs(noms_habitants) do
    local acteur = CH(nom)
    if acteur ~= nil and acteur.Data ~= nil then acteur.Data.Nickname = prenom end
  end
  local mere = CH('Luxray_Alerte')
  if mere ~= nil and mere.Data ~= nil then mere.Data.Nickname = 'Lyra' end
  nommer_baudrive_sans_identifiant(map)
end

local function habitant(nom, espece, genre, x, y)
  local acteur = CH(nom)
  if acteur == nil then
    local donnees = RogueEssence.Dungeon.CharData()
    donnees.BaseForm = RogueEssence.Dungeon.MonsterID(espece, 0, 'normal', genre)
    donnees.Nickname = nom
    donnees.Level = 5
    acteur = GROUND:CreateCharacterFromCharData(nom, RogueEssence.Dungeon.Character(donnees), x, y, Direction.Down)
  end
  AI:DisableCharacterAI(acteur)
  acteur:ReloadEvents()
  return acteur
end

local function partenaire_pour(hero)
  local partenaire = CH('Teammate1')
  if partenaire == nil and hero ~= nil and GAME:GetPlayerPartyCount() > 1 then
    partenaire = equipe_scene.Partenaire(hero.Position.X + 24, hero.Position.Y, Direction.Down)
  end
  return partenaire
end

-- Portes des bâtiments : la carte town02 ne sérialise aucune sortie, on
-- installe donc un objet invisible sur chaque seuil (coordonnées relevées
-- sur le rendu de la carte, à confirmer au runtime). Chaque porte mène à
-- l'intérieur correspondant et mémorise le point de retour devant la façade.
local portes_batiments = {
  {nom = 'PortePosteBekipan', titre = 'Poste Bekipan', x = 56, y = 464, largeur = 32, hauteur = 40, retour_x = 80, retour_y = 528, interieur = 'reverie_post_office', marqueur = 'entrance_south', contact_x = 56, contact_y = 504, contact_w = 32, contact_h = 8, partenaire_x = 56, partenaire_y = 528},
  {nom = 'PorteCitrouilleNordOuest', titre = 'Auberge', x = 400, y = 544, largeur = 48, hauteur = 48, retour_x = 432, retour_y = 616, interieur = 'reverie_inn', marqueur = 'Main_Entrance_Marker', contact_x = 400, contact_y = 592, contact_w = 48, contact_h = 8, partenaire_x = 408, partenaire_y = 616},
  {nom = 'PorteHutteNordEst', titre = 'Hutte du nord-est', x = 1048, y = 592, largeur = 32, hauteur = 56, retour_x = 1064, retour_y = 680, interieur = 'reverie_water_home', marqueur = 'Main_Entrance_Marker', contact_x = 1048, contact_y = 648, contact_w = 32, contact_h = 8, partenaire_x = 1040, partenaire_y = 680},
  {nom = 'PorteDojoKingambit', titre = 'Dojo Kingambit', x = 1440, y = 344, largeur = 48, hauteur = 48, retour_x = 1460, retour_y = 416, interieur = 'dojo_kingambit', marqueur = 'MarowakDojoExitMarker', contact_x = 1440, contact_y = 392, contact_w = 48, contact_h = 8, partenaire_x = 1436, partenaire_y = 416},
  {nom = 'PorteHutteSud', titre = 'Hutte aquatique', x = 608, y = 1680, largeur = 72, hauteur = 40, retour_x = 656, retour_y = 1744, interieur = 'reverie_hutte_aquatique', marqueur = 'Main_Entrance_Marker', contact_x = 648, contact_y = 1720, contact_w = 32, contact_h = 8, partenaire_x = 680, partenaire_y = 1744},
  {nom = 'PorteTenteCentre', titre = 'Campement des explorateurs', x = 788, y = 1688, retour_x = 812, retour_y = 1740, interieur = 'reverie_inn', marqueur = 'Main_Entrance_Marker'},
  {nom = 'PorteMaisonPierre', titre = 'Maison de Pierre', x = 440, y = 2296, largeur = 40, hauteur = 40, retour_x = 456, retour_y = 2360, interieur = 'reverie_rock_home', marqueur = 'Main_Entrance_Marker', contact_x = 448, contact_y = 2336, contact_w = 32, contact_h = 8, partenaire_x = 472, partenaire_y = 2344},
  {nom = 'PorteMaisonPlanteSud', titre = 'Maison plante', x = 568, y = 2472, largeur = 32, hauteur = 72, retour_x = 584, retour_y = 2568, interieur = 'reverie_grass_home', marqueur = 'Main_Entrance_Marker', contact_x = 576, contact_y = 2544, contact_w = 24, contact_h = 8, partenaire_x = 560, partenaire_y = 2568},
  {nom = 'PorteCitrouilleSud', titre = 'Maison citrouille du sud', x = 756, y = 2496, largeur = 48, hauteur = 32, retour_x = 776, retour_y = 2552, interieur = 'reverie_fire_home', marqueur = 'Main_Entrance_Marker', contact_x = 760, contact_y = 2528, contact_w = 40, contact_h = 8, partenaire_x = 752, partenaire_y = 2552},
}

local quartier_pour, objet_dans_quartier

-- Une porte qui échoue ne doit pas emporter les suivantes : chaque pose est
-- isolée. Un plantage moteur sur une porte est signalé, la carte reste
-- jouable et les autres seuils sont posés normalement.
local function poser_porte(description, fonction)
  local ok, err = pcall(fonction)
  if not ok then
    print('[Destiny] porte non posée (' .. tostring(description) .. ') : ' .. tostring(err))
  end
  return ok
end

local function installer_une_porte(map, nom, x, y, largeur, hauteur)
  if map == nil then return end
  if not objet_dans_quartier(map, x + (largeur or 56)/2, y + (hauteur or 20)/2) then
    if map:FindObject(nom) then GROUND:RemoveObject(nom) end
    return
  end
  if map:FindObject(nom) then return end
  poser_porte(nom, function()
    local porte = RogueEssence.Ground.GroundObject()
    porte.EntName = nom
    porte.Collider = RogueElements.Rect(x, y, largeur or 56, hauteur or 20)
    porte:OnMapInit()
    map:AddObject(porte)
  end)
end

-- Remplacer aussi les anciens objets Action conservés dans une sauvegarde.
-- L'objet reste invisible : seule la bande libre juste devant le seuil détecte
-- le contact, sans toucher aux collisions ni aux graphismes du bâtiment.
local function installer_contact_porte(map, nom, x, y, largeur, hauteur)
  if map == nil then return end
  if map:FindObject(nom) then GROUND:RemoveObject(nom) end
  if not objet_dans_quartier(map, x + largeur/2, y + hauteur/2) then return end
  poser_porte(nom, function()
    local porte = RogueEssence.Ground.GroundObject()
    porte.EntName = nom
    porte.Collider = RogueElements.Rect(x, y, largeur, hauteur)
    porte.Passable = false
    porte:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
    porte:OnMapInit()
    map:AddObject(porte)
  end)
end

-- Cinq liaisons confirmées : N1, N2 et N3 nord-centre, S et P au sud.
-- Chaque sens conserve les coordonnées du paysage et une place au partenaire.
local liaisons_quartiers = {
  {nom='EscalierSVersCentre', carte='reverie_residentiel', x=688,y=1952,w=40,h=8, destination='reverie_centre', ax=700,ay=1904,px=700,py=1880,dir='Up'},
  {nom='EscalierSVersResidentiel', carte='reverie_centre', x=688,y=1920,w=40,h=8, destination='reverie_residentiel', ax=700,ay=1976,px=700,py=2000,dir='Down'},
  {nom='EscalierPVersEtang', carte='reverie_residentiel', x=1104,y=2400,w=48,h=8, destination='reverie_etang', ax=1120,ay=2352,px=1120,py=2328,dir='Up'},
  {nom='EscalierPVersResidentiel', carte='reverie_etang', x=1104,y=2376,w=48,h=8, destination='reverie_residentiel', ax=1120,ay=2432,px=1120,py=2456,dir='Down'},
}
local changement_quartier = false
local entree_batiment_en_cours = false

local function interpoler(x, points)
  for i = 2, #points do
    local a, b = points[i-1], points[i]
    if x <= b[1] then return a[2] + (b[2]-a[2]) * (x-a[1]) / (b[1]-a[1]) end
  end
  return points[#points][2]
end

quartier_pour = function(x, y)
  if x < 840 then return y < 1944 and 'reverie_centre' or 'reverie_residentiel' end
  if y < 1872 then return 'reverie_centre' end
  local limite_etang = interpoler(x, {{840,2392},{1128,2392},{1250,2360},{1600,2220}})
  return y < limite_etang and 'reverie_etang' or 'reverie_residentiel'
end

local quartiers_reverie = {
  reverie_centre=true, reverie_nord=true, reverie_residentiel=true, reverie_etang=true,
}
local function secteur_fusion(nom)
  return nom == 'reverie_nord' and 'reverie_centre' or nom
end
objet_dans_quartier = function(map, x, y)
  if map == nil or not quartiers_reverie[map.AssetName] then return true end
  return quartier_pour(x,y) == secteur_fusion(map.AssetName)
end

-- Liste exhaustive des personnages de la carte historique et des six ajouts
-- du script. Leur appartenance est déterminée depuis leur position d'origine.
local habitants_par_quartier = {
  {nom="Kecleon", secteur="reverie_centre", x=599, y=922},
  {nom="Kecleon_Violet", secteur="reverie_centre", x=625, y=922},
  {nom="NewObject_3", secteur="reverie_centre", x=516, y=1092},
  {nom="NewObject_4", secteur="reverie_centre", x=372, y=1172},
  {nom="Kangourex", secteur="reverie_centre", x=932, y=1004},
  {nom="NewObject_6", secteur="reverie_nord", x=404, y=652},
  {nom="NewObject_7", secteur="reverie_centre", x=808, y=1116},
  {nom="NewObject_8", secteur="reverie_centre", x=782, y=1104},
  {nom="NewObject_9", secteur="reverie_residentiel", x=718, y=2527},
  {nom="NewObject_10", secteur="reverie_residentiel", x=709, y=2391},
  {nom="NewObject_12", secteur="reverie_centre", x=691, y=1098},
  {nom="NewObject_13", secteur="reverie_centre", x=652, y=1724},
  {nom="NewObject_14", secteur="reverie_centre", x=857, y=1179},
  {nom="Doyen", secteur="reverie_nord", x=1068, y=308},
  {nom="", secteur="reverie_nord", x=956, y=279},
  {nom="Drifloon", secteur="reverie_nord", x=1084, y=308},
  {nom="NewObject_16", secteur="reverie_centre", x=827, y=1178},
  {nom="NewObject_11", secteur="reverie_residentiel", x=449, y=2378},
  {nom="NewObject_18", secteur="reverie_centre", x=1125, y=1802},
  {nom="NewObject_20", secteur="reverie_residentiel", x=528, y=2372},
  {nom="NewObject_21", secteur="reverie_centre", x=1097, y=1398},
  {nom="NewObject_15", secteur="reverie_centre", x=724, y=1095},
  {nom="NewObject_17", secteur="reverie_residentiel", x=172, y=2616},
  {nom="NewObject_22", secteur="reverie_centre", x=542, y=1373},
  {nom="NewObject_23", secteur="reverie_centre", x=1071, y=1444},
  {nom="NewObject_24", secteur="reverie_centre", x=1103, y=994},
  {nom="Pijako_Livreur", secteur="reverie_nord", x=116, y=508},
  {nom="Cradopaud_Pecheur", secteur="reverie_centre", x=186, y=1496},
  {nom="Roserade_Fleuriste", secteur="reverie_centre", x=748, y=1112},
  {nom="Magneton_Garde", secteur="reverie_residentiel", x=760, y=2052},
  {nom="Babimanta_Enfant", secteur="reverie_centre", x=1112, y=1668},
  {nom="Goinfrex_Voyageur", secteur="reverie_centre", x=1012, y=1404},
  {nom="Bellossom_Boutique", secteur="reverie_centre", x=1236, y=1144},
}
local proprietaire_habitant = {}
for _, h in ipairs(habitants_par_quartier) do proprietaire_habitant[h.nom] = h end

local function preparer_habitants_quartier(map)
  if map == nil or not quartiers_reverie[map.AssetName] then return end
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.PlacementHabitantsReverie = SV.Destiny.PlacementHabitantsReverie or {}
  local premiere_correction = not SV.Destiny.PlacementHabitantsReverie[map.AssetName]
  for _, h in ipairs(habitants_par_quartier) do
    local acteur = map:GetMapChar(h.nom)
    if secteur_fusion(h.secteur) ~= secteur_fusion(map.AssetName) then
      -- Nettoie aussi les PNJ résiduels des sauvegardes de la 0.4.14.
      -- Le joueur et son partenaire ne figurent jamais dans cette liste.
      local garde = 0
      while acteur ~= nil and garde < 32 do
        pcall(function() AI:DisableCharacterAI(acteur) end)
        if not GROUND:RemoveCharacter(h.nom) then break end
        garde = garde + 1
        acteur = map:GetMapChar(h.nom)
      end
    elseif acteur ~= nil then
      local position = acteur.Position
      if premiere_correction or quartier_pour(position.X+8, position.Y+8) ~= secteur_fusion(map.AssetName) then
        GROUND:TeleportTo(acteur, h.x, h.y, acteur.Direction)
      end
    end
  end
  SV.Destiny.PlacementHabitantsReverie[map.AssetName] = true
end

local function habitant_du_quartier(map, nom, espece, genre, x, y)
  local h = proprietaire_habitant[nom]
  if map ~= nil and quartiers_reverie[map.AssetName] and (h == nil or secteur_fusion(h.secteur) ~= secteur_fusion(map.AssetName)) then return nil end
  if h ~= nil and map ~= nil and quartiers_reverie[map.AssetName] then x,y=h.x,h.y end
  return habitant(nom, espece, genre, x, y)
end

-- Une instance distincte garde son poste sur le centre pendant l’alerte.
-- L’originale du quartier résidentiel reste conservée, mais cachée.
local function installer_luxray_attente(map)
  if map == nil then return end
  SV.Destiny = SV.Destiny or {}
  local attente = SV.Destiny.AlerteShinx == 'a_secourir'
  if map.AssetName == 'reverie_residentiel' then
    if CH('NewObject_9') ~= nil then
      if attente then GROUND:Hide('NewObject_9') else GROUND:Unhide('NewObject_9') end
    end
    if not attente and recit_reverie.SauvetageFini(SV.Destiny) then
      local nilo = CH('Nilo_Shinx')
      if nilo == nil then
        nilo = habitant('Nilo_Shinx', 'shinx', Gender.Male, 721, 2412)
        if nilo.Data ~= nil then nilo.Data.Nickname = 'Nilo' end
        GROUND:TeleportTo(nilo, 721, 2412, Direction.Up)
      end
    elseif CH('Nilo_Shinx') ~= nil then
      GROUND:RemoveCharacter('Nilo_Shinx')
    end
    return
  end
  if map.AssetName ~= 'reverie_centre' then return end
  if not attente then
    if CH('Luxray_Alerte') ~= nil then GROUND:RemoveCharacter('Luxray_Alerte') end
    return
  end
  local x, y = 800, 1224
  if SV.Destiny.LuxrayAttente == 'sortie' then x,y=1504,1584 end
  local acteur = habitant('Luxray_Alerte', 'luxray', Gender.Female, x, y)
  if acteur.Data ~= nil then acteur.Data.Nickname = 'Lyra' end
  GROUND:TeleportTo(acteur, x, y, Direction.Up)
end

local function case_libre(map, x, y)
  if x < 0 or y < 0 or x+16 > map.Width*8 or y+16 > map.Height*8 then return false end
  for cx=math.floor(x/8),math.floor((x+15)/8) do
    for cy=math.floor(y/8),math.floor((y+15)/8) do
      if map:GetObstacle(cx,cy) ~= 0 then return false end
    end
  end
  return true
end

local function case_proche(map, x, y)
  if case_libre(map,x,y) then return x,y end
  for rayon=8,32,8 do
    for dx=-rayon,rayon,8 do
      for dy=-rayon,rayon,8 do
        if math.max(math.abs(dx),math.abs(dy)) == rayon and case_libre(map,x+dx,y+dy) then
          return x+dx,y+dy
        end
      end
    end
  end
  return x,y
end

local function demander_quartier(destination, x, y, px, py, dir)
  if changement_quartier then return end
  changement_quartier = true
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.PassageQuartier = {x=x,y=y,px=px,py=py,dir=dir}
  GAME:FadeOut(false, 20)
  GAME:EnterGroundMap('town02_waterfallvillage', destination, 'entrance', true)
end

local function installer_liaisons_quartiers(map)
  if map == nil then return end
  -- Retirer les anciens capteurs internes encore présents dans une sauvegarde.
  if map.AssetName == 'reverie_centre' or map.AssetName == 'reverie_nord' then
    for _, nom in ipairs({'EscalierN1VersNord','EscalierN1VersCentre','EscalierN2VersNord','EscalierN2VersCentre','EscalierN3VersNord','EscalierN3VersCentre'}) do
      if map:FindObject(nom) then GROUND:RemoveObject(nom) end
    end
  end
  for _, def in ipairs(liaisons_quartiers) do
    if map.AssetName == def.carte and not map:FindObject(def.nom) then
      local sortie = RogueEssence.Ground.GroundObject()
      sortie.EntName = def.nom
      sortie.Collider = RogueElements.Rect(def.x,def.y,def.w,def.h)
      sortie.Passable = false
      sortie:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
      sortie:OnMapInit()
      map:AddObject(sortie)
    end
  end
end

for _, voie_def in ipairs(liaisons_quartiers) do
  local voie = voie_def
  ville[voie.nom .. '_Touch'] = function(obj, activator)
    if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
    demander_quartier(voie.destination, voie.ax, voie.ay, voie.px, voie.py, voie.dir)
  end
end

local function installer_sortie_carrefour(map)
  if map ~= nil and not objet_dans_quartier(map, 40, 1589) then
    if map:FindObject('SortieCarrefour') then GROUND:RemoveObject('SortieCarrefour') end
    return
  end
  if map == nil or map:FindObject('SortieCarrefour') then return end
  local sortie = RogueEssence.Ground.GroundObject()
  sortie.EntName = 'SortieCarrefour'
  -- Bord ouest du chemin existant, face au marqueur d'entrée de la ville.
  sortie.Collider = RogueElements.Rect(8, 1544, 8, 48)
  sortie.Passable = true
  sortie:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
  sortie:OnMapInit()
  map:AddObject(sortie)
end

local function installer_sortie_e2(map)
  if map ~= nil and not objet_dans_quartier(map, 1592, 1600) then
    if map:FindObject('SortieExplorationE2') then GROUND:RemoveObject('SortieExplorationE2') end
    return
  end
  if map == nil or map:FindObject('SortieExplorationE2') then return end
  local sortie = RogueEssence.Ground.GroundObject()
  sortie.EntName = 'SortieExplorationE2'
  sortie.Collider = RogueElements.Rect(1584, 1584, 16, 32)
  sortie.Passable = false
  sortie:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
  sortie:OnMapInit()
  map:AddObject(sortie)
end

local function installer_sortie_promontoire(map)
  if map ~= nil and not objet_dans_quartier(map, 1592, 1158) then
    if map:FindObject('SortieFalaisePromontoire') then GROUND:RemoveObject('SortieFalaisePromontoire') end
    return
  end
  if map == nil or map:FindObject('SortieFalaisePromontoire') then return end
  local sortie = RogueEssence.Ground.GroundObject()
  sortie.EntName = 'SortieFalaisePromontoire'
  sortie.Collider = RogueElements.Rect(1584, 1120, 16, 72)
  sortie.Passable = false
  sortie:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
  sortie:OnMapInit()
  map:AddObject(sortie)
end

local function installer_portes(map)
  -- Ancien raccord non confirmé vers un dojo extérieur au projet : retirer
  -- uniquement le capteur résiduel, sans effacer la carte ni ses sauvegardes.
  if map ~= nil and map:FindObject('PorteTenteEst') then GROUND:RemoveObject('PorteTenteEst') end
  installer_sortie_carrefour(map)
  installer_sortie_e2(map)
  installer_sortie_promontoire(map)
  installer_liaisons_quartiers(map)
  -- Les deux tableaux existants proposent missions et gazette.
  installer_une_porte(map, 'TableauReverieNord', 144, 400, 56, 48)
  installer_une_porte(map, 'TableauReverieCentre', 400, 1512, 48, 56)
  -- Café Spinda : tapis rouge de l'annexe (centre x≈1188, y≈1605).
  installer_contact_porte(map, 'PorteCafeSpinda', 1056, 1344, 32, 8)
  -- Guilde Cliff v5.9 : grand escalier nord (x=768, y=24), vers guilde_cliff_jour.
  installer_contact_porte(map, 'PorteGuildeNord', 768, 24, 32, 8)
  for _, porte in ipairs(portes_batiments) do
    if porte.contact_x ~= nil then
      installer_contact_porte(map, porte.nom, porte.contact_x, porte.contact_y, porte.contact_w, porte.contact_h)
    else
      -- Les tentes n'ont pas encore de correspondance extérieure/intérieure confirmée.
      installer_une_porte(map, porte.nom, porte.x, porte.y, porte.largeur, porte.hauteur)
    end
  end
end

-- Comptoirs des boutiques, façon Reverie Town : chaque marchand se tient
-- dans sa boutique, derrière son comptoir, et le joueur lui parle en
-- interagissant devant le comptoir. Le comptoir est un objet invisible
-- infranchissable posé sur la devanture (déjà bloquée par les collisions
-- town02, sauf la terrasse de la forge) ; le poste est l’alcôve fermée de
-- la boutique relevée dans ces mêmes collisions. Les deux Kecleon sont
-- déjà sérialisés derrière leur comptoir : aucun poste à corriger pour
-- eux. Les seuils d’Alakazam, de Kangourex et de la forge deviennent des
-- comptoirs : leurs anciennes portes d’intérieur sont donc retirées.
local comptoirs = {
  {nom = 'ComptoirKecleon', marchand = 'Kecleon', x = 584, y = 936, w = 32, h = 16},
  {nom = 'ComptoirKecleonViolet', marchand = 'Kecleon_Violet', x = 616, y = 936, w = 32, h = 16},
  {nom = 'ComptoirBanqueMordudor', marchand = 'NewObject_3', x = 480, y = 1072, w = 64, h = 16, poste_x = 504, poste_y = 1040},
  {nom = 'ComptoirAlakazam', marchand = 'NewObject_4', x = 352, y = 1120, w = 32, h = 16, poste_x = 360, poste_y = 1100},
  {nom = 'ComptoirKangourex', marchand = 'Kangourex', x = 928, y = 952, w = 40, h = 16, poste_x = 940, poste_y = 930},
  {nom = 'ComptoirForgeTinkaton', marchand = 'NewObject_24', x = 1080, y = 1008, w = 64, h = 16, poste_x = 1104, poste_y = 992},
}

local function installer_comptoirs(map)
  if map == nil then return end
  -- Retirer aussi le comptoir des anciennes sauvegardes.
  if map:FindObject('ComptoirBellossom') then GROUND:RemoveObject('ComptoirBellossom') end
  for _, comptoir_def in ipairs(comptoirs) do
    if not objet_dans_quartier(map, comptoir_def.x + comptoir_def.w/2, comptoir_def.y + comptoir_def.h/2) then
      if map:FindObject(comptoir_def.nom) then GROUND:RemoveObject(comptoir_def.nom) end
    elseif not map:FindObject(comptoir_def.nom) then
      local comptoir = RogueEssence.Ground.GroundObject()
      comptoir.EntName = comptoir_def.nom
      comptoir.Collider = RogueElements.Rect(comptoir_def.x, comptoir_def.y, comptoir_def.w, comptoir_def.h)
      pcall(function()
        comptoir.Passable = false
        comptoir:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Action)
      end)
      comptoir:OnMapInit()
      map:AddObject(comptoir)
    end
  end
end

-- Chaque marchand prend son poste derrière son comptoir, face à la rue
-- (sud). Le poste devient sa position de repos mémorisée : après un
-- dialogue, il reprend cette orientation sans jamais quitter la boutique.
local function placer_marchands_aux_comptoirs()
  for _, comptoir_def in ipairs(comptoirs) do
    if comptoir_def.poste_x ~= nil then
      local marchand = CH(comptoir_def.marchand)
      if marchand ~= nil then
        GROUND:TeleportTo(marchand, comptoir_def.poste_x, comptoir_def.poste_y, Direction.Down)
        positions_habitants[comptoir_def.marchand] = {
          x = comptoir_def.poste_x, y = comptoir_def.poste_y, dir = Direction.Down,
        }
      end
    end
  end
end

local function placer_duo_entree_ville()
  local dracaufeu = CH('NewObject_16')
  if dracaufeu ~= nil and dracaufeu.Position ~= nil
    and dracaufeu.Position.X == 827 and dracaufeu.Position.Y == 1178 then
    GROUND:TeleportTo(dracaufeu, 856, 1148, Direction.DownRight or Direction.Down)
  end
  local tyranocif = CH('NewObject_14')
  if tyranocif ~= nil and tyranocif.Position ~= nil
    and tyranocif.Position.X == 857 and tyranocif.Position.Y == 1179 then
    GROUND:TeleportTo(tyranocif, 892, 1184, Direction.UpLeft)
  end
end

-- Collision 16x16 : ne pas mettre un PNJ sur une équipe chargée depuis
-- une sauvegarde, un seuil, un comptoir ou un voisin déjà présent.
local function case_pnj_libre(map, nom, x, y)
  if map == nil or map.Width == nil or map.Height == nil or map.GetObstacle == nil then
    return false
  end
  if not objet_dans_quartier(map, x+8, y+8) or not case_libre(map,x,y) then return false end
  local function chevauche(bx, by, w, h)
    return x < bx+w and bx < x+16 and y < by+h and by < y+16
  end
  local function occupe(a)
    return a ~= nil and a.EntEnabled ~= false and a.EntName ~= nom and a.Position ~= nil
      and chevauche(a.Position.X, a.Position.Y, 16, 16)
  end
  if occupe(CH('PLAYER')) or occupe(CH('Teammate1')) or occupe(CH('Luxray_Alerte')) then return false end
  for _, autre in ipairs(habitants_vivants) do
    if autre ~= nom and occupe(CH(autre)) then return false end
  end
  if map.Entities ~= nil and luanet ~= nil then
    for couche in luanet.each(map.Entities) do
      if couche.GroundObjects ~= nil and couche.Visible ~= false then
        for obj in luanet.each(couche.GroundObjects) do
          local rect = obj.Collider
          if obj.EntEnabled ~= false and rect ~= nil and rect.Width > 0 and rect.Height > 0
              and chevauche(rect.X, rect.Y, rect.Width, rect.Height) then return false end
        end
      end
    end
  end
  return true
end

-- Les deux habitants mobiles sont déjà construits par le script de ville :
-- aucun nouveau doublon sérialisé, même après un passage ou un GameLoad.
local mobiles_reverie = {
  Pijako_Livreur = {'chatot', 'Male'},
  Babimanta_Enfant = {'mantyke', 'Female'},
}
local replis_recit = {{0,0}, {0,24}, {24,0}, {0,-24}, {-24,0}, {24,24}, {-24,24}, {0,48}, {0,-48}}
local function appliquer_recit(map)
  if map == nil or map.GetObstacle == nil or (not quartiers_reverie[map.AssetName]
      and map.AssetName ~= 'WaterfallVillageCapital') then return end
  for _, p in ipairs(recit_reverie.Placements(SV.Destiny)) do
    local nom, secteur, x, y, dir = p[1], p[2], p[3], p[4], Direction[p[5]] or Direction.Down
    local a = CH(nom)
    if map.AssetName == 'WaterfallVillageCapital' or secteur_fusion(map.AssetName) == secteur then
      for _, ecart in ipairs(replis_recit) do
        local px, py = x+ecart[1], y+ecart[2]
        -- Sur le plan historique, rester aussi dans le quartier visé.
        if quartier_pour(px+8, py+8) == secteur and case_pnj_libre(map, nom, px, py) then
          local mobile = mobiles_reverie[nom]
          if a == nil and mobile ~= nil and secteur == 'reverie_etang' then
            a = habitant(nom, mobile[1], Gender[mobile[2]], px, py)
            if a ~= nil and a.Data ~= nil then a.Data.Nickname = noms_habitants[nom] end
          end
          if a ~= nil then
            AI:DisableCharacterAI(a)
            GROUND:TeleportTo(a, px, py, dir)
            positions_habitants[nom] = {x=px, y=py, dir=dir, ancre=true}
          end
          break
        end
      end
    elseif mobiles_reverie[nom] ~= nil and a ~= nil then
      AI:DisableCharacterAI(a)
      GROUND:RemoveCharacter(nom)
      positions_habitants[nom] = nil
    end
  end
  -- Après leur échange dehors, ils gagnent la maison au prochain passage.
  -- Ne pas les retirer sous les yeux du joueur au milieu du dialogue.
  if (map.AssetName == 'reverie_residentiel' or map.AssetName == 'WaterfallVillageCapital')
      and recit_reverie.FamilleAuFoyer(SV.Destiny) then
    for _, nom in ipairs({'NewObject_9','NewObject_10','Nilo_Shinx'}) do
      local a = CH(nom)
      if a ~= nil then
        AI:DisableCharacterAI(a)
        GROUND:Hide(nom)
      end
    end
  end
  vie_ville_activee = false
end

local quartier_souterrain
function ville.Init(map)
  quartier_souterrain = map and map.AssetName
  reinitialiser_ambiance()
  changement_quartier = false
  entree_batiment_en_cours = false
  preparer_habitants_quartier(map)
  installer_luxray_attente(map)
  map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  installer_portes(map)
  installer_comptoirs(map)
  habitant_du_quartier(map, 'Kecleon', 'kecleon', Gender.Male, 599, 922)
  habitant_du_quartier(map, 'Kangourex', 'kangaskhan', Gender.Female, 940, 930)
  -- Habitants ajoutés (ville vivante) : créés s'ils ne sont pas sérialisés
  -- dans la carte (positions relevées sur le rendu, à confirmer au runtime).
  habitant_du_quartier(map, 'Pijako_Livreur', 'chatot', Gender.Male, 116, 508)
  habitant_du_quartier(map, 'Cradopaud_Pecheur', 'croagunk', Gender.Male, 186, 1496)
  local crado = CH('Cradopaud_Pecheur')
  if crado ~= nil then pcall(function() GROUND:EntTurn(crado, Direction.Left) end) end
  habitant_du_quartier(map, 'Roserade_Fleuriste', 'roserade', Gender.Female, 748, 1112)
  local rose = CH('Roserade_Fleuriste')
  if rose ~= nil then pcall(function() GROUND:EntTurn(rose, Direction.Right) end) end
  habitant_du_quartier(map, 'Magneton_Garde', 'magneton', Gender.Genderless, 772, 2052)
  local magneton = CH('Magneton_Garde')
  if magneton ~= nil then pcall(function() GROUND:EntTurn(magneton, Direction.Down) end) end
  habitant_du_quartier(map, 'Babimanta_Enfant', 'mantyke', Gender.Female, 1112, 1668)
  habitant_du_quartier(map, 'Goinfrex_Voyageur', 'munchlax', Gender.Male, 1012, 1404)
  local goinfrex = CH('Goinfrex_Voyageur')
  if goinfrex ~= nil then pcall(function() GROUND:EntTurn(goinfrex, Direction.Right) end) end
  habitant_du_quartier(map, 'Bellossom_Boutique', 'bellossom', Gender.Female, 1236, 1144)
  -- Luxio et Luxray partagent un vrai dialogue, mais la carte les place à
  -- 136 px l'un de l'autre, de part et d'autre de la maison citrouille sud.
  -- Luxray est donc posé juste à l'est de Luxio, sur l'herbe libre au nord
  -- de la maison ; ils peuvent enfin se faire face sans se déplacer.
  local luxio, luxray = CH('NewObject_10'), CH('NewObject_9')
  if luxio ~= nil and luxray ~= nil then
    GROUND:TeleportTo(luxray, luxio.Position.X + 24, luxio.Position.Y,
      Direction.Left)
    GROUND:EntTurn(luxio, Direction.Right)
  end
  placer_duo_entree_ville()
  placer_marchands_aux_comptoirs()
  -- Rétablit le marchand si une précédente scène a été interrompue.
  if CH('NewObject_4') ~= nil then GROUND:Unhide('NewObject_4') end
  positions_habitants = {}
  for _, nom in ipairs(habitants_vivants) do
    local acteur = CH(nom)
    if acteur ~= nil then
      positions_habitants[nom] = {
        x = acteur.Position.X, y = acteur.Position.Y, dir = acteur.Direction,
      }
      if est_fixe(nom) then figer_habitant(nom, acteur) end
    end
  end
  nommer_habitants(map)
  vie_ville_activee = false
  partenaire_pour(CH('PLAYER'))
  -- Même météo dans les quartiers, avec les ombres de nuages existantes.
  meteo_reverie.Appliquer(map)
end

local function parler(personnage, emotion, texte, placement)
  if personnage == nil then return end
  cinematique.Dire(personnage, emotion, texte, placement or 'standard')
end

-- Pour les accueils de la visite : aucun déplacement pendant la réplique ;
-- l'Idle explicite est la préférence demandée pour ces PNJ de la place.
local function parler_accueil(personnage, emotion, texte, placement)
  if personnage == nil then return end
  AI:DisableCharacterAI(personnage)
  GROUND:CharSetAnim(personnage, 'Idle', true)
  parler(personnage, emotion, texte, placement)
  GROUND:CharEndAnim(personnage)
end

-- Le héros ne parle pas pendant la visite : le partenaire lit ses gestes.
-- Les rotations restent à la vitesse 4 des cinématiques Destiny, et un
-- geste adressé au partenaire se termine en le regardant.
local function geste_heros(hero, geste, partenaire)
  if hero == nil then return end
  UI:ResetSpeaker()
  local function vers_partenaire()
    if partenaire ~= nil then
      GROUND:CharTurnToCharAnimated(hero, partenaire, 4)
    else
      GROUND:CharAnimateTurnTo(hero, Direction.Right, 4)
    end
  end
  if geste == 'question' then
    SOUND:PlayBattleSE('EVT_Emote_Confused')
    GROUND:CharSetEmote(hero, 'question', 1)
    vers_partenaire()
    GAME:WaitFrames(28)
  elseif geste == 'autour' then
    GROUND:CharAnimateTurnTo(hero, Direction.Left, 4)
    GAME:WaitFrames(14)
    GROUND:CharAnimateTurnTo(hero, Direction.Right, 4)
    GAME:WaitFrames(14)
    GROUND:CharAnimateTurnTo(hero, Direction.Up, 4)
    GAME:WaitFrames(10)
    vers_partenaire()
    GAME:WaitFrames(12)
  else -- oui : regard vers le partenaire, deux inclinaisons, puis retour.
    vers_partenaire()
    GAME:WaitFrames(7)
    GROUND:CharAnimateTurnTo(hero, Direction.Down, 4)
    GAME:WaitFrames(9)
    vers_partenaire()
    GAME:WaitFrames(7)
    GROUND:CharAnimateTurnTo(hero, Direction.Down, 4)
    GAME:WaitFrames(9)
    vers_partenaire()
    GAME:WaitFrames(16)
  end
end

local function se_faire_face_ville(a, b)
  cinematique.RegarderGroupe({
    {a, b, 0, 4},
    {b, a, 5, 4},
  })
  cinematique.Respirer(10)
end

local function regarder_lieu_ville(hero, partenaire, direction)
  cinematique.TournerGroupe({
    {partenaire, direction, 0, 4},
    {hero, direction, 5, 4},
  })
end

local function activer_vie_ville()
  if vie_ville_activee then return end
  vie_ville_activee = true
  for _, nom in ipairs(habitants_vivants) do
    local acteur, depart = CH(nom), positions_habitants[nom]
    if acteur ~= nil and depart ~= nil then
      if est_fixe(nom) then
        -- Marchands à leur comptoir et duos en discussion : aucune zone de
        -- marche, routine coupée, idle par défaut et orientation de repos.
        figer_habitant(nom, acteur)
      else
        local rayons_locaux = {
          NewObject_13 = 32,
          NewObject_22 = 36,
          Babimanta_Enfant = 32,
        }
        local rayon = rayons_locaux[nom] or 56
        local cx, cy = depart.x, depart.y
        -- Chaque jour, le facteur flâne légèrement d'un côté ou de l'autre de la poste.
        local vagabonds = {
          Pijako_Livreur = {{0, 0}, {72, 0}, {-72, 0}},
        }
        local decalages = vagabonds[nom]
        if decalages ~= nil then
          local d = decalages[(jour_actuel() % #decalages) + 1]
          cx, cy = cx + d[1], cy + d[2]
        end
        COMMON.CreateWalkArea(nom,
          math.max(0, cx - rayon), math.max(0, cy - rayon),
          rayon * 2, rayon * 2)
        AI:EnableCharacterAI(acteur)
      end
    end
  end
end

local function retour_au_joueur(hero, partenaire)
  if hero ~= nil then hero.CollisionDisabled = false end
  GAME:MoveCamera(0, 0, 45, true)
  activer_vie_ville()
  if hero ~= nil and partenaire ~= nil then equipe_scene.Suivre(partenaire, hero) end
  GAME:CutsceneMode(false)
end

-- Réactions en vagues : pas seulement les habitants nommés à l'avance.
-- Les personnages réellement cachés et les protagonistes sont traités ailleurs.
local function temoins_de_la_visite(map, hero, partenaire, alakazam)
  local liste, vus = {}, {}
  local function ajouter(a)
    if a == nil or a == hero or a == partenaire or a == alakazam then return end
    local nom = a.EntName
    if nom == 'PLAYER' or nom == 'Teammate1' or nom == 'NewObject_4' or nom == 'NewObject_9' or nom == 'Luxray_Alerte' then return end
    if a.EntEnabled == false or vus[a] then return end
    vus[a] = true
    table.insert(liste, a)
  end
  if map ~= nil and map.Entities ~= nil then
    for couche in luanet.each(map.Entities) do
      if couche.Visible ~= false then
        for acteur in luanet.each(couche.MapChars) do ajouter(acteur) end
        for acteur in luanet.each(couche.TemporaryChars) do ajouter(acteur) end
      end
    end
  else
    -- Utilisé uniquement si l'appelant n'a pas fourni de carte (doublures).
    for _, nom in ipairs(habitants_vivants) do ajouter(CH(nom)) end
    ajouter(CH(''))
  end
  return liste
end

local function reagir_ville(temoins, hero, partenaire, phase)
  UI:ResetSpeaker()
  SOUND:PlayBattleSE(phase == 'cri' and 'EVT_Emote_Exclaim_2' or 'EVT_Emote_Shock')
  -- Le partenaire réagit en premier ; le héros lui répond visuellement.
  GROUND:CharSetEmote(partenaire, phase == 'cri' and 'exclaim' or 'shock', 1)
  GAME:WaitFrames(5)
  -- Le héros manifeste une surprise plus contenue que le partenaire.
  GROUND:CharSetEmote(hero, 'exclaim', 1)
  -- Quatre vagues éparpillées : chaque témoin actif a une réaction, mais
  -- tous ne font pas exactement le même geste au même instant.
  for vague = 1, 4 do
    for index, acteur in ipairs(temoins) do
      if (index - 1) % 4 == vague - 1 then
        local emote
        if phase == 'cri' then emote = (index % 3 == 0) and 'question' or 'exclaim'
        else emote = (index % 3 == 0) and 'sweatdrop' or 'shock' end
        GROUND:CharSetEmote(acteur, emote, 1)
      end
    end
    if vague < 4 then GAME:WaitFrames(5) end
  end
  GAME:WaitFrames(22)
end

function ville.Visite(map)
  local hero = CH('PLAYER')
  local partenaire = partenaire_pour(hero)
  if hero == nil or partenaire == nil then
    -- Ne pas marquer la visite comme terminée si l'équipe est incomplète.
    GAME:FadeIn(20)
    print('[Destiny] Visite de la ville suspendue : partenaire absent de l’équipe.')
    return
  end
  local kecleon, kecleon_violet, kangourex = CH('Kecleon'), CH('Kecleon_Violet'), CH('Kangourex')
  local alakazam, mordudor, forgelina = CH('NewObject_4'), CH('NewObject_3'), CH('NewObject_24')
  local dracaufeu, lombre, ludicolo = CH('NewObject_16'), CH('NewObject_7'), CH('NewObject_8')
  local machamp, miltank = CH('NewObject_12'), CH('NewObject_15')
  local roserade = CH('Roserade_Fleuriste')
  -- Une ancienne sauvegarde peut placer Rose ailleurs : ne pas l'appeler ni
  -- la téléporter depuis l'autre côté de la ville.
  if roserade ~= nil and (roserade.EntEnabled == false or roserade.Position == nil
    or math.abs(roserade.Position.X - 800) > 160
    or math.abs(roserade.Position.Y - 1180) > 120) then roserade = nil end
  local guide_hors_champ = false
  local function parler_guide(emotion, texte)
    if guide_hors_champ then
      -- Même nom dynamique que SetSpeaker(GroundChar), mais sans portrait
      -- lorsque la caméra montre un comptoir loin du duo.
      UI:ResetSpeaker()
      UI:SetSpeaker(partenaire:GetDisplayName(), true, '', -1, '', RogueEssence.Data.Gender.Unknown)
      UI:WaitShowDialogue(texte)
    else
      cinematique.Dire(partenaire, emotion, texte, 'droite')
    end
  end
  -- Orienter seulement les auditeurs présents vers le locuteur de ce temps
  -- dramatique. Les regards se chevauchent, sans synchronisation mécanique.
  local function ecouter_scene(locuteur, ...)
    if locuteur == nil or locuteur.EntEnabled == false then return end
    local regards, vus = {}, {}
    for i = 1, select('#', ...) do
      local auditeur = select(i, ...)
      if auditeur ~= nil and auditeur ~= locuteur and auditeur.EntEnabled ~= false and not vus[auditeur] then
        vus[auditeur] = true
        table.insert(regards, {auditeur, locuteur, (#regards * 5), 4})
      end
    end
    if #regards > 0 then
      UI:ResetSpeaker()
      cinematique.RegarderGroupe(regards)
    end
  end
  -- Les passants visibles conservent un idle discret pendant les plans de
  -- découverte ; les acteurs de l'échange, les services et Lyra ne sont
  -- pas touchés. Aucune routine de marche n'est activée pendant la cinématique.
  local fond_anime = {}
  local exclus_fond = {
    PLAYER=true, Teammate1=true, Kecleon=true, Kecleon_Violet=true,
    Kangourex=true, NewObject_3=true, NewObject_4=true, NewObject_7=true,
    NewObject_8=true, NewObject_9=true, NewObject_14=true, NewObject_16=true,
    NewObject_24=true, Roserade_Fleuriste=true, Luxray_Alerte=true,
  }
  local function arreter_fond()
    for _, acteur in ipairs(fond_anime) do
      if acteur ~= nil then pcall(function() GROUND:CharEndAnim(acteur) end) end
    end
    fond_anime = {}
  end
  local function animer_fond(cx, cy)
    arreter_fond()
    if map == nil or map.Entities == nil then return end
    local vus = {}
    -- Si la liste des entités n'est pas exploitable, aucun mouvement forcé.
    pcall(function()
      local function ajouter_fond(acteur)
        if acteur ~= nil and acteur ~= hero and acteur ~= partenaire
          and acteur.EntEnabled ~= false and acteur.Position ~= nil
          and not exclus_fond[acteur.EntName] and not vus[acteur]
          and math.abs(acteur.Position.X-cx) <= 160
          and math.abs(acteur.Position.Y-cy) <= 120 then
          vus[acteur] = true
          local ok = pcall(function() GROUND:CharSetAnim(acteur, 'Idle', true) end)
          if ok then table.insert(fond_anime, acteur) end
        end
      end
      for couche in luanet.each(map.Entities) do
        if couche.Visible ~= false then
          for acteur in luanet.each(couche.MapChars) do ajouter_fond(acteur) end
          for acteur in luanet.each(couche.TemporaryChars) do ajouter_fond(acteur) end
        end
      end
    end)
  end
  local function regarder_alerte(temoins)
    local regards = {}
    for _, acteur in ipairs(temoins) do
      if acteur.Position ~= nil and acteur.EntEnabled ~= false
        and math.abs(acteur.Position.X-832) <= 160
        and math.abs(acteur.Position.Y-1208) <= 120 then
        local dx = 800 - acteur.Position.X
        local dir = Direction.Down
        if dx > 24 then
          dir = Direction.DownRight or Direction.Down
        elseif dx < -24 then
          dir = Direction.DownLeft
        end
        table.insert(regards, {acteur, dir, ((#regards % 4) * 4), 4})
      end
    end
    if #regards > 0 then cinematique.TournerGroupe(regards) end
  end
  GAME:CutsceneMode(true)
  -- Son comptoir reste vide pendant la visite ; on conserve son instance.
  if alakazam ~= nil then GROUND:Hide('NewObject_4') end
  hero.CollisionDisabled = true
  AI:DisableCharacterAI(partenaire)
  placer_duo_entree_ville()
  GROUND:TeleportTo(hero, ENTREE_X - 8, ENTREE_Y, Direction.Up)
  GROUND:TeleportTo(partenaire, ENTREE_X + 12, ENTREE_Y - 20, Direction.Up)
  GAME:MoveCamera(ENTREE_X, ENTREE_Y - 30, 1, false)
  GAME:FadeIn(45)
  SOUND:PlayBGM('Treasure Town.ogg', true)
  GAME:WaitFrames(20) -- laisser apparaître la place avant le premier échange

  se_faire_face_ville(partenaire, hero)
  parler_guide('Happy', 'Nous y voilà ! Bienvenue à [color=#F5D27A]Réverie Town[color].')
  parler_guide('Normal', 'Le jour se lève. Reste avec moi : je vais te montrer les endroits importants.')
  geste_heros(hero, 'oui', partenaire)
  parler_guide('Happy', 'Après cette nuit, tu n’arrives pas ici tout seul. On avance ensemble.')

  -- Les deux habitants restent à leur place. Le partenaire quitte l’axe
  -- de Dracaufeu avant de monter ; le héros le suit à distance.
  local tyranocif_accueil = CH('NewObject_14')
  local function chevauche_trajet(acteur)
    if acteur == nil then return false end
    local x, y = acteur.Position.X, acteur.Position.Y
    local function sur_segment(x1,y1,x2,y2)
      return x < math.max(x1,x2)+16 and x+16 > math.min(x1,x2)
         and y < math.max(y1,y2)+16 and y+16 > math.min(y1,y2)
    end
    return sur_segment(812,1300,812,1224) or sur_segment(812,1224,784,1224)
      or sur_segment(784,1224,784,1152) or sur_segment(792,1320,792,1176)
      or sur_segment(792,1176,760,1176)
  end
  if chevauche_trajet(dracaufeu) or chevauche_trajet(tyranocif_accueil) then
    if alakazam ~= nil then GROUND:Unhide('NewObject_4') end
    UI:ResetSpeaker()
    retour_au_joueur(hero, partenaire)
    print('[Destiny] Visite suspendue : un habitant occupe le trajet.')
    return
  end
  if tyranocif_accueil ~= nil then AI:DisableCharacterAI(tyranocif_accueil) end
  if dracaufeu ~= nil then
    GAME:MoveCamera(800, 1240, 45, false)
    AI:DisableCharacterAI(dracaufeu)
    GROUND:CharAnimateTurnTo(dracaufeu, Direction.DownLeft, 4)
  end
  local avance_partenaire = TASK:BranchCoroutine(function()
    GROUND:MoveToPosition(partenaire, 812, 1224, false, 1.5)
    GROUND:MoveToPosition(partenaire, 784, 1224, false, 1.5)
    GROUND:MoveToPosition(partenaire, 784, 1152, false, 1.5)
  end)
  local avance_hero = TASK:BranchCoroutine(function()
    GAME:WaitFrames(25)
    GROUND:MoveToPosition(hero, 792, 1176, false, 1.5)
    GROUND:MoveToPosition(hero, 760, 1176, false, 1.5)
  end)
  local suivi = TASK:BranchCoroutine(function() GAME:MoveCamera(PLACE_X, PLACE_Y + 20, 100, false) end)
  TASK:JoinCoroutines({avance_partenaire, avance_hero, suivi})
  GAME:WaitFrames(16) -- le duo finit sa marche avant de découvrir la place
  animer_fond(800, 1160)
  -- Ces deux habitants sont déjà sur la place. On ne déplace ni Dracaufeu
  -- ni Tyranocif. Les coordonnées ne sont utilisées que depuis leur place
  -- connue et après contrôle des personnages présents sur chaque segment.
  local avances = {}
  local function passage_libre(acteur, points)
    if map == nil or map.Entities == nil or acteur == nil or acteur.EntEnabled == false then return false end
    local function croise(autre)
      if autre == nil or autre == acteur or autre.EntEnabled == false or autre.Position == nil then return false end
      local x, y = autre.Position.X, autre.Position.Y
      for i = 1, #points - 1 do
        local a, b = points[i], points[i + 1]
        if x < math.max(a[1], b[1]) + 16 and x + 16 > math.min(a[1], b[1])
          and y < math.max(a[2], b[2]) + 16 and y + 16 > math.min(a[2], b[2]) then return true end
      end
      return false
    end
    if croise(hero) or croise(partenaire) then return false end
    -- En cas d'API de carte indisponible, ne pas risquer un déplacement forcé.
    local ok, libre = pcall(function()
      for couche in luanet.each(map.Entities) do
        if couche.Visible then
          for autre in luanet.each(couche.MapChars) do if croise(autre) then return false end end
          for autre in luanet.each(couche.TemporaryChars) do if croise(autre) then return false end end
        end
      end
      return true
    end)
    return ok and libre
  end
  local function approcher(acteur, origine_x, origine_y, points)
    if acteur == nil or acteur.EntEnabled == false or acteur.Position == nil
      or acteur.Position.X ~= origine_x or acteur.Position.Y ~= origine_y
      or not passage_libre(acteur, points) then return end
    local depart = {acteur=acteur, x=origine_x, y=origine_y, dir=acteur.Direction, points=points}
    AI:DisableCharacterAI(acteur)
    for i = 2, #points do
      if not passage_libre(acteur, {points[i-1], points[i]}) then break end
      GROUND:MoveToPosition(acteur, points[i][1], points[i][2], false, 1)
    end
    table.insert(avances, depart)
  end
  -- Le duo arrive pendant une conversation déjà en cours, visible dans le
  -- même plan : Rose n'est ni téléportée ni forcée à rejoindre la place.
  if roserade ~= nil and lombre ~= nil and lombre.EntEnabled ~= false
    and lombre.Position ~= nil
    and math.abs(roserade.Position.X-lombre.Position.X) <= 96
    and math.abs(roserade.Position.Y-lombre.Position.Y) <= 64 then
    GROUND:CharTurnToCharAnimated(roserade, lombre, 4)
    ecouter_scene(roserade, lombre, ludicolo)
    GAME:WaitFrames(10)
    parler_accueil(roserade, 'Happy', 'J’ai terminé les guirlandes pour le retour de la guilde. J’espère qu’elles leur plairont !')
    GAME:WaitFrames(10)
    GROUND:CharTurnToCharAnimated(lombre, roserade, 4)
    ecouter_scene(lombre, roserade, ludicolo)
    parler_accueil(lombre, 'Happy', 'Avec toutes ces fleurs, la place leur fera une belle surprise !')
    GAME:WaitFrames(14)
  end
  -- Ludicolo remarque le duo en premier, puis se tourne vers lui. Le son
  -- n'est joué qu'une fois et les autres prennent le temps de suivre.
  if ludicolo ~= nil and ludicolo.EntEnabled ~= false then
    UI:ResetSpeaker()
    SOUND:PlayBattleSE('EVT_Emote_Exclaim_2')
    GROUND:CharSetEmote(ludicolo, 'exclaim', 1)
    GAME:WaitFrames(8)
    GROUND:CharTurnToCharAnimated(ludicolo, partenaire, 4)
  end
  -- Deux trajets courts contrôlés en présence des occupants. Le trajet
  -- vertical de Ludicolo laisse intacte la place de Roserade à l'ouest.
  approcher(lombre, 808, 1116, {{808,1116},{808,1136}})
  GAME:WaitFrames(8)
  approcher(ludicolo, 782, 1104, {{782,1104},{782,1128}})
  GAME:WaitFrames(12)
  if ludicolo ~= nil and ludicolo.EntEnabled ~= false then
    ecouter_scene(ludicolo, partenaire, hero, roserade, lombre, dracaufeu, tyranocif_accueil, machamp, miltank)
    GROUND:CharTurnToCharAnimated(ludicolo, partenaire, 4)
    parler_accueil(ludicolo, 'Happy', 'Oh, vous voilà ! Prenez votre temps, vous êtes ici chez vous !')
    GAME:WaitFrames(14)
  end
  if dracaufeu ~= nil then
    ecouter_scene(dracaufeu, partenaire, hero, tyranocif_accueil, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(dracaufeu, partenaire, 4)
    parler_accueil(dracaufeu, 'Happy', 'Bienvenue à Réverie Town ! Vous arrivez au bon moment : la ville se réveille tout juste.', 'droite')
    GAME:WaitFrames(18)
  end
  regarder_lieu_ville(hero, partenaire, Direction.Up)
  parler_guide('Happy', 'Voici la place. Les chemins, les ponts et les boutiques se rejoignent ici.')
  if lombre ~= nil then
    ecouter_scene(lombre, partenaire, hero, ludicolo, roserade, dracaufeu, tyranocif_accueil, machamp, miltank)
    GROUND:CharTurnToCharAnimated(lombre, partenaire, 4)
    parler_accueil(lombre, 'Happy', 'Bienvenue ! C’est un plaisir de vous voir à Réverie.')
  end
  if roserade ~= nil then
    ecouter_scene(roserade, partenaire, hero, lombre, ludicolo, dracaufeu, tyranocif_accueil, machamp, miltank)
    GROUND:CharTurnToCharAnimated(roserade, partenaire, 4)
    parler_accueil(roserade, 'Happy', 'Bienvenue ! Si vous cherchez votre chemin, nous serons ravis de vous aider.')
  end
  if tyranocif_accueil ~= nil then
    ecouter_scene(tyranocif_accueil, partenaire, hero, roserade, lombre, ludicolo, dracaufeu, machamp, miltank)
    GROUND:CharTurnToCharAnimated(tyranocif_accueil, partenaire, 4)
    parler_accueil(tyranocif_accueil, 'Normal', 'Prenez le temps de découvrir la ville. Vous y trouverez toujours quelqu’un à qui parler.', 'droite')
  end
  -- Le duo est arrivé tôt : information, pas ouverture de guilde inventée.
  local hote_guilde = lombre or ludicolo or dracaufeu
  if hote_guilde ~= nil then
    GAME:WaitFrames(20)
    ecouter_scene(hote_guilde, partenaire, hero, roserade, lombre, ludicolo, dracaufeu, tyranocif_accueil, machamp, miltank)
    -- L'hôte indique le nord, puis revient à ses interlocuteurs.
    GROUND:CharAnimateTurnTo(hote_guilde, Direction.Up, 4)
    GAME:WaitFrames(12)
    GROUND:CharTurnToCharAnimated(hote_guilde, partenaire, 4)
    parler_accueil(hote_guilde, 'Normal', 'La guilde se trouve en haut de l’escalier nord.\nElle est encore fermée : vous êtes en avance ! Elle ouvrira plus tard dans la journée.')
    GAME:WaitFrames(16)
    GROUND:CharTurnToCharAnimated(partenaire, hote_guilde, 4)
    ecouter_scene(partenaire, hero, hote_guilde, roserade, lombre, ludicolo, dracaufeu, tyranocif_accueil, machamp, miltank)
    parler_guide('Normal', 'Les membres de la guilde sont déjà partis ?')
    if ludicolo ~= nil and ludicolo ~= hote_guilde then
      ecouter_scene(ludicolo, partenaire, hero, hote_guilde, roserade, dracaufeu, tyranocif_accueil, machamp, miltank)
      GROUND:CharTurnToCharAnimated(ludicolo, partenaire, 4)
      parler_accueil(ludicolo, 'Normal', 'Oui, ils sont en expédition. La place sera plus animée quand ils rentreront.')
    end
    ecouter_scene(partenaire, hero, lombre, ludicolo, roserade, dracaufeu, tyranocif_accueil, machamp, miltank)
    GROUND:CharTurnToCharAnimated(partenaire, hero, 4)
    parler_guide('Happy', 'Alors nous reviendrons les rencontrer plus tard. En attendant, je vais te montrer la ville !')
    GAME:WaitFrames(20)
  end

  regarder_lieu_ville(hero, partenaire, Direction.UpLeft)
  guide_hors_champ = true
  animer_fond(616, 925)
  GAME:MoveCamera(616, 925, 160, false)
  parler_guide('Normal', 'Là-bas, c’est la boutique de Zig et Zag. Zig vend les provisions ; Zag, en violet, propose des CT, des orbes et des baguettes.')
  if kecleon_violet ~= nil then
    GROUND:CharAnimateTurnTo(kecleon_violet, Direction.Down, 4)
  end
  if kecleon ~= nil then
    GROUND:CharAnimateTurnTo(kecleon, Direction.Down, 4)
    parler_accueil(kecleon, 'Happy', 'Bienvenue ! Une pomme ou une baie peut toujours être utile en chemin.')
  end
  GAME:WaitFrames(12) -- le duo est hors champ : aucun geste invisible
  parler_guide('Happy', 'C’est ça : on vérifiera notre sac avant chaque départ.')

  regarder_lieu_ville(hero, partenaire, Direction.UpRight)
  animer_fond(936, 940)
  GAME:MoveCamera(936, 940, 180, false)
  parler_guide('Normal', 'Et voici Mado, la Kangourex. Elle garde les objets que nous préférons laisser en sécurité.')
  if kangourex ~= nil then
    GROUND:CharAnimateTurnTo(kangourex, Direction.Down, 4)
    parler_accueil(kangourex, 'Happy', 'Confiez-moi vos affaires et revenez les chercher quand vous voudrez.')
  end
  GAME:WaitFrames(12) -- ne pas animer le héros hors champ
  parler_guide('Normal', 'Exactement : ce que nous laissons à tatie Mado n’a pas à traverser le donjon avec nous.')

  regarder_lieu_ville(hero, partenaire, Direction.UpRight)
  if forgelina ~= nil then
    animer_fond(1104, 992)
    GAME:MoveCamera(1104, 992, 110, false)
    parler_guide('Normal', 'Voici aussi Iris. Cette Forgelina ouvre les boîtes trouvées en exploration.')
    GROUND:CharAnimateTurnTo(forgelina, Direction.Down, 4)
    parler_accueil(forgelina, 'Happy', 'Rapportez-moi vos boîtes ! Mon marteau et moi, on s’occupera des serrures.')
  end
  regarder_lieu_ville(hero, partenaire, Direction.UpLeft)
  if mordudor ~= nil then
    animer_fond(504, 1040)
    GAME:MoveCamera(504, 1040, 260, false)
    parler_guide('Normal', 'De l’autre côté de la place, voici Écu, le Mordudor qui veille sur notre argent à la banque.')
    GROUND:CharAnimateTurnTo(mordudor, Direction.Down, 4)
    parler_accueil(mordudor, 'Happy', 'Des pièces, des pièces ! Confiez-moi vos Poké : je les garderai en sécurité.')
  end
  if alakazam ~= nil then
    -- Pieds d'Alakazam a l'ecran : 1172 - 1100 + 120 = 192, sous le haut
    -- de la boite (188). Le cadre descend de 32 px pour le poser a 160,
    -- le repere du projet (cf. reveil_nuit et cinematique.lua).
    animer_fond(360, 1132)
    GAME:MoveCamera(360, 1132, 95, false)
    parler_guide('Normal', 'Et tout au bout de la place, Alakazam aide les Pokémon à retrouver des capacités oubliées.')
    GAME:WaitFrames(20)
    parler_guide('Worried', 'Tiens… il n’est pas à son comptoir. C’est étrange, il est pourtant toujours là à cette heure-ci.')
  end
  -- La visite reste dans le centre : les autres quartiers seront découverts plus tard.
  animer_fond(PLACE_X, PLACE_Y)
  GAME:MoveCamera(PLACE_X, PLACE_Y, 185, false)
  guide_hors_champ = false
  geste_heros(hero, 'autour', partenaire)
  se_faire_face_ville(partenaire, hero)
  parler_guide('Normal', 'Tu ne te souviens toujours pas de ton passé, mais tu commences à trouver tes repères. Ça se voit.')
  parler_guide('Happy', 'Tu n’as pas besoin de tout retenir d’un coup. On explorera la ville et les alentours à notre rythme.')
  parler_guide('Normal', 'Pour l’instant, reposons-nous. Notre prochaine aventure commencera quand nous serons prêts.')

  -- La ville entend un cri avant d'en voir l'origine.
  GAME:WaitFrames(30)
  GAME:MoveCamera(832, 1208, 50, false)
  local temoins = temoins_de_la_visite(map, hero, partenaire, alakazam)
  -- Le cri fait entrer les passants dans la scène ; arrêter leur idle avant
  -- leurs réactions, sans toucher à leur routine ni à leurs positions.
  arreter_fond()
  -- Laisser le thème de ville se terminer avant le cri, sans remplacer brutalement un morceau.
  SOUND:FadeOutBGM(45)
  GAME:WaitFrames(55)
  UI:ResetSpeaker()
  UI:SetSpeaker('???', true, '', -1, '', RogueEssence.Data.Gender.Unknown)
  UI:WaitShowDialogue('À l’aide ! Quelqu’un… au secours !')
  GAME:WaitFrames(20)
  SOUND:PlayBGM('Threat.ogg', false)
  reagir_ville(temoins, hero, partenaire, 'cri')
  regarder_alerte(temoins)
  regarder_lieu_ville(hero, partenaire, Direction.Down)
  parler_guide('Worried', 'Vous avez entendu ? D’où ça venait ?')
  GAME:WaitFrames(16)
  if lombre ~= nil then
    GROUND:CharAnimateTurnTo(lombre, Direction.Down, 4)
    parler_accueil(lombre, 'Worried', 'Cette voix… On dirait Lyra, la Luxray !')
  end
  if ludicolo ~= nil then
    GROUND:CharAnimateTurnTo(ludicolo, Direction.Down, 4)
    parler_accueil(ludicolo, 'Worried', 'Ça venait du sud !')
  end
  GAME:WaitFrames(20)
  local luxray = CH('NewObject_9')
  local luxray_temporaire = luxray == nil
  local luxray_depart = nil
  if luxray ~= nil then
    luxray_depart = {x=luxray.Position.X, y=luxray.Position.Y, dir=luxray.Direction}
    AI:DisableCharacterAI(luxray)
    GROUND:TeleportTo(luxray, 800, 1328, Direction.Up)
  else
    luxray = habitant('Luxray_Alerte', 'luxray', Gender.Female, 800, 1328)
    if luxray.Data ~= nil then luxray.Data.Nickname = 'Lyra' end
  end
  -- La course commence hors du cadre et s'arrête avant le groupe.
  GROUND:MoveToPosition(luxray, 800, 1224, true, 2)
  GROUND:CharAnimateTurnTo(luxray, Direction.Up, 4)
  if SOUND ~= nil and SOUND.PlayBattleSE ~= nil then
    SOUND:PlayBattleSE('EVT_Emote_Sweating')
  end
  GROUND:CharSetEmote(luxray, 'sweating', 2)
  -- À l'arrivée, les proches cherchent Lyra du regard, en décalé.
  ecouter_scene(luxray, partenaire, hero, lombre, ludicolo, roserade, tyranocif_accueil, dracaufeu, machamp, miltank)
  GAME:WaitFrames(20)
  parler_accueil(luxray, 'Worried', 'Hah… Hah… S’il vous plaît… Mon petit !')
  GAME:WaitFrames(20)
  GROUND:CharTurnToCharAnimated(partenaire, luxray, 4)
  ecouter_scene(partenaire, luxray, hero, lombre, ludicolo, roserade, tyranocif_accueil, dracaufeu, machamp, miltank)
  parler_guide('Worried', 'Lyra ? Qu’est-ce qui s’est passé ?')
  GAME:WaitFrames(16)
  ecouter_scene(luxray, partenaire, hero, lombre, ludicolo, roserade, tyranocif_accueil, dracaufeu, machamp, miltank)
  GROUND:CharTurnToCharAnimated(luxray, partenaire, 4)
  parler_accueil(luxray, 'Worried', 'Nous étions ensemble… Il a glissé avant que je puisse le retenir !')
  parler_accueil(luxray, 'Sad', 'Mon petit Nilo est tombé dans un fossé. Je l’entends encore en bas…')
  GAME:WaitFrames(16)
  parler_accueil(luxray, 'Worried', 'J’ai essayé de descendre le rejoindre, mais le passage est trop dangereux. Je n’arrive pas jusqu’à lui…')
  GAME:WaitFrames(20)
  reagir_ville(temoins, hero, partenaire, 'shinx')
  GAME:WaitFrames(10)
  parler_accueil(luxray, 'Worried', 'La guilde… Je vous en prie, demandez à la guilde de venir nous aider !')
  GAME:WaitFrames(22)
  if lombre ~= nil then
    ecouter_scene(lombre, luxray, partenaire, hero, ludicolo, roserade, tyranocif_accueil, dracaufeu, machamp, miltank)
    GROUND:CharTurnToCharAnimated(lombre, luxray, 4)
    parler_accueil(lombre, 'Worried', 'Les membres de la guilde sont partis en expédition… Ils ne sont pas encore revenus.')
  end
  if ludicolo ~= nil then
    ecouter_scene(ludicolo, luxray, partenaire, hero, lombre, roserade, tyranocif_accueil, dracaufeu, machamp, miltank)
    GROUND:CharTurnToCharAnimated(ludicolo, luxray, 4)
    parler_accueil(ludicolo, 'Worried', 'On ne peut pas attendre leur retour…')
  end
  GAME:WaitFrames(20)
  local tyranocif = CH('NewObject_14')
  if tyranocif ~= nil then
    ecouter_scene(tyranocif, luxray, partenaire, hero, lombre, ludicolo, roserade, dracaufeu, machamp, miltank)
    GROUND:CharTurnToCharAnimated(tyranocif, luxray, 4)
    parler_accueil(tyranocif, 'Worried', 'Où est-ce que Nilo est tombé, Lyra ?', 'droite')
  end
  if dracaufeu ~= nil then
    ecouter_scene(dracaufeu, luxray, partenaire, hero, tyranocif, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(dracaufeu, luxray, 4)
    parler_accueil(dracaufeu, 'Normal', 'Est-ce que tu peux nous montrer le chemin ?', 'droite')
  end
  GAME:WaitFrames(16)
  ecouter_scene(luxray, partenaire, hero, tyranocif, dracaufeu, lombre, ludicolo, roserade, machamp, miltank)
  GROUND:CharTurnToCharAnimated(luxray, tyranocif or dracaufeu or partenaire, 4)
  parler_accueil(luxray, 'Worried', 'Oui ! Je vous indiquerai le chemin… Mais faites vite, je vous en prie !')
  GAME:WaitFrames(20)
  GROUND:CharTurnToCharAnimated(partenaire, luxray, 4)
  ecouter_scene(partenaire, luxray, hero, lombre, ludicolo, roserade, tyranocif, dracaufeu, machamp, miltank)
  parler_guide('Determined', 'On va l’aider ! Nous pouvons y aller, nous aussi !')
  geste_heros(hero, 'oui', partenaire)
  GAME:WaitFrames(16)
  if tyranocif ~= nil then
    ecouter_scene(tyranocif, dracaufeu, partenaire, hero, luxray, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(tyranocif, dracaufeu or partenaire, 4)
    parler_accueil(tyranocif, 'Normal', 'Dracaufeu… On pourrait reformer notre ancienne équipe, avec Alakazam.', 'droite')
  end
  if dracaufeu ~= nil then
    ecouter_scene(dracaufeu, tyranocif, partenaire, hero, luxray, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(dracaufeu, tyranocif or partenaire, 4)
    parler_accueil(dracaufeu, 'Normal', 'Oui. Tous les trois, nous avons déjà affronté bien des dangers.', 'droite')
  end
  -- Recentrer le groupe avant de préparer une entrée par la gauche.
  GAME:WaitFrames(30)
  -- 320 px de large : x=840 garde le point d'arrivée x=720 dans le plan,
  -- et place le départ x=648 à gauche du cadre (sprite à vérifier en jeu).
  GAME:MoveCamera(840, 1208, 45, false)
  GAME:WaitFrames(15)
  if alakazam ~= nil then
    -- Position préparée masquée, puis marche dans l'axe de la place.
    GROUND:TeleportTo(alakazam, 648, 1152, Direction.Right)
    GROUND:Unhide('NewObject_4')
    GROUND:MoveToPosition(alakazam, 720, 1152, false, 1.5)
    GROUND:CharAnimateTurnTo(alakazam, Direction.Right, 4)
    ecouter_scene(alakazam, tyranocif, dracaufeu, partenaire, hero, luxray, lombre, ludicolo, roserade, machamp, miltank)
    GAME:WaitFrames(30)
    parler_accueil(alakazam, 'Normal', 'Laisse donc ces jeunes y aller, mon vieil ami.')
    GAME:WaitFrames(30)
    parler_accueil(alakazam, 'Normal', 'Ils ont entendu Lyra et se sont proposés sans hésiter. Laissons-leur cette chance.')
    GAME:WaitFrames(16)
    ecouter_scene(partenaire, alakazam, hero, luxray, tyranocif, dracaufeu, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(partenaire, alakazam, 4)
    parler_guide('Determined', 'Nous ferons de notre mieux. Nilo ne restera pas seul !')
    GAME:WaitFrames(20)
    -- Lyra baisse un instant les yeux avant de remercier l'équipe.
    GROUND:CharAnimateTurnTo(luxray, Direction.Down, 4)
    GAME:WaitFrames(16)
    ecouter_scene(luxray, partenaire, hero, alakazam, lombre, ludicolo, roserade, tyranocif, dracaufeu, machamp, miltank)
    GROUND:CharTurnToCharAnimated(luxray, partenaire, 4)
    parler_accueil(luxray, 'Sad', 'Merci… Je vous en prie, ramenez mon petit.')
    GAME:WaitFrames(20)
    ecouter_scene(alakazam, partenaire, hero, luxray, tyranocif, dracaufeu, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(alakazam, partenaire, 4)
    parler_accueil(alakazam, 'Normal', 'Préparez-vous bien et écoutez les indications de Lyra. Nous resterons ici si vous avez besoin de nous.')
  else
    GAME:WaitFrames(20)
    ecouter_scene(luxray, partenaire, hero, tyranocif, dracaufeu, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(luxray, partenaire, 4)
    parler_accueil(luxray, 'Sad', 'Merci… Je vous en prie, ramenez mon petit.')
    ecouter_scene(partenaire, luxray, hero, tyranocif, dracaufeu, lombre, ludicolo, roserade, machamp, miltank)
    GROUND:CharTurnToCharAnimated(partenaire, luxray, 4)
    parler_guide('Determined', 'Nous ferons de notre mieux. Nilo ne restera pas seul !')
  end
  -- Lombre ne disparaît pas de l'échange une fois les aînés intervenus.
  if lombre ~= nil and lombre.EntEnabled ~= false then
    GAME:WaitFrames(12)
    ecouter_scene(lombre, luxray, partenaire, hero, ludicolo, roserade, tyranocif, dracaufeu, alakazam, machamp, miltank)
    GROUND:CharTurnToCharAnimated(lombre, luxray, 4)
    parler_accueil(lombre, 'Worried', 'Courage, Lyra. Nous pensons tous à Nilo.')
  end
  GAME:WaitFrames(30)
  -- Fin progressive de la tension ; aucune musique de victoire avant le sauvetage.
  if SOUND.FadeOutBGM ~= nil then SOUND:FadeOutBGM(90) end
  GAME:WaitFrames(60)
  -- Fondu de fin de cinématique : on ne voit jamais les habitants ni Alakazam
  -- ni Lyra repartir à reculons ou se téléporter à découvert.
  if GAME.FadeOut ~= nil then GAME:FadeOut(false, 30) end
  for _, depart in ipairs(avances) do
    local acteur = depart.acteur
    if acteur ~= nil and acteur.EntEnabled ~= false then
      GROUND:TeleportTo(acteur, depart.x, depart.y, depart.dir)
    end
  end
  if alakazam ~= nil then
    GROUND:Hide('NewObject_4')
    GROUND:TeleportTo(alakazam, 360, 1100, Direction.Down)
    GROUND:Unhide('NewObject_4')
  end
  if not luxray_temporaire and luxray_depart ~= nil then
    GROUND:TeleportTo(luxray, luxray_depart.x, luxray_depart.y, luxray_depart.dir)
  end
  -- Recentrage caméra et face-à-face silencieux sous le fondu avant réouverture.
  GAME:MoveCamera(0, 0, 1, true)
  pcall(function() GROUND:CharTurnToChar(partenaire, hero) end)
  pcall(function() GROUND:CharTurnToChar(hero, partenaire) end)
  -- Après un temps de silence, revenir au thème du quartier, sans superposition.
  GAME:WaitFrames(30)
  -- Ce drapeau ne crée pas de mission ni de donjon automatiquement.
  SV.Destiny.AlerteShinx = 'a_secourir'
  SV.Destiny.LuxrayAttente = 'place'
  SV.Destiny.VisiteVille = 'terminee'
  appliquer_recit(map)
  GAME:FadeIn(30)
  SOUND:PlayBGM('Treasure Town.ogg', false)
  se_faire_face_ville(partenaire, hero)
  parler_guide('Normal', 'On peut passer chez Zig et Zag pour les courses, puis chez Mado pour déposer les objets des Bois Perdus. Ce n’est pas obligatoire : rejoignons Lyra quand nous serons prêts.')
  UI:ResetSpeaker()
  retour_au_joueur(hero, partenaire)
end

local function position_partenaire_retour(x, y)
  local p = SV.Destiny.RetourBatimentPartenaire
  if p ~= nil and p.x == x and p.y == y then return p.px, p.py end
  return x-28, y
end

local function rediriger_ancienne_ville(map, hero, partenaire)
  if map == nil or hero == nil then return false end
  if changement_quartier then return true end
  -- Ancienne carte nord : rejoindre la carte fusionnée sans perdre la position.
  if map.AssetName == 'reverie_nord' then
    local x,y = hero.Position.X,hero.Position.Y
    local px,py = x-28,y
    local dir = 'Down'
    if partenaire ~= nil then px,py = partenaire.Position.X,partenaire.Position.Y end
    local ancien_passage = SV.Destiny.PassageQuartier
    if ancien_passage ~= nil then
      x,y,px,py,dir = ancien_passage.x,ancien_passage.y,ancien_passage.px,ancien_passage.py,ancien_passage.dir or 'Down'
    end
    if not case_libre(map,x,y) then return false end
    demander_quartier('reverie_centre',x,y,px,py,dir)
    return true
  end
  if map.AssetName ~= 'WaterfallVillageCapital' then return false end
  local x,y = hero.Position.X, hero.Position.Y
  local px,py = x-28,y
  if partenaire ~= nil then px,py = partenaire.Position.X,partenaire.Position.Y end
  if SV.Destiny.ArriveeVille == 'cafe' then
    x,y,px,py = 1080,1360,1052,1360
  elseif SV.Destiny.ArriveeVille == 'batiment' then
    x,y = SV.Destiny.RetourBatimentX or PLACE_X, SV.Destiny.RetourBatimentY or PLACE_Y
    px,py = position_partenaire_retour(x,y)
  elseif x == 0 and y == 0 then
    x,y,px,py = PLACE_X,PLACE_Y,PLACE_X-28,PLACE_Y
  end
  -- Ne pas déplacer une ancienne sauvegarde depuis une position déjà bloquée.
  if not case_libre(map,x,y) then return false end
  local destination = quartier_pour(x+8,y+8)
  -- Une ancienne sauvegarde à cheval sur une frontière reste sur la carte
  -- historique : ne jamais déplacer son héros à travers la rivière.
  for cx=math.floor(x/8),math.floor((x+15)/8) do
    for cy=math.floor(y/8),math.floor((y+15)/8) do
      if quartier_pour(cx*8+4,cy*8+4) ~= destination then return false end
    end
  end
  SV.Destiny.ArriveeVille = nil
  SV.Destiny.RetourBatimentPartenaire = nil
  demander_quartier(destination,x,y,px,py,'Down')
  return true
end

local function jouer_celebration_nilo(map, hero, partenaire)
  if map ~= nil and map.AssetName ~= 'WaterfallVillageCapital' and map.AssetName ~= 'reverie_centre' then
    return false
  end
  SV.Destiny = SV.Destiny or {}
  if SV.Destiny.CelebrationNilo ~= 'en_attente' then return false end

  -- Nettoyer les drapeaux de routage transitoire afin qu'ils ne rejouent pas plus tard.
  SV.Destiny.PassageQuartier = nil
  SV.Destiny.ArriveeVille = nil
  SV.Destiny.RetourBatimentPartenaire = nil

  GAME:CutsceneMode(true)
  UI:ResetSpeaker()

  -- Préparer les habitants présents sur la place centrale (x = 688..880, y = 1136..1216 libres d'obstacles)
  -- en mémorisant leur état exact pour tout restaurer sous écran noir à la fin.
  local sauvegardes_place = {}
  local foule = {}
  local comite = {
    {nom = 'NewObject_7',        x = 768, y = 1148, dir = Direction.Down},
    {nom = 'NewObject_8',        x = 800, y = 1144, dir = Direction.Down},
    {nom = 'Roserade_Fleuriste', x = 736, y = 1160, dir = Direction.DownRight or Direction.Down},
    {nom = 'NewObject_4',        x = 728, y = 1196, dir = Direction.Right or Direction.Down},
    {nom = 'NewObject_16',       x = 848, y = 1164, dir = Direction.DownLeft or Direction.Down},
    {nom = 'NewObject_14',       x = 864, y = 1196, dir = Direction.Left or Direction.Down},
    {nom = 'NewObject_12',       x = 712, y = 1172, dir = Direction.DownRight or Direction.Down},
    {nom = 'NewObject_15',       x = 832, y = 1148, dir = Direction.DownLeft or Direction.Down},
  }
  for _, spec in ipairs(comite) do
    local act = CH(spec.nom)
    if act ~= nil then
      local etait_actif = (act.EntEnabled ~= false)
      local ox = (act.Position and act.Position.X) or spec.x
      local oy = (act.Position and act.Position.Y) or spec.y
      local odir = act.Direction or Direction.Down
      table.insert(sauvegardes_place, {acteur = act, nom = spec.nom, x = ox, y = oy, dir = odir, actif = etait_actif})
      AI:DisableCharacterAI(act)
      if not etait_actif then pcall(function() GROUND:Unhide(spec.nom) end) end
      GROUND:TeleportTo(act, spec.x, spec.y, spec.dir)
      table.insert(foule, act)
    end
  end

  -- Famille réunie au centre de la place pour accueillir l'équipe.
  local lyra = habitant('Lyra_Celebration', 'luxray', Gender.Female, 792, 1184)
  if lyra ~= nil then
    if lyra.Data ~= nil then lyra.Data.Nickname = 'Lyra' end
    GROUND:TeleportTo(lyra, 792, 1184, Direction.Down)
    table.insert(foule, lyra)
  end
  local leo = habitant('Leo_Celebration', 'luxio', Gender.Male, 764, 1188)
  if leo ~= nil then
    if leo.Data ~= nil then leo.Data.Nickname = 'Léo' end
    GROUND:TeleportTo(leo, 764, 1188, Direction.Down)
    table.insert(foule, leo)
  end
  local nilo = habitant('Nilo_Celebration', 'shinx', Gender.Male, 816, 1192)
  if nilo ~= nil then
    if nilo.Data ~= nil then nilo.Data.Nickname = 'Nilo' end
    GROUND:TeleportTo(nilo, 816, 1192, Direction.Down)
    table.insert(foule, nilo)
  end

  -- Le duo arrive par l'allée sud (x = 784..816 libre sur y = 1224..1296).
  if hero ~= nil then
    hero.CollisionDisabled = true
    GROUND:TeleportTo(hero, 800, 1280, Direction.Up)
  end
  if partenaire ~= nil then
    AI:DisableCharacterAI(partenaire)
    GROUND:TeleportTo(partenaire, 784, 1288, Direction.Up)
  end

  local function orienter_auditoire(locuteur)
    if locuteur == nil then return end
    local regards = {}
    local cibles = {hero, partenaire, lyra, leo, nilo}
    for _, a in ipairs(foule) do table.insert(cibles, a) end
    local vus = {}
    for _, auditeur in ipairs(cibles) do
      if auditeur ~= nil and auditeur ~= locuteur and auditeur.EntEnabled ~= false and not vus[auditeur] then
        vus[auditeur] = true
        table.insert(regards, {auditeur, locuteur, (#regards % 5) * 6, 4})
      end
    end
    if #regards > 0 then
      UI:ResetSpeaker()
      cinematique.RegarderGroupe(regards)
    end
  end

  GAME:MoveCamera(800, 1200, 1, false)
  GAME:FadeIn(35)
  SOUND:PlayBGM('A Successful Rescue.ogg', true)
  GAME:WaitFrames(20)

  -- Marche d'entrée verticale pure sur l'allée sud, légèrement désynchronisée.
  local marche = {}
  if hero ~= nil then
    table.insert(marche, TASK:BranchCoroutine(function()
      GROUND:MoveToPosition(hero, 800, 1224, false, 1.5)
      GROUND:EntTurn(hero, Direction.Up)
    end))
  end
  if partenaire ~= nil then
    table.insert(marche, TASK:BranchCoroutine(function()
      GAME:WaitFrames(6)
      GROUND:MoveToPosition(partenaire, 784, 1232, false, 1.5)
      GROUND:EntTurn(partenaire, Direction.Up)
    end))
  end
  if #marche > 0 then TASK:JoinCoroutines(marche) end
  GAME:WaitFrames(15)

  -- Vague d'enthousiasme désynchronisée des habitants sur la place (happy / glowing sans SE d'exclamation).
  for idx, act in ipairs(foule) do
    local em = (idx % 2 == 0) and 'glowing' or 'happy'
    pcall(function() GROUND:CharSetEmote(act, em, 1) end)
    if idx % 3 == 0 then GAME:WaitFrames(5) end
  end
  GAME:WaitFrames(25)

  if leo ~= nil then
    orienter_auditoire(leo)
    cinematique.Dire(leo, 'Teary-Eyed', 'Nilo !! Lyra !! Vous voilà enfin rentrés tous ensemble !', 'standard')
    cinematique.Respirer(15)
  end

  if nilo ~= nil then
    orienter_auditoire(nilo)
    if SOUND ~= nil and SOUND.PlayBattleSE ~= nil then
      SOUND:PlayBattleSE('EVT_Emote_Startled')
    end
    pcall(function() GROUND:CharSetAnim(nilo, 'Hop', false) end)
    GAME:WaitFrames(20)
    pcall(function() GROUND:CharEndAnim(nilo) end)
    pcall(function() GROUND:CharSetEmote(nilo, 'happy', 1) end)
    GAME:WaitFrames(20)
    cinematique.Dire(nilo, 'Joyous', 'Papa ! Tout le monde ! Ils ont tenu tête à Kabutops tout au fond de la Fosse Cascade pour me ramener !', 'droite')
    cinematique.Respirer(15)
  end

  local lombre = CH('NewObject_7')
  local ludicolo = CH('NewObject_8')
  local roserade = CH('Roserade_Fleuriste')
  local alakazam = CH('NewObject_4')
  local dracaufeu = CH('NewObject_16')
  local tyranocif = CH('NewObject_14')

  if lombre ~= nil then
    orienter_auditoire(lombre)
    parler_accueil(lombre, 'Happy', 'Quel soulagement ! Toute la place retenait son souffle depuis votre départ !')
    cinematique.Respirer(12)
  end
  if ludicolo ~= nil then
    orienter_auditoire(ludicolo)
    parler_accueil(ludicolo, 'Joyous', 'Repousser un Kabutops jusqu’à la Fosse Cascade Fond… Bravo, quelle équipe formidable !', 'droite')
    cinematique.Respirer(12)
  end
  if roserade ~= nil then
    orienter_auditoire(roserade)
    parler_accueil(roserade, 'Happy', 'Revoir le sourire de Nilo illumine toute Réverie Town. Merci infiniment à vous deux !')
    cinematique.Respirer(15)
  end
  if tyranocif ~= nil then
    orienter_auditoire(tyranocif)
    parler_accueil(tyranocif, 'Happy', 'Hé hé ! Vous n’avez pas froid aux yeux, les jeunes. Même notre ancienne équipe n’aurait pas fait mieux !', 'droite')
    cinematique.Respirer(12)
  end
  if dracaufeu ~= nil then
    orienter_auditoire(dracaufeu)
    parler_accueil(dracaufeu, 'Happy', 'Vous avez agi avec un vrai cœur de secouristes.', 'droite')
    cinematique.Respirer(12)
  end
  if alakazam ~= nil then
    orienter_auditoire(alakazam)
    parler_accueil(alakazam, 'Happy', 'Je savais qu’on pouvait vous faire confiance. Réverie Town peut être fière de vous compter parmi les siens.')
    cinematique.Respirer(15)
  end

  if partenaire ~= nil then
    orienter_auditoire(partenaire)
    cinematique.Dire(partenaire, 'Happy', 'Merci à tous… On n’aurait jamais réussi sans se serrer les coudes jusqu’au bout !', 'standard')
    cinematique.Respirer(15)
  end

  if lyra ~= nil then
    orienter_auditoire(lyra)
    cinematique.Dire(lyra, 'Happy', 'Vous avez ramené Nilo sain et sauf… Merci du fond du cœur !', 'standard')
    cinematique.Respirer(15)
  end
  if nilo ~= nil then
    orienter_auditoire(nilo)
    cinematique.Dire(nilo, 'Joyous', 'Ouais ! Vous êtes incroyables ! Quand je serai grand, j’explorerai les donjons comme vous !', 'droite')
    cinematique.Respirer(15)
  end
  if lyra ~= nil then
    orienter_auditoire(lyra)
    cinematique.Dire(lyra, 'Happy', 'Acceptez ceci de la part de toute notre famille et des habitants. Et… si vous montez tout au nord vers la grande falaise, on dit que la Guilde s’intéresse aux jeunes équipes courageuses comme la vôtre !', 'standard')
  end
  UI:ResetSpeaker()
  if hero ~= nil then
    COMMON.GiftItem(hero, RogueEssence.Dungeon.InvItem('gummi_royal'))
  end

  SV.Destiny.CelebrationNilo = 'termine'
  SOUND:FadeOutBGM(30)
  GAME:FadeOut(false, 30)
  GAME:WaitFrames(30)

  -- Nettoyage et restauration invisibles sous écran noir (aucune téléportation à découvert).
  GROUND:RemoveCharacter('Lyra_Celebration')
  GROUND:RemoveCharacter('Leo_Celebration')
  GROUND:RemoveCharacter('Nilo_Celebration')
  for _, s in ipairs(sauvegardes_place) do
    GROUND:TeleportTo(s.acteur, s.x, s.y, s.dir)
    if not s.actif then pcall(function() GROUND:Hide(s.nom) end) end
  end
  if hero ~= nil then GROUND:TeleportTo(hero, 800, 1224, Direction.Down) end
  if partenaire ~= nil then GROUND:TeleportTo(partenaire, 776, 1224, Direction.Down) end
  appliquer_recit(map)
  itinerants.Installer(map,case_pnj_libre)
  GAME:MoveCamera(0, 0, 1, true)

  GAME:FadeIn(30)
  SOUND:PlayBGM('Treasure Town.ogg', true)
  retour_au_joueur(hero, partenaire)
  return true
end

local function entrer(map)
  SV.Destiny = SV.Destiny or {}
  if SV.Destiny.VisiteVille == 'en_route' then
    ville.Visite(map)
    if SV.Destiny.VisiteVille == 'terminee' then
      local hero = CH('PLAYER')
      rediriger_ancienne_ville(map, hero, partenaire_pour(hero))
    end
    return
  end
  local hero = CH('PLAYER')
  local partenaire = partenaire_pour(hero)
  if rediriger_ancienne_ville(map,hero,partenaire) then return end
  if jouer_celebration_nilo(map, hero, partenaire) then
    missions_reverie.NotifierRetour()
    return
  end
  local passage = SV.Destiny.PassageQuartier
  if passage ~= nil then
    SV.Destiny.PassageQuartier = nil
    local directions = {
      Up = Direction.Up,
      Down = Direction.Down,
      Left = Direction.Left or Direction.Down,
      Right = Direction.Right or Direction.Down,
    }
    local dir = directions[passage.dir] or Direction.Down
    if hero ~= nil then
      local x,y = case_proche(map, passage.x, passage.y)
      GROUND:TeleportTo(hero,x,y,dir)
    end
    if partenaire ~= nil then
      local x,y = case_proche(map, passage.px, passage.py)
      GROUND:TeleportTo(partenaire,x,y,dir)
    end
  elseif hero ~= nil and hero.Position.X == 0 and hero.Position.Y == 0 then
    GROUND:TeleportTo(hero, PLACE_X, PLACE_Y, Direction.Up)
  end
  if SV.Destiny.ArriveeVille == 'cafe' or SV.Destiny.ArriveeVille == 'batiment' then
    local arrivee_x, arrivee_y = 1080,1360
    if SV.Destiny.ArriveeVille == 'batiment' then
      arrivee_x = SV.Destiny.RetourBatimentX or PLACE_X
      arrivee_y = SV.Destiny.RetourBatimentY or PLACE_Y
    end
    local retour_batiment = SV.Destiny.ArriveeVille == 'batiment'
    SV.Destiny.ArriveeVille = nil
    if hero ~= nil then GROUND:TeleportTo(hero, arrivee_x, arrivee_y, Direction.Down) end
    if partenaire ~= nil then
      local px,py = position_partenaire_retour(arrivee_x,arrivee_y)
      if not retour_batiment then px,py = arrivee_x-28,arrivee_y end
      GROUND:TeleportTo(partenaire, px, py, Direction.Down)
    end
    SV.Destiny.RetourBatimentPartenaire = nil
  end
  appliquer_recit(map)
  itinerants.Installer(map,case_pnj_libre)
  GAME:FadeIn(20)
  SOUND:PlayBGM('Treasure Town.ogg', true)
  retour_au_joueur(hero, partenaire)
  missions_reverie.NotifierRetour()
end

function ville.Enter(map) entrer(map) end
function ville.GameSave(map) end
-- Une sauvegarde au sol contient parfois l'ancienne instance de 4 000 px.
-- La recharger une fois depuis le jeu, sans toucher aux états des maisons.
local function migrer_bord_sud(map)
  if map == nil or map.Width ~= 200 or map.Height == nil
      or not (quartiers_reverie[map.AssetName] or map.AssetName == 'WaterfallVillageCapital') then return false end
  local hero = CH('PLAYER')
  if hero == nil then return false end
  local x,y = hero.Position.X,hero.Position.Y
  local partenaire = partenaire_pour(hero)
  local px,py = x-24,y
  if partenaire ~= nil then px,py = partenaire.Position.X,partenaire.Position.Y end
  local limite = 2968 -- début de la rangée de bordure infranchissable
  if map.Height <= 372 and y+16 <= limite and py+16 <= limite then return false end
  local destination = secteur_fusion(map.AssetName)
  if y+16 > limite then
    -- À la sortie du pont central, du même côté de la rivière que la forêt.
    x,y,px,py = 688,2896,688,2920
    destination = 'reverie_residentiel'
  elseif py+16 > limite then
    px,py = x,y-24
  end
  local dir = hero.Direction == Direction.Up and 'Up' or 'Down'
  demander_quartier(destination,x,y,px,py,dir)
  return true
end

function ville.GameLoad(map)
  reinitialiser_ambiance()
  itinerants.AnnulerDuelInterrompu()
  if migrer_bord_sud(map) then return end
  meteo_reverie.Appliquer(map)
  entree_batiment_en_cours = false
  -- Une ancienne sauvegarde peut contenir l'ancienne instance du centre :
  -- le moteur initialise l'instance sauvegardée avant cet événement. Une
  -- entrée normale recharge la carte publiée et ses personnages d'origine.
  -- Cette migration ne s'applique qu'au chargement, jamais aux visites normales.
  if map ~= nil and map.AssetName == 'reverie_centre' then
    local ancien_masque = map:GetObstacle(15,101) ~= 0
    local habitants_manquants = map:GetMapChar('NewObject_6') == nil
      or map:GetMapChar('Doyen') == nil or map:GetMapChar('Drifloon') == nil
    if ancien_masque or habitants_manquants then
      SV.Destiny = SV.Destiny or {}
      local hero = CH('PLAYER')
      if hero ~= nil then
        local partenaire = partenaire_pour(hero)
        local x,y = hero.Position.X,hero.Position.Y
        local px,py = x-28,y
        if partenaire ~= nil then px,py = partenaire.Position.X,partenaire.Position.Y end
        local dir = hero.Direction == Direction.Up and 'Up' or 'Down'
        local passage = SV.Destiny.PassageQuartier
        if passage ~= nil then
          x,y,px,py,dir = passage.x,passage.y,passage.px,passage.py,passage.dir or 'Down'
        end
        demander_quartier('reverie_centre',x,y,px,py,dir)
        return
      end
    end
  end
  installer_portes(map)
  installer_comptoirs(map)
  installer_luxray_attente(map)
  nommer_habitants(map)
  if SV == nil or SV.Destiny == nil or SV.Destiny.VisiteVille ~= 'terminee' then
    placer_duo_entree_ville()
  end
  placer_marchands_aux_comptoirs()
  if CH('NewObject_4') ~= nil then GROUND:Unhide('NewObject_4') end
  entrer(map)
end
function ville.Exit(map)
  itinerants.Quitter()
  reinitialiser_ambiance()
  vie_ville_activee = false
end
local tic_ambiance, controle_libre
function ville.Update(map, time)
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MomentScenario ~= nil
      and SV.Destiny.MomentScenario ~= SV.Destiny.MomentReverie then
    meteo_reverie.Appliquer(map)
  end
  tic_ambiance()
  itinerants.Update(vie_ville_activee and controle_libre())
end


-- Activités muettes, locales, sans déplacer les comptoirs ni ouvrir de boîte de
-- dialogue. Les répondants sont revalidés : un menu peut s'ouvrir entre les gestes.
local gestes_de_quartier = {
  {'Roserade_Fleuriste', 'happy'},  -- la place
  {'Cradopaud_Pecheur', 'question'}, -- à l'affût sur la berge
  {'Magneton_Garde', 'exclaim'},    -- le pont
  {'Goinfrex_Voyageur', 'happy'},   -- devant le Café
  {'Kecleon', 'happy'}, {'Kecleon_Violet', 'glowing'},
  {'NewObject_24', 'exclaim'}, {'NewObject_3', 'glowing'},
  {'Bellossom_Boutique', 'happy'}, {'Kangourex', 'happy'},
}

local function voisin_disponible(nom, joueur)
  local a = CH(nom)
  if a == nil or a.EntEnabled == false or a.IsInteracting then return nil end
  local pos, centre = a.Position, joueur.Position
  if math.abs(pos.X - centre.X) > 128 or math.abs(pos.Y - centre.Y) > 86 then return nil end
  return a
end

local function proches(a, b)
  return math.abs(a.Position.X - b.Position.X) <= 88 and math.abs(a.Position.Y - b.Position.Y) <= 72
end

controle_libre = function()
  local sauvegarde = _DATA and _DATA.Save
  if not sauvegarde or sauvegarde.CutsceneMode then return false end
  local menu = RogueEssence.Menu and RogueEssence.Menu.MenuManager
  return menu == nil or menu.Instance == nil or menu.Instance.MenuCount == 0
end

tic_ambiance = function()
  if not vie_ville_activee then return end
  horloge_ambiance = horloge_ambiance + 1
  local due = reponse_ambiante and reponse_ambiante.quand or prochain_geste_ambiance
  if horloge_ambiance < due then return end
  local joueur = CH('PLAYER')
  if not controle_libre() or joueur == nil or joueur.EntEnabled == false or joueur.IsInteracting then
    reponse_ambiante = nil
    prochain_geste_ambiance = horloge_ambiance + 90
    return
  end

  if reponse_ambiante ~= nil then
    local r = reponse_ambiante
    local a, b = voisin_disponible(r.a, joueur), voisin_disponible(r.b, joueur)
    if a ~= nil and b ~= nil and proches(a, b) then
      GROUND:CharTurnToChar(b, a)
      GROUND:CharSetEmote(b, r.emote, 1)
    end
    reponse_ambiante = nil
    return
  end

  local total = #paires_discussion + #gestes_de_quartier
  local alerte = SV and SV.Destiny and SV.Destiny.AlerteShinx == 'a_secourir'
  for offset = 0, total - 1 do
    local i = (rotation_ambiance + offset) % total + 1
    if i <= #paires_discussion then
      local paire = paires_discussion[i]
      local a, b = voisin_disponible(paire[1], joueur), voisin_disponible(paire[2], joueur)
      if a ~= nil and b ~= nil and proches(a, b) and not (alerte and paire[2] == 'NewObject_9') then
        GROUND:CharTurnToChar(a, b)
        local demande = (i + jour_actuel()) % 2 == 0
        GROUND:CharSetEmote(a, demande and 'question' or 'happy', 1)
        reponse_ambiante = {a=paire[1], b=paire[2], emote=demande and 'happy' or 'glowing',
          quand=horloge_ambiance + 30}
        rotation_ambiance, prochain_geste_ambiance = i, horloge_ambiance + 360
        return
      end
    else
      local geste = gestes_de_quartier[i - #paires_discussion]
      local a = voisin_disponible(geste[1], joueur)
      if a ~= nil then
        -- Un marchand conserve l'orientation et l'animation de son service.
        GROUND:CharSetEmote(a, geste[2], 1)
        rotation_ambiance, prochain_geste_ambiance = i, horloge_ambiance + 360
        return
      end
    end
  end
  prochain_geste_ambiance = horloge_ambiance + 60
end

function ville.SortieCarrefour_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  -- Le premier trajet scénarisé et la visite guidée restent inchangés.
  if SV.Destiny == nil or SV.Destiny.VisiteVille ~= 'terminee' then return end
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  GAME:FadeOut(false, 20)
  GAME:EnterGroundMap('reverie', 'crossroadreverietown2', 'entree_ville')
end

-- Zones de donjon publiées et raccordées par Destiny depuis Réverie Town.
local destinations_reverie = {'lost_wood', 'grotte_verdoyante'}

local function missions_par_donjon()
  local dests = {}
  if SV.TakenBoard ~= nil then
    for i = 1, 8 do
      local mission = SV.TakenBoard[i]
      if mission ~= nil and mission.Taken and mission.Zone ~= nil and mission.Zone ~= '' then
        dests[mission.Zone] = true
      end
    end
  end
  local mission = missions_reverie.Actuelle()
  if mission ~= nil and mission.Etat == 'en_cours' then dests[mission.Zone] = true end
  return dests
end

function ville.SortieExplorationE2_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  SV.Destiny = SV.Destiny or {}
  -- Le retour des Bois Perdus a déjà été accompli dans l'histoire.
  if SV.Destiny.RetourAccompli and not GAME:DungeonUnlocked('lost_wood') then
    GAME:UnlockDungeon('lost_wood')
  end
  if (SV.Destiny.GrotteVerdoyanteBossVaincu or SV.Destiny.AlerteShinx == 'termine') and not GAME:DungeonUnlocked('grotte_verdoyante') then
    GAME:UnlockDungeon('grotte_verdoyante')
  end
  if SV.Destiny.AlerteShinx == 'a_secourir' and SV.Destiny.DepartShinxAccepte then
    UI:ResetSpeaker()
    UI:BeginChoiceMenu('Choisir une destination', {
      STRINGS:Format('\\uE111 ') .. 'Fosse Cascade', 'Autres donjons', 'Retour',
    }, 1, 3)
    UI:WaitForChoice()
    local selection = UI:ChoiceResult()
    if selection == 1 then
      if not GAME:DungeonUnlocked('grotte_verdoyante') then
        GAME:UnlockDungeon('grotte_verdoyante')
      end
      SV.Destiny.ExplorationReverie = true
      SOUND:FadeOutBGM(20)
      GAME:FadeOut(false, 20)
      GAME:EnterZone('grotte_verdoyante', -1, 0, 0)
      return
    elseif selection ~= 2 then
      return
    end
  end
  local missions = missions_par_donjon()
  local histoire = SV.Destiny.DonjonHistoireCourant
  if histoire == nil and SV.ChapterProgression ~= nil then
    histoire = SV.ChapterProgression.CurrentStoryDungeon
  end
  local destinations = {}
  for _, id in ipairs(destinations_reverie) do
    if GAME:DungeonUnlocked(id) then
      local resume = _DATA.DataIndices[RogueEssence.Data.DataManager.DataType.Zone]:Get(id)
      local titre = resume:GetColoredName()
      local libelle = titre
      if id == histoire then
        libelle = STRINGS:Format('\\uE111 ') .. titre
      elseif missions[id] then
        libelle = STRINGS:Format('\\uE10F ') .. titre
      end
      table.insert(destinations, {Name=libelle, Title=titre, Dest=RogueEssence.Dungeon.ZoneLoc(id, 0, 0, 0), Id=id})
    end
  end
  UI:ResetSpeaker()
  if #destinations == 0 then
    UI:WaitShowDialogue('Aucun donjon accessible pour le moment.')
    return
  end
  UI:DestinationMenu(destinations, 1)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == nil or destinations[choix] == nil then return end
  local destination = destinations[choix]
  UI:ChoiceMenuYesNo('Partir vers ' .. destination.Title .. ' ?', true)
  UI:WaitForChoice()
  if not UI:ChoiceResult() then return end
  SV.Destiny.ExplorationReverie = true
  SOUND:FadeOutBGM(20)
  GAME:FadeOut(false, 20)
  if destination.Id == 'grotte_verdoyante' then
    GAME:EnterZone('grotte_verdoyante', -1, 0, 0)
  else
    GAME:EnterDungeon(destination.Id, 0, 0, 0, RogueEssence.Data.GameProgress.DungeonStakes.Risk, true, false)
  end
end

function ville.TableauReverieNord_Action(obj, activator) missions_reverie.OuvrirTableau() end
function ville.TableauReverieCentre_Action(obj, activator) missions_reverie.OuvrirTableau() end

function ville.PorteCafeSpinda_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  if entree_batiment_en_cours then return end
  entree_batiment_en_cours = true
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  GAME:FadeOut(false, 20)
  GAME:EnterZone('town02_waterfallvillage', -1, 2, 0)
end

-- Guilde Cliff v5.9 : depuis le grand escalier nord, rejoint directement la
-- variante guilde_cliff_* synchronisée avec le moment de Réverie Town.
function ville.PorteGuildeNord_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  if entree_batiment_en_cours then return end
  SV.Destiny = SV.Destiny or {}
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  local index = meteo_reverie.IndexGuilde()
  entree_batiment_en_cours = true
  SV.Destiny.RetourBatimentX = 776
  SV.Destiny.RetourBatimentY = 48
  SV.Destiny.RetourBatimentPartenaire = {x=776, y=48, px=748, py=48}
  GAME:FadeOut(false, 20)
  GAME:EnterZone('town02_waterfallvillage', -1, index, 0)
end

-- Falaise du Promontoire : depuis le chemin est vers Forgelina
-- (reverie_centre), rejoint la variante synchronisée avec le moment de Réverie.
function ville.SortieFalaisePromontoire_Touch(obj, activator)
  if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
  if entree_batiment_en_cours then return end
  entree_batiment_en_cours = true
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  SV.Destiny = SV.Destiny or {}
  GAME:FadeOut(false, 20)
  GAME:EnterZone('falaise_promontoire', -1, meteo_reverie.IndexPromontoire(), 0)
end

for _, porte_def in ipairs(portes_batiments) do
  local porte = porte_def
  local function entrer_batiment()
    if entree_batiment_en_cours then return end
    entree_batiment_en_cours = true
    if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.RetourBatimentX = porte.retour_x
    SV.Destiny.RetourBatimentY = porte.retour_y
    SV.Destiny.RetourBatimentPartenaire = {x=porte.retour_x, y=porte.retour_y, px=porte.partenaire_x or porte.retour_x-28, py=porte.partenaire_y or porte.retour_y}
    GAME:FadeOut(false, 20)
    GAME:EnterGroundMap('town02_waterfallvillage', porte.interieur, porte.marqueur)
  end
  if porte.contact_x ~= nil then
    ville[porte.nom .. '_Touch'] = function(obj, activator)
      if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
      entrer_batiment()
    end
  else
    -- Les deux associations des tentes sont conservées à titre historique,
    -- sans les rendre automatiques avant confirmation de leur destination.
    ville[porte.nom .. '_Action'] = function(obj, activator)
      UI:ResetSpeaker()
      UI:ChoiceMenuYesNo('Entrer : ' .. porte.titre .. ' ?', true)
      UI:WaitForChoice()
      if UI:ChoiceResult() then entrer_batiment() end
    end
  end
end

-- Interagir devant un comptoir revient à s’adresser au marchand posté
-- derrière : même dialogue et même service que l’Action du personnage.
for _, comptoir_def in ipairs(comptoirs) do
  local comptoir = comptoir_def
  ville[comptoir.nom .. '_Action'] = function(obj, activator)
    local marchand = CH(comptoir.marchand)
    local action = ville[comptoir.marchand .. '_Action']
    if marchand ~= nil and action ~= nil then action(marchand, activator) end
  end
end

-- Les résidents et les comptoirs partagent la chronique. L'Action du
-- marchand poursuit ensuite son menu habituel, même après une saynète.
local function reaction_actualite(personnage, nom)
  return saynetes_reverie.Reagir(SV and SV.Destiny, nom, personnage, marchands_fixes[nom], case_pnj_libre)
end

-- Les habitants sont visibles pendant la visite et restent utilisables après.
-- Kangourex ne garde que les objets : dépôt et retrait, jamais l'argent.
-- La banque est assurée par Gimmighoul (NewObject_3), plus bas.
function ville.Kangourex_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'Kangourex')
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Bienvenue, mes petits. Je garde vos objets bien au sec, loin des donjons.')
  while true do
    UI:SetSpeaker(personnage)
    UI:SetSpeakerEmotion('Normal')
    UI:BeginChoiceMenu('Souhaitez-vous déposer ou retirer des objets ?', {
      'Déposer des objets', 'Retirer des objets', 'Quitter',
    }, 1, 3)
    UI:WaitForChoice()
    local choix = UI:ChoiceResult()
    if choix == 1 then
      UI:ResetSpeaker()
      UI:StorageMenu()
      UI:WaitForChoice()
    elseif choix == 2 then
      UI:ResetSpeaker()
      UI:WithdrawMenu()
      UI:WaitForChoice()
    else
      break
    end
  end
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Vos affaires vous attendront ici. Revenez quand vous voulez.')
  UI:ResetSpeaker()
  terminer_dialogue(personnage, 'Kangourex')
end

-- L’étal de Joliflor conserve son assortiment et son fonctionnement.
local assortiments_bellossom = {
  {{id = 'gummi_green', prix = 350}, {id = 'gummi_blue', prix = 350}, {id = 'berry_sitrus', prix = 150}},
  {{id = 'gummi_yellow', prix = 350}, {id = 'food_apple_big', prix = 100}, {id = 'seed_sleep', prix = 250}},
  {{id = 'gummi_royal', prix = 750}, {id = 'seed_warp', prix = 250}, {id = 'food_apple_perfect', prix = 500}},
}

-- Stock du jour, persisté dans la sauvegarde : les achats épuisent l'étal,
-- et la sieste au café Spinda fait passer à l'assortiment suivant.
local function stock_kecleon(cle, assortiments, decalage)
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.StocksKecleon = SV.Destiny.StocksKecleon or {}
  local jour = SV.Destiny.JourneeVille or 0
  local stock = SV.Destiny.StocksKecleon[cle]
  if stock == nil or stock.Jour ~= jour then
    stock = {Jour = jour, Articles = {}}
    local assortiment = assortiments[((jour + decalage) % #assortiments) + 1]
    for _, article in ipairs(assortiment) do
      table.insert(stock.Articles, {Index = article.id, Amount = 1, Price = article.prix})
    end
    SV.Destiny.StocksKecleon[cle] = stock
  end
  return stock
end

local function ouvrir_boutique(personnage, cle, assortiments, decalage, accueil)
  local stock = stock_kecleon(cle, assortiments, decalage)
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue(accueil)
  UI:WaitShowDialogue('Mon assortiment change chaque jour. Après une sieste au café Spinda, revenez voir le nouvel étal !')
  while true do
    UI:SetSpeaker(personnage)
    if #stock.Articles == 0 then
      UI:WaitShowDialogue('Mon étal du jour est épuisé. Revenez demain !')
      break
    end
    local catalogue = {}
    for _, article in ipairs(stock.Articles) do
      table.insert(catalogue, {
        Item = RogueEssence.Dungeon.InvItem(article.Index, false, article.Amount),
        Price = article.Price,
      })
    end
    UI:ShopMenu(catalogue)
    UI:WaitForChoice()
    local panier = UI:ChoiceResult()
    if panier == nil or #panier == 0 then break end
    UI:SetSpeaker(personnage)
    if GAME:GetPlayerBagCount() >= GAME:GetPlayerBagLimit() then
      UI:WaitShowDialogue('Votre sac est plein. Faites un peu de place avant de revenir.')
    else
      local total = 0
      for ii = 1, #panier do total = total + catalogue[panier[ii]].Price end
      if total > GAME:GetPlayerMoney() then
        UI:WaitShowDialogue('Il vous manque un peu d’argent pour tout cela.')
      else
        UI:ChoiceMenuYesNo('Acheter pour ' .. total .. ' Poké ?', false)
        UI:WaitForChoice()
        if UI:ChoiceResult() then
          GAME:RemoveFromPlayerMoney(total)
          for ii = 1, #panier do
            local objet = catalogue[panier[ii]].Item
            GAME:GivePlayerItem(objet.ID, objet.Amount, false)
          end
          for ii = #panier, 1, -1 do table.remove(stock.Articles, panier[ii]) end
          SOUND:PlayBattleSE('DUN_Money')
          UI:SetSpeaker(personnage)
          UI:WaitShowDialogue('Merci ! Prenez soin de vous sur les chemins.')
        end
      end
    end
  end
  UI:ResetSpeaker()
end

function ville.Kecleon_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'Kecleon')
  boutiques_kecleon.Ouvrir(personnage, 'vert')
  terminer_dialogue(personnage, 'Kecleon')
end

function ville.Kecleon_Violet_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'Kecleon_Violet')
  boutiques_kecleon.Ouvrir(personnage, 'violet')
  terminer_dialogue(personnage, 'Kecleon_Violet')
end

function ville.Bellossom_Boutique_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'Bellossom_Boutique')
  local alerte = SV and SV.Destiny and SV.Destiny.AlerteShinx == 'a_secourir'
  ouvrir_boutique(personnage, 'bellossom', assortiments_bellossom, 2,
    alerte and 'Faites provision avant de partir vers la Fosse Cascade.'
      or 'Bienvenue ! Mes gelées, baies et graines aromatiques vous donneront du cœur à l’aventure.')
  terminer_dialogue(personnage, 'Bellossom_Boutique')
end

-- Banque de Réverie Town : Mordudor sert les clients à son comptoir.
function ville.NewObject_3_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'NewObject_3')
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Des pièces, des pièces ! Je peux garder votre argent dans mon coffre et vous le rendre au Poké près.')
  UI:ResetSpeaker()
  UI:BankMenu()
  UI:WaitForChoice()
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Normal')
  UI:WaitShowDialogue('Votre trésor est compté. Mado garde les objets ; moi, je veille sur les Poké.')
  UI:ResetSpeaker()
  terminer_dialogue(personnage, 'NewObject_3')
end

local function dialogue_simple(personnage, repliques)
  for _, replique in ipairs(repliques) do
    UI:SetSpeaker(personnage)
    UI:SetSpeakerEmotion(replique[1])
    UI:WaitShowDialogue(replique[2])
  end
  UI:ResetSpeaker()
end

local function regarder_face_a_face(a, b)
  if a == nil or b == nil or a == b then return end
  if TASK ~= nil and TASK.BranchCoroutine ~= nil and TASK.JoinCoroutines ~= nil then
    local t1 = TASK:BranchCoroutine(function() tourner_vers(a, b) end)
    local t2 = TASK:BranchCoroutine(function()
      if GAME ~= nil and GAME.WaitFrames ~= nil then GAME:WaitFrames(6) end
      tourner_vers(b, a)
    end)
    TASK:JoinCoroutines({t1, t2})
  else
    tourner_vers(a, b)
    tourner_vers(b, a)
  end
end

local function conversation(acteurs, repliques)
  -- Les deux partenaires de discussion restent animés même lorsqu'un seul parle,
  -- et se regardent mutuellement à chaque prise de parole.
  for i = 1, 2 do
    local acteur = acteurs[i]
    if acteur ~= nil then GROUND:CharSetAnim(acteur, 'Idle', true) end
  end
  for _, replique in ipairs(repliques) do
    local idx = replique[1]
    local acteur = acteurs[idx]
    local autre = acteurs[3 - idx]
    if acteur ~= nil then
      regarder_face_a_face(autre, acteur)
      UI:SetSpeaker(acteur)
      UI:SetSpeakerEmotion(replique[2])
      UI:WaitShowDialogue(replique[3])
    end
  end
  UI:ResetSpeaker()
  for i = 1, 2 do
    local acteur = acteurs[i]
    if acteur ~= nil then GROUND:CharEndAnim(acteur) end
  end
end

-- Alakazam : réapprendre une capacité oubliée (250 Poké) ou en oublier une
-- (gratuit), avec les menus natifs utilisés par le tuteur de PMDO.
local function alakazam_se_souvenir(personnage)
  local prix = 250
  if GAME:GetPlayerMoney() < prix then
    UI:SetSpeaker(personnage)
    UI:WaitShowDialogue('Il vous faut ' .. prix .. ' Poké pour éveiller un souvenir. Revenez quand votre bourse sera prête, elle aussi.')
    return
  end
  local etat, membre, capacite = 0, nil, ''
  while etat > -1 do
    if etat == 0 then
      UI:SetSpeaker(personnage)
      UI:WaitShowDialogue('Qui doit se souvenir d’une capacité ?')
      local choisi = AssemblySelectMenu.run(function(m) return GAME:CanRelearn(m) end, false)
      if choisi ~= nil then membre, etat = choisi, 1 else etat = -1 end
    elseif etat == 1 then
      UI:SetSpeaker(personnage)
      UI:WaitShowDialogue('Quelle capacité ' .. membre:GetDisplayName(true) .. ' doit-il retrouver ?')
      local resultat = SkillSelectMenu.runRelearnMenu(membre)
      if resultat ~= '' then capacite, etat = resultat, 2 else etat = 0 end
    else
      local entree = _DATA:GetSkill(capacite)
      local appris = COMMON.LearnMoveFlow(membre, capacite,
        membre:GetDisplayName(true) .. ' doit oublier une capacité pour retrouver celle-ci.')
      if appris then
        SOUND:PlayBattleSE('DUN_Money')
        GAME:RemoveFromPlayerMoney(prix)
        UI:SetSpeaker(personnage)
        UI:WaitShowDialogue('Concentrez-vous… laissez le geste remonter, comme un rêve que l’on rattrape au réveil.')
        SOUND:PlayFanfare('Fanfare/LearnSkill')
        UI:WaitShowDialogue(membre:GetDisplayName(true) .. ' se souvient de ' .. entree:GetIconName() .. ' !')
        etat = -1
      else
        etat = 1
      end
    end
  end
end

local function alakazam_oublier(personnage)
  local etat, membre = 0, nil
  while etat > -1 do
    if etat == 0 then
      UI:SetSpeaker(personnage)
      UI:WaitShowDialogue('Qui doit oublier une capacité ?')
      local choisi = AssemblySelectMenu.run(function(m) return GAME:CanForget(m) end, false)
      if choisi ~= nil then
        membre, etat = choisi, 1
        UI:SetSpeaker(personnage)
        UI:WaitShowDialogue('Quelle capacité ' .. membre:GetDisplayName(true) .. ' doit-il laisser partir ?')
      else
        etat = -1
      end
    else
      UI:ForgetMenu(membre)
      UI:WaitForChoice()
      local resultat = UI:ChoiceResult()
      if resultat > -1 then
        local capacite = GAME:GetCharacterSkill(membre, resultat)
        local entree = _DATA:GetSkill(capacite)
        GAME:ForgetSkill(membre, resultat)
        UI:SetSpeaker(personnage)
        UI:WaitShowDialogue('Voilà… un geste s’efface, et l’esprit respire.')
        SOUND:PlayFanfare('Fanfare/LearnSkill')
        UI:WaitShowDialogue(membre:GetDisplayName(true) .. ' a oublié ' .. entree:GetIconName() .. '.')
        etat = -1
      else
        etat = 0
      end
    end
  end
end

function ville.NewObject_4_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'NewObject_4')
  dialogue_simple(personnage, {
    {'Normal', 'Une capacité oubliée n’est pas effacée : elle dort dans la mémoire du corps, en attendant un déclic.'},
  })
  UI:SetSpeaker(personnage)
  UI:BeginChoiceMenu('Puis-je vous aider ? Se souvenir coûte 250 Poké ; oublier est gratuit.', {
    'Se souvenir (250 Poké)', 'Oublier une capacité', 'Quitter',
  }, 1, 3)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == 1 then alakazam_se_souvenir(personnage)
  elseif choix == 2 then alakazam_oublier(personnage) end
  UI:ResetSpeaker()
  terminer_dialogue(personnage, 'NewObject_4')
end

-- Ouverture façon Tinkaton : elle se retourne vers le fond de son échoppe
-- extérieure, abat son marteau sur les boîtes, puis revient face au client.
-- Son Attack dure 36 ticks et sa frame d'impact (HitFrame 3) commence au
-- tick 16 : l'explosion et le tremblement d'écran natif PMDO (amplitude 12,
-- 30 ticks, celle de l'expertise de base) partent exactement à cet instant.
local function frapper_boites_forgelina(personnage)
  if personnage == nil then return end
  UI:ResetSpeaker()
  GROUND:CharAnimateTurnTo(personnage, Direction.Up, 4)
  GROUND:CharSetAnim(personnage, 'Attack', false)
  GAME:WaitFrames(16)
  GROUND:MoveScreen(RogueEssence.Content.ScreenMover(0, 12, 30))
  SOUND:PlayBattleSE('DUN_Explosion')
  GAME:WaitFrames(20)
  GROUND:CharEndAnim(personnage)
  GROUND:CharAnimateTurnTo(personnage, Direction.Down, 4)
end

-- Tinkaton : ouvrir les boîtes au trésor (150 Poké par boîte), avec le menu
-- natif d'expertise de PMDO.
function ville.NewObject_24_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  reaction_actualite(personnage, 'NewObject_24')
  local prix = 150
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Une boîte récalcitrante ? Rien ne résiste longtemps à mon marteau… ni à un peu de patience.')
  while true do
    UI:SetSpeaker(personnage)
    UI:SetSpeakerEmotion('Normal')
    UI:BeginChoiceMenu('J’ouvre vos boîtes pour ' .. prix .. ' Poké pièce. Que faire ?', {
      'Ouvrir des boîtes', 'Explications', 'Quitter',
    }, 1, 3)
    UI:WaitForChoice()
    local choix = UI:ChoiceResult()
    if choix == 3 then
      break
    elseif choix == 2 then
      UI:WaitShowDialogue('Les explorateurs rapportent des boîtes scellées des donjons. Personne ne sait ce qu’elles contiennent avant ouverture.')
      UI:WaitShowDialogue('Choisissez vos boîtes, je m’occupe de la serrure. Le contenu vous revient, bien entendu.')
    else
      if GAME:GetPlayerBagCount() + GAME:GetPlayerEquippedCount() == 0 then
        UI:WaitShowDialogue('Votre sac est vide. Rapportez-moi une boîte d’un donjon, et nous verrons ce qu’elle cache.')
      else
        UI:WaitShowDialogue('Montrez-moi les boîtes à ouvrir.')
        UI:AppraiseMenu()
        UI:WaitForChoice()
        local panier = UI:ChoiceResult()
        if panier ~= nil and #panier > 0 then
          local total = #panier * prix
          if total > GAME:GetPlayerMoney() then
            UI:SetSpeaker(personnage)
            UI:WaitShowDialogue('Il vous manque des Poké pour ouvrir tout cela. Choisissez moins de boîtes, ou revenez plus riche.')
          else
            UI:SetSpeaker(personnage)
            UI:ChoiceMenuYesNo('Ouvrir ' .. #panier .. ' boîte(s) pour ' .. total .. ' Poké ?', false)
            UI:WaitForChoice()
            if UI:ChoiceResult() then
              local tresor = {}
              for ii = #panier, 1, -1 do
                local boite
                if panier[ii].IsEquipped then
                  boite = GAME:GetPlayerEquippedItem(panier[ii].Slot)
                  GAME:TakePlayerEquippedItem(panier[ii].Slot, true)
                else
                  boite = GAME:GetPlayerBagItem(panier[ii].Slot)
                  GAME:TakePlayerBagItem(panier[ii].Slot, true)
                end
                local objet_cache = boite.HiddenValue
                local entree = _DATA:GetItem(objet_cache)
                table.insert(tresor, {
                  Box = boite,
                  Item = RogueEssence.Dungeon.InvItem(objet_cache, false, entree.MaxStack),
                })
                if entree.Rarity > 0 and SV.unlocked_trades ~= nil then
                  SV.unlocked_trades[objet_cache] = true
                end
              end
              SOUND:PlayBattleSE('DUN_Money')
              GAME:RemoveFromPlayerMoney(total)
              UI:SetSpeaker(personnage)
              UI:SetSpeakerEmotion('Happy')
              UI:WaitShowDialogue('Reculez un peu… et voilà le travail !')
              frapper_boites_forgelina(personnage)
              SOUND:PlayFanfare('Fanfare/Treasure')
              UI:SpoilsMenu(tresor)
              UI:WaitForChoice()
              for ii = 1, #tresor do
                local objet = tresor[ii].Item
                GAME:GivePlayerItem(objet.ID, objet.Amount, false, objet.HiddenValue)
              end
            end
          end
        end
      end
    end
  end
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Chaque coffre a son secret. Revenez m’en montrer d’autres !')
  UI:ResetSpeaker()
  terminer_dialogue(personnage, 'NewObject_24')
end

local dialogues_lombre_ludicolo = {
  {
    {1, 'Normal', 'La cascade chante plus fort ce matin. Les ponts vont encore être glissants.'},
    {2, 'Happy', 'Alors dansons lentement en les traversant. Réverie Town récompense ceux qui gardent le rythme.'},
    {1, 'Happy', 'Facile à dire pour toi ! Mais je suivrai tes pas, comme toujours.'},
  },
  {
    {1, 'Normal', 'Les filaments de la rivière glissent tout seuls aujourd’hui. On dirait qu’elle respire.'},
    {2, 'Happy', 'Elle danse, mon ami ! Et quand la rivière danse, les poissons suivent la mesure.'},
    {1, 'Happy', 'Alors je lancerai ma ligne en rythme. Une-deux, une-deux…'},
  },
  {
    {1, 'Worried', 'Le marché était bondé ce matin. J’ai failli perdre une feuille dans la foule.'},
    {2, 'Happy', 'C’est la preuve que la ville vit ! Demain, nous irons tôt, avant les équipes.'},
    {1, 'Normal', 'D’accord. Mais c’est toi qui porteras les baies, cette fois.'},
  },
}
local function dialogue_lombre_ludicolo(premier, second)
  if SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'a_secourir' then
    conversation({premier, second}, {
      {1, 'Worried', 'Nilo est encore dans ce fossé… J’espère que Lyra pourra le retrouver bientôt.'},
      {2, 'Normal', 'Les jeunes ont promis de l’aider. Laissons-les se préparer, puis suivons les nouvelles.'},
    })
  else
    conversation({premier, second}, repliques_du_jour(dialogues_lombre_ludicolo))
  end
end
function ville.NewObject_7_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if not reaction_actualite(personnage, 'NewObject_7') then
    dialogue_lombre_ludicolo(personnage, CH('NewObject_8'))
  end
  terminer_dialogue(personnage, 'NewObject_7')
end
function ville.NewObject_8_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if not reaction_actualite(personnage, 'NewObject_8') then
    dialogue_lombre_ludicolo(CH('NewObject_7'), personnage)
  end
  terminer_dialogue(personnage, 'NewObject_8')
end

local dialogues_lux = {
  {
    {1, 'Worried', 'Dis… les Bois Perdus font vraiment aussi peur qu’on le raconte ?'},
    {2, 'Normal', 'Il demande du respect, pas de la peur. On y entre préparé, et jamais en se croyant invincible.'},
    {1, 'Happy', 'Alors je m’entraînerai encore. Un jour, je traverserai à tes côtés.'},
  },
  {
    {1, 'Happy', 'J’ai couru jusqu’au pont de l’est sans m’arrêter ! Tu as vu ?'},
    {2, 'Happy', 'Je regardais, oui. Encore un peu de souffle, et tu tiendras une vraie patrouille.'},
    {1, 'Normal', 'Demain, je vise la place et retour. Chronomètre-moi !'},
  },
  {
    {1, 'Worried', 'Et si une équipe se perd, un jour ? Qui ira la chercher ?'},
    {2, 'Normal', 'Ceux qui connaissent les chemins… et qui ont appris à revenir. C’est pour cela qu’on s’entraîne.'},
    {1, 'Happy', 'Alors un jour, ce sera nous. Promis ?'},
    {2, 'Happy', 'Promis, petit frère.'},
  },
}
local function dialogue_lux(second, premier)
  conversation({second, premier}, repliques_du_jour(dialogues_lux))
end
-- Après les préparatifs, un oui amène directement le trio devant la sortie est
-- en un seul fondu, prêt à choisir le donjon.
function ville.Luxray_Alerte_Action(personnage, activator)
  SV.Destiny = SV.Destiny or {}
  if SV.Destiny.AlerteShinx ~= 'a_secourir' then return end
  local hero = CH('PLAYER') or activator
  local partenaire = partenaire_pour(hero)
  if hero == nil or partenaire == nil then return end
  commencer_dialogue(personnage, activator)
  parler_accueil(personnage, 'Worried', 'Mon petit Nilo est toujours là-bas… Est-ce que vous êtes prêts à partir ?')
  UI:ResetSpeaker()
  UI:BeginChoiceMenu('Prêts à partir ?', {
    'Oui, carrément, totalement prêts !',
    'Pas encore, je dois vérifier quelques trucs avant de partir.',
  }, 1, 2)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix ~= 1 then
    parler_accueil(personnage, 'Worried', 'D’accord… Préparez-vous, je vous attends ici. Mais s’il vous plaît, ne tardez pas trop.')
    UI:ResetSpeaker()
    terminer_dialogue(personnage, 'Luxray_Alerte')
    return
  end
  parler_accueil(personnage, 'Worried', 'Merci ! Venez, je vais vous montrer la route.')
  regarder_face_a_face(partenaire, personnage)
  cinematique.Dire(partenaire, 'Determined', 'On y va ! Tiens bon, Nilo, on arrive !', 'droite')
  UI:ResetSpeaker()
  SV.Destiny.DepartShinxAccepte = true
  GAME:CutsceneMode(true)
  AI:DisableCharacterAI(partenaire)
  hero.CollisionDisabled = true
  GAME:FadeOut(false, 30)
  GAME:WaitFrames(30)
  GROUND:TeleportTo(personnage, 1504, 1584, Direction.Right)
  GROUND:TeleportTo(partenaire, 1528, 1592, Direction.Right)
  GROUND:TeleportTo(hero, 1552, 1592, Direction.Right)
  SV.Destiny.LuxrayAttente = 'sortie'
  GAME:MoveCamera(1440, 1592, 1, false)
  GAME:FadeIn(30)
  GAME:WaitFrames(20)
  cinematique.Dire(partenaire, 'Normal', 'C’est par ici qu’on choisit habituellement notre route vers les donjons. Cherchons la Fosse Cascade.', 'standard')
  -- Une destination existante peut changer de scène sans reprise de coroutine.
  UI:ResetSpeaker()
  retour_au_joueur(hero, partenaire)
  ville.SortieExplorationE2_Touch(nil, hero)
end

function ville.NewObject_9_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if reaction_actualite(personnage, 'NewObject_9') then
    terminer_dialogue(personnage, 'NewObject_9')
    return
  end
  if SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'a_secourir' then
    parler_accueil(personnage, 'Worried', 'Mon petit Nilo attend toujours là-bas… Je vous en prie, ne tardez pas trop.')
    UI:ResetSpeaker()
  elseif SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'termine' then
    parler_accueil(personnage, 'Happy', 'Depuis que vous avez ramené Nilo de la Fosse Cascade, il ne lâche plus Léo d’une semelle. Merci encore !')
    UI:ResetSpeaker()
  else
    dialogue_lux(CH('NewObject_10'), personnage)
  end
  terminer_dialogue(personnage, 'NewObject_9')
end
function ville.NewObject_10_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if reaction_actualite(personnage, 'NewObject_10') then
    terminer_dialogue(personnage, 'NewObject_10')
    return
  end
  if SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'a_secourir' then
    parler_accueil(personnage, 'Worried', 'Lyra est partie chercher de l’aide pour Nilo… J’espère qu’il va bien.')
    UI:ResetSpeaker()
    terminer_dialogue(personnage, 'NewObject_10')
    return
  elseif SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'termine' then
    parler_accueil(personnage, 'Happy', 'Vous avez assuré dans la Fosse Cascade ! Nilo est rentré sain et sauf grâce à vous.')
    UI:ResetSpeaker()
    terminer_dialogue(personnage, 'NewObject_10')
    return
  end
  dialogue_lux(personnage, CH('NewObject_9'))
  terminer_dialogue(personnage, 'NewObject_10')
end
function ville.Nilo_Shinx_Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if not reaction_actualite(personnage, 'Nilo_Shinx') then
    parler_accueil(personnage, 'Happy', 'Merci encore de m’avoir tiré des faux de Kabutops dans la Fosse Cascade ! Promis, je reste près de Maman et Léo maintenant !')
    UI:ResetSpeaker()
  end
  terminer_dialogue(personnage, 'Nilo_Shinx')
end

-- GroundEntity construit le nom "<entité>_Action". Pour cette Baudrive
-- le nom est vide dans le payload ; on conserve la carte et l'ancien ID.
function ville._Action(personnage, activator)
  commencer_dialogue(personnage, activator)
  if not reaction_actualite(personnage, '') then
    parler(personnage, 'Normal', 'Je reste près de la pierre : c’est plus facile de retrouver Plume quand le vent se lève.')
    UI:ResetSpeaker()
  end
  terminer_dialogue(personnage, '')
end

local dialogues_habitants = {
  NewObject_6 = {
    {{'Happy', 'De là-haut, on voit les toits, les chutes et même un morceau de la falaise. Réverie Town tient dans un battement d’ailes.'}},
    {{'Happy', 'Ce matin, le vent porte jusqu’à la forêt d’ambre. Parfait pour les ailes… et pour les nouvelles.'}},
    {{'Normal', 'Les courants chauds tournent au-dessus de la rivière. Quand ils glissent vers l’est, le beau temps suit toujours.'}},
  },
  NewObject_12 = {
    {{'Normal', 'Je porte les caisses du marché le matin. L’après-midi, je laisse mes bras raconter qu’ils ont bien travaillé.'}},
    {{'Worried', 'Deux livraisons pour Zig et Zag, une pour la forge… Mes quatre bras ont leur propre emploi du temps, aujourd’hui.'}},
    {{'Happy', 'Une caisse bien portée ne casse jamais. C’est ma devise. Bon, sauf celle de la semaine dernière. Une seule !'}},
  },
  NewObject_13 = {
    {{'Happy', 'J’adore suivre les reflets sur l’eau. Quand une équipe revient de mission, toute la place semble briller.'}},
    {{'Happy', 'Les filets bleu foncé de la rivière voyagent le long des berges. Je les suis du regard jusqu’au pont !'}},
    {{'Normal', 'Aujourd’hui, je compte les équipes qui partent. Demain, je compterai celles qui reviennent. C’est mon rituel.'}},
  },
  NewObject_14 = {
    {{'Normal', 'Les explorateurs pressés oublient souvent de vérifier leur sac. Mado, Zig et Zag peuvent les aider à bien se préparer.'}},
    {{'Normal', 'Un sac vérifié le matin vaut deux jambes reposées. Notez-le quelque part, ça vous servira en donjon.'}},
    {{'Worried', 'On prévoit du vent sur les hauteurs. Les équipes sages attendront demain, les autres… apprendront vite.'}},
  },
  Doyen = {
    {{'Normal', 'Je connais chaque courant qui passe au-dessus des cascades. La ville change, mais le vent se souvient.'}},
    {{'Normal', 'Chaque jour, la rivière déplace ses filaments d’un souffle. Rien ne reste, tout continue. Méditez-y.'}},
    {{'Happy', 'Les jeunes Baudrive me demandent des histoires. Je leur raconte la ville… un quartier par jour.'}},
  },
  Drifloon = {
    {{'Happy', 'Le vent m’emmène d’un quartier à l’autre. Aujourd’hui, il a décidé de rester près du Doyen.'}},
    {{'Happy', 'Aujourd’hui, le vent sent les baies du marché. Demain, il sentira peut-être la pluie. Moi, je suivrai !'}},
    {{'Worried', 'Le Doyen dit que le vent se souvient de tout. Alors je lui confie mes secrets… il les garde là-haut.'}},
  },
  NewObject_16 = {
    {{'Normal', 'Je surveille les chemins qui montent vers les hauteurs. Un ciel dégagé annonce souvent une bonne journée d’expédition.'}},
    {{'Normal', 'Ronde du matin terminée : ponts dégagés, sentiers secs. Les équipes peuvent partir tranquilles.'}},
    {{'Worried', 'Des nuages s’accrochent à la falaise. Si vous montez aujourd’hui, restez sur les chemins balisés.'}},
  },
  NewObject_11 = {
    {{'Normal', 'Mon équipe se repose. Savoir s’arrêter à Réverie Town fait aussi partie du métier d’explorateur.'}},
    {{'Happy', 'Hier, les grottes ; aujourd’hui, la place et un vrai repas. Demain ? On verra ce que dit le tableau des missions.'}},
    {{'Normal', 'Je révise nos cartes au bord de l’eau. Le courant m’aide à réfléchir, allez savoir pourquoi.'}},
  },
  NewObject_18 = {
    {{'Normal', 'Zzz… prévenez-moi quand le café Spinda servira le goûter… Zzz…'}},
    {{'Normal', 'Zzz… encore cinq minutes… ou cinq siestes… Zzz…'}},
    {{'Happy', 'Hmm ? On a parlé de goûter ? Non ? Alors je rendors… Zzz…'}},
  },
  NewObject_20 = {
    {{'Normal', 'Les jeunes équipes regardent toujours l’horizon. C’est bon signe : la ville a besoin de rêves neufs.'}},
    {{'Normal', 'De mon temps, on partait avec une carte griffonnée sur une écorce. Vous avez bien de la chance, aujourd’hui.'}},
    {{'Happy', 'Je vois passer les équipes chaque jour. Chacune repart un peu plus grande qu’à l’arrivée. Ça me suffit.'}},
  },
  NewObject_21 = {
    {{'Happy', 'Le parfum des baies du marché me donne des idées de desserts pour tout le quartier !'}},
    {{'Happy', 'Aujourd’hui : tarte aux Baies Pecha. Demain… tarte aux Baies Pecha aussi. On ne change pas un succès !'}},
    {{'Worried', 'Mes réserves de baies fondent plus vite que prévu. Quelqu’un ici fait des réserves dans MON garde-manger ?'}},
  },
  NewObject_15 = {
    {{'Happy', 'Un bon lait chaud après une mission, et les pattes tremblent déjà moins.'}},
    {{'Happy', 'Le lait du matin est le meilleur, parole d’Écrémeuh. Passez avant les expéditions, il part vite !'}},
    {{'Normal', 'Charmilly veut ma crème pour ses décorations. Entre voisines, on s’arrange toujours.'}},
  },
  NewObject_17 = {
    {{'Normal', 'Je fais ma ronde entre les ponts. Si vous cherchez la place, suivez le bruit des boutiques.'}},
    {{'Normal', 'Ronde du jour : ponts, place, berges. La rivière glisse vite aujourd’hui, surveillez vos pas près des quais.'}},
    {{'Happy', 'Les petits m’utilisent comme point de repère. « Au troisième Arcanin, tournez à gauche », disent-ils. Il n’y en a qu’un…'}},
  },
  NewObject_22 = {
    {{'Normal', 'On dit que les ombres des Bois Perdus se déplacent. Moi, je dis surtout de garder une Baie Lum à portée de patte.'}},
    {{'Normal', 'Près de ma grotte, l’air change selon les jours. Quand il sent la mousse froide, les Bois Perdus s’agitent. Restez prudents.'}},
    {{'Worried', 'Les filaments de la rivière fuient vers le sud, comme s’ils évitaient la forêt. Intéressant… non ?'}},
  },
  NewObject_23 = {
    {{'Happy', 'Je décorerais bien la place pour le retour des équipes. Il suffit de peu pour qu’une ville sourie.'}},
    {{'Happy', 'Programme du jour : un ruban de crème sur la fontaine, deux sur le pont. Réverie mérite sa douceur quotidienne !'}},
    {{'Normal', 'Écrémeuh me garde sa meilleure crème. Demain, la place aura droit à une vraie fête des couleurs.'}},
  },
  Pijako_Livreur = {
    {{'Happy', 'Une lettre lue au bon moment peut sauver une expédition. Enfin, presque. Je livre vite, quand même !'}},
    {{'Happy', 'Tournée du jour : poste, place, café, et retour avant midi ! Le courrier de Réverie n’attend jamais.'}},
    {{'Worried', 'Le vent a failli emporter une lettre au-dessus de la chute. Failli ! Un Pijako ne perd jamais son courrier.'}},
  },
  Cradopaud_Pecheur = {
    {{'Normal', 'Les filets d’eau racontent la rivière : quand ils s’agitent, les poissons ne sont pas loin.'}},
    {{'Normal', 'Regardez les filaments descendre le courant : là où ils ralentissent, les poissons se reposent. C’est mon coin, aujourd’hui.'}},
    {{'Happy', 'Hier, trois prises avant le déjeuner. Aujourd’hui, je vise le double… ou une belle sieste. Verdict au couchant.'}},
  },
  Roserade_Fleuriste = {
    {{'Happy', 'Je tresse des guirlandes pour les maisons de la ville. Réverie mérite des fleurs fraîches chaque matin.'}},
    {{'Happy', 'Les fleurs des berges suivent les filaments de la rivière. Là où l’eau glisse douce, elles ouvrent plus tôt.'}},
    {{'Normal', 'Une guirlande par jour, une porte à la fois. Au bout d’une saison, toute la ville fleurit.'}},
  },
  Magneton_Garde = {
    {{'Normal', 'Bzz… Pont surveillé. Passage libre pour les équipes en règle. Bzz.'}},
    {{'Normal', 'Bzz… Contrôle du jour : sacs fermés, badges visibles. Merci de votre coopération. Bzz.'}},
    {{'Worried', 'Bzz… Interférences près de la cascade. Mes trois unités ne sont pas d’accord sur la cause. Bzz.'}},
  },
  Babimanta_Enfant = {
    {{'Happy', 'Quand je serai grand, je traverserai la grande chute en nageant ! Enfin… peut-être en bateau.'}},
    {{'Happy', 'Je fais la course avec les filaments de la rivière ! Ils vont vite… mais moi aussi !'}},
    {{'Worried', 'Marill dit qu’elle comptera les équipes avec moi. Moi, je compte les reflets. On s’échangera nos totaux demain.'}},
  },
  Goinfrex_Voyageur = {
    {{'Happy', 'On m’a dit que le café Spinda servait les meilleurs goûters du pays. Je vérifie. Rigoureusement.'}},
    {{'Happy', 'Jour deux de mes vérifications : le goûter du café Spinda est toujours excellent. La science avance.'}},
    {{'Normal', 'Je devais repartir ce matin… puis Cupcanaille a parlé de tarte. Je reste un jour de plus. Pour la science, toujours.'}},
  },
}
local function dialogue_atlas_sillage(sillage, atlas, activator)
  if sillage == nil or atlas == nil then return false end
  if SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'a_secourir' then return false end
  local jour = jour_actuel() % 3
  if jour == 0 then
    conversation({sillage, atlas}, {
      {1, 'Normal', 'Mon équipe se repose. Savoir s’arrêter à Réverie Town fait aussi partie du métier d’explorateur.'},
      {2, 'Normal', 'De mon temps, on partait avec une carte griffonnée sur une écorce. Profitez de cette pause, les jeunes.'},
      {1, 'Happy', 'Avec un vieux briscard comme toi pour veiller sur le quartier, on dort sur nos deux oreilles.'},
    })
  elseif jour == 1 then
    conversation({sillage, atlas}, {
      {1, 'Happy', 'Hier, les grottes ; aujourd’hui, la place et un vrai repas. Demain ? On verra le tableau des missions.'},
      {2, 'Happy', 'Je vois passer les équipes chaque jour. Chacune repart un peu plus grande qu’à l’arrivée.'},
    })
  else
    conversation({sillage, atlas}, {
      {2, 'Normal', 'Les jeunes équipes regardent toujours l’horizon. C’est bon signe : la ville a besoin de rêves neufs.'},
      {1, 'Normal', 'Je révise nos cartes au bord de l’eau. Tu gardes un œil sur les nouveaux pendant ce temps, Atlas ?'},
      {2, 'Happy', 'Toujours, Sillage. Toujours.'},
    })
  end
  return true
end

local function dialogue_suzie_capucine(suzie, capucine, activator)
  if suzie == nil or capucine == nil then return false end
  if SV.Destiny ~= nil and SV.Destiny.AlerteShinx == 'a_secourir' then return false end
  local jour = jour_actuel() % 3
  if jour == 0 then
    conversation({suzie, capucine}, {
      {1, 'Happy', 'Le parfum des baies du marché me donne des idées de desserts pour tout le quartier !'},
      {2, 'Happy', 'Si tu prépares une tarte, je m’occupe des rubans de crème pour décorer la place !'},
      {1, 'Happy', 'Marché conclu, Capucine ! Moka attend déjà la première part juste à côté.'},
    })
  elseif jour == 1 then
    conversation({suzie, capucine}, {
      {1, 'Happy', 'Aujourd’hui : tarte aux Baies Pecha. Demain… tarte aux Baies Pecha aussi. On ne change pas un succès !'},
      {2, 'Happy', 'Programme du jour : un ruban de crème sur la fontaine, deux sur le pont. Réverie mérite sa douceur quotidienne !'},
    })
  else
    conversation({suzie, capucine}, {
      {1, 'Worried', 'Mes réserves de baies fondent plus vite que prévu. Quelqu’un fait des réserves dans MON garde-manger ?'},
      {2, 'Normal', 'Écrémeuh me garde sa meilleure crème pour demain. Tiens bon jusqu’au marché du matin !'},
    })
  end
  return true
end

for nom, variantes in pairs(dialogues_habitants) do
  local nom_action, choix = nom, variantes
  ville[nom .. '_Action'] = function(personnage, activator)
    commencer_dialogue(personnage, activator)
    if not reaction_actualite(personnage, nom_action) then
      local gere = false
      if nom_action == 'NewObject_11' then
        gere = dialogue_atlas_sillage(personnage, CH('NewObject_20'), activator)
      elseif nom_action == 'NewObject_20' then
        gere = dialogue_atlas_sillage(CH('NewObject_11'), personnage, activator)
      elseif nom_action == 'NewObject_21' then
        gere = dialogue_suzie_capucine(personnage, CH('NewObject_23'), activator)
      elseif nom_action == 'NewObject_23' then
        gere = dialogue_suzie_capucine(CH('NewObject_21'), personnage, activator)
      end
      if not gere then
        dialogue_simple(personnage, repliques_du_jour(choix))
      end
    end
    terminer_dialogue(personnage, nom_action)
  end
end

local parler_arbok = ville.NewObject_22_Action
function ville.NewObject_22_Action(a,hero)
  if quartier_souterrain == 'reverie_centre' then
    UI:ChoiceMenuYesNo('Ophélie : Tu cherches le marché noir ? Je peux te montrer la descente.',false)
    UI:WaitForChoice()
    if UI:ChoiceResult() then
      GAME:FadeOut(false,20)
      GAME:EnterGroundMap('reverie','reverie_defile','entrance')
      return
    end
  end
  return parler_arbok(a,hero)
end
itinerants.Brancher(ville)
return ville
