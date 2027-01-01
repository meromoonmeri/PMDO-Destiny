-- Les trois comptoirs du Marche Noir, devant lesquels le joueur interagit.
-- Tout se paie en Black Tickets, jamais en Poke :
--  - Corboss     : Mega-Gemmes des fiches du projet, stock tournant chaque jour ;
--  - Ectoplasma  : Cristaux Z des fiches du projet et CT sur mesure,
--                  stock tournant chaque jour ;
--  - Mimiqui     : caisses mystere de son stand, dont la sequence validee
--                  du workspace est rejouee apres paiement, et ouverture
--                  des boites scellees rapportees des donjons.
-- Les Black Tickets se gagnent aux missions capture / vol du tableau du
-- Marche Noir (missions_marche_noir.lua). Prix a tuner ici.
local boutiques = {}
local monnaie = require 'destiny.black_ticket'
local animation_marchand -- defini plus bas, apres les sequences validees des marchands
local VERSION_STOCK = 1

local InvItem = function(id, quantite)
  return RogueEssence.Dungeon.InvItem(id, false, quantite)
end

local PRIX_MEGA = 20
local PRIX_MEGA_RARE = 40
local PRIX_Z_TYPE = 18
local PRIX_Z_SIGNATURE = 35
local PRIX_CT = 12
local PRIX_CAISSE_MIMIKYU = 15
local PRIX_OUVERTURE_BOITE = 8

local MEGAS = {
  'mega_abomasite', 'mega_absolite', 'mega_aerodactylite', 'mega_aggronite',
  'mega_alakazite', 'mega_altarianite', 'mega_ampharosite', 'mega_audinite',
  'mega_banettite', 'mega_beedrillite', 'mega_blastoisinite', 'mega_blazikenite',
  'mega_cameruptite', 'mega_charizardite_x', 'mega_charizardite_y',
  'mega_delta_meteorite', 'mega_diancite', 'mega_galladite', 'mega_garchompite',
  'mega_gardevoirite', 'mega_gengarite', 'mega_glalitite', 'mega_gyaradosite',
  'mega_heracronite', 'mega_houndoominite', 'mega_kangaskhanite',
  'mega_latiasite', 'mega_latiosite', 'mega_lopunnite', 'mega_lucarionite',
  'mega_manectite', 'mega_mawilite', 'mega_medichamite', 'mega_metagrossite',
  'mega_mewtwonite_x', 'mega_mewtwonite_y', 'mega_pidgeotite', 'mega_pinsirite',
  'mega_sablenite', 'mega_salamencite', 'mega_sceptilite', 'mega_scizorite',
  'mega_sharpedonite', 'mega_slowbronite', 'mega_steelixite', 'mega_swampertite',
  'mega_tyranitarite', 'mega_venusaurite',
}
local MEGAS_RARES = {
  mega_delta_meteorite = true, mega_diancite = true,
  mega_charizardite_x = true, mega_charizardite_y = true,
  mega_mewtwonite_x = true, mega_mewtwonite_y = true,
}
local Z_TYPES = {
  'held_z_normal', 'held_z_fire', 'held_z_water', 'held_z_electric',
  'held_z_grass', 'held_z_ice', 'held_z_fighting', 'held_z_poison',
  'held_z_ground', 'held_z_flying', 'held_z_psychic', 'held_z_bug',
  'held_z_rock', 'held_z_ghost', 'held_z_dragon', 'held_z_dark',
  'held_z_steel', 'held_z_fairy',
}
local Z_SIGNATURES = {
  'held_z_catastropika', 'held_z_clangorous_soulblaze',
  'held_z_extreme_evoboost', 'held_z_genesis_supernova',
  'held_z_guardian_of_alola', 'held_z_lets_snuggle_forever',
  'held_z_light_that_burns_the_sky', 'held_z_malicious_moonsault',
  'held_z_menacing_moonraze_maelstrom', 'held_z_oceanic_operetta',
  'held_z_pulverizing_pancake', 'held_z_searing_sunraze_smash',
  'held_z_sinister_arrow_raid', 'held_z_soul_stealing_7_star_strike',
  'held_z_splintered_stormshards', 'held_z_stoked_sparksurfer',
  'held_z_ten_million_volt_thunderbolt',
}
local CTS = {
  'tm_secret_power', 'tm_echoed_voice', 'tm_protect', 'tm_roar', 'tm_facade',
  'tm_safeguard', 'tm_payback', 'tm_venoshock', 'tm_thunder_wave', 'tm_thief',
  'tm_water_pulse', 'tm_dig', 'tm_rock_tomb',
  'tm_foul_play', 'tm_shadow_ball', 'tm_dark_pulse', 'tm_nasty_plot',
  'tm_will_o_wisp', 'tm_toxic',
}
-- Tresors possibles des caisses de Mimiqui : {id, poids}.
local TRESORS_CAISSE = {
  {'orb_escape', 8}, {'orb_luminous', 6}, {'orb_totter', 5},
  {'seed_reviver', 5}, {'medicine_full_heal', 4}, {'gummi_blue', 6},
  {'tm_thief', 3},
}

local annonces = {
  ectoplasma = {
    accueil = 'Moi, c’est [color=#735797]Mortimer[color] ! Bienvenue dans le noir, voyageur ! Cristaux Z et CT sur mesure, contre des Black Tickets !',
    infos = 'Le stock tourne chaque jour ! Pas de Black Tickets ? Le tableau du Marché noir paie les missions capture et vol. Héhé.',
  },
  corboss = {
    accueil = 'Approche, approche... Moi, c’est [color=#705746]Victor[color]. Des Méga-Gemmes rares, rien que pour toi, contre des Black Tickets !',
    infos = 'Huit gemmes par jour, jamais les mêmes deux fois de suite ! Le tableau du Marché noir paie les missions capture et vol en Black Tickets. Le patron veille.',
  },
  mimikyu = {
    accueil = 'Psst... moi, c’est [color=#735797]Mimi[color]... Tu es venu pour les caisses ? Il y a TOUJOURS un trésor derrière mon comptoir !',
    infos = 'Mes caisses mystère cachent des trésors, des Cristaux Z, et parfois des gemmes ! Je peux aussi ouvrir tes boîtes scellées. Toujours en Black Tickets... héhé.',
  },
}

local function preparer(id, prix)
  local data = _DATA:GetItem(id)
  if data == nil then return nil end
  return {Index = id, Amount = 1, PrixBT = prix}
end

-- Generateur local propre a chaque comptoir (meme famille que le tirage
-- pond ere des Kecleon) : ni l'ordre d'ouverture ni les lots deja pris
-- ne changent l'etal du jour.
local function generer(cle, jour)
  local articles = {}
  local etat = (jour * 104729 + (cle == 'corboss' and 77183 or 44881)) % 2147483646 + 1
  local function tirer(liste, compte, prix)
    local panier = {}
    for _, id in ipairs(liste) do
      local p = type(prix) == 'function' and prix(id) or prix
      local lot = preparer(id, p)
      if lot ~= nil then panier[#panier + 1] = lot end
    end
    for _ = 1, math.min(compte, #panier) do
      etat = (etat * 48271) % 2147483647
      local i = (etat % #panier) + 1
      articles[#articles + 1] = panier[i]
      table.remove(panier, i)
    end
  end
  if cle == 'corboss' then
    tirer(MEGAS, 8, function(id) return MEGAS_RARES[id] and PRIX_MEGA_RARE or PRIX_MEGA end)
  else
    tirer(Z_TYPES, 4, PRIX_Z_TYPE)
    tirer(Z_SIGNATURES, 2, PRIX_Z_SIGNATURE)
    tirer(CTS, 3, PRIX_CT)
  end
  return {Jour = jour, Version = VERSION_STOCK, Articles = articles}
end

function boutiques.Stock(cle)
  assert(cle == 'corboss' or cle == 'ectoplasma', 'Comptoir du Marche Noir inconnu')
  SV.Destiny = SV.Destiny or {}
  local destiny = SV.Destiny
  destiny.StocksMarcheNoir = destiny.StocksMarcheNoir or {}
  local jour = math.max(0, math.floor(tonumber(destiny.JourneeVille) or 0))
  local stock = destiny.StocksMarcheNoir[cle]
  if not stock or stock.Jour ~= jour or stock.Version ~= VERSION_STOCK then
    stock = generer(cle, jour)
    destiny.StocksMarcheNoir[cle] = stock
  end
  return stock
end

-- Places du sac, comme aux comptoirs de Reverie : le moteur remplit d'abord les
-- piles existantes, il faut donc compter l'espace des piles ouvertes.
local function place_pour(lots)
  local places = _DATA.Save.ActiveTeam:GetMaxInvSlots(_ZONE.CurrentZone) - GAME:GetPlayerBagCount()
  local place_par_item = {}
  for _, lot in ipairs(lots) do
    local data = _DATA:GetItem(lot.ID)
    local maximum = data ~= nil and math.max(1, data.MaxStack) or 1
    local reste = lot.Amount
    if maximum > 1 then
      local espace = place_par_item[lot.ID]
      if espace == nil then
        espace = 0
        for i = 0, GAME:GetPlayerBagCount() - 1 do
          local item = GAME:GetPlayerBagItem(i)
          if item.ID == lot.ID and not item.Cursed then
            espace = espace + math.max(0, maximum - item.Amount)
          end
        end
      end
      local ajout = math.max(0, reste - espace)
      local piles_n = math.ceil(ajout / maximum)
      places = places - piles_n
      place_par_item[lot.ID] = espace + piles_n * maximum - reste
    else
      places = places - reste
    end
  end
  return places >= 0
end

local function confirmer_bt(question, total)
  UI:ChoiceMenuYesNo(question .. ' ' .. tostring(total) .. ' Black Tickets ?', false)
  UI:WaitForChoice()
  return UI:ChoiceResult() == true
end

local function afficher_solde(personnage)
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue('Vous avez ' .. tostring(monnaie.Solde()) .. ' Black Tickets. Les missions du tableau (capture et vol) en rapportent.')
end

local function acheter(personnage, stock, cle)
  if #stock.Articles == 0 then
    UI:WaitShowDialogue('Mon etal est vide pour aujourd’hui. Revenez demain, les caisses se remplissent dans l’ombre.')
    return
  end
  local catalogue = {}
  for i, article in ipairs(stock.Articles) do
    catalogue[i] = {Item = InvItem(article.Index, article.Amount), Price = article.PrixBT}
  end
  UI:ShopMenu(catalogue)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if not choix or #choix == 0 then return end
  UI:SetSpeaker(personnage)
  local total, lots, indices, vus = 0, {}, {}, {}
  for _, index in ipairs(choix) do
    local article = catalogue[index]
    if article == nil or vus[index] then return end
    vus[index] = true
    indices[#indices + 1] = index
    lots[#lots + 1] = article.Item
    total = total + article.Price
  end
  if not monnaie.PeutPayer(total) then
    UI:WaitShowDialogue('Il vous manque des Black Tickets pour cet achat. Le tableau du Marche Noir paie les missions capture et vol en Black Tickets.')
  elseif not place_pour(lots) then
    UI:WaitShowDialogue('Il n’y a pas assez de place dans votre sac.')
  elseif confirmer_bt('Acheter pour', total) then
    for _, lot in ipairs(lots) do GAME:GivePlayerItem(lot.ID, lot.Amount, false) end
    monnaie.Payer(total)
    table.sort(indices, function(a, b) return a > b end)
    for _, index in ipairs(indices) do table.remove(stock.Articles, index) end
    -- Apres paiement, le marchand rejoue sa propre sequence validee.
    pcall(animation_marchand, personnage, cle)
    UI:SetSpeaker(personnage)
    UI:WaitShowDialogue('Marche conclu. Solde : ' .. tostring(monnaie.Solde()) .. ' Black Tickets.')
  end
end

-- Helpers d'animation au sol, propres a chaque marchand.
local function tourner(acteur, direction, ticks)
  pcall(function() GROUND:CharAnimateTurnTo(acteur, direction, ticks) end)
end
local function emote(acteur, nom)
  pcall(function() GROUND:CharSetEmote(acteur, nom, 1) end)
end
local function son(nom)
  pcall(function() SOUND:PlayBattleSE(nom) end)
end

-- Mimiqui : sa sequence validee du workspace (v25, runtime/mimiqui_boite_mystere)
-- rejouee apres paiement, avec ses actions et ses sons natifs : il rentre
-- dans son stand, les mains de l'ombre en sortent, il revient derriere son
-- comptoir face au client (jamais par-dessus le comptoir).
local function animation_mimikyu(personnage)
  if personnage == nil then return end
  UI:ResetSpeaker()
  tourner(personnage, Direction.Up, 4)
  GAME:WaitFrames(16)
  son('DUN_Shadow_Sneak')
  emote(personnage, 'exclaim')
  pcall(function() GROUND:CharSetAnim(personnage, 'Attack', false) end)
  GAME:WaitFrames(10)
  son('DUN_Nightmare')
  GAME:WaitFrames(14)
  son('DUN_Dark_Pulse')
  GAME:WaitFrames(10)
  pcall(function() GROUND:CharEndAnim(personnage) end)
  pcall(function() local h=CH('PLAYER'); if h then GROUND:CharTurnToCharAnimated(personnage,h,8) end end)
  emote(personnage, 'happy')
end

-- Corboss : sa sequence validee du workspace (v1.2, runtime/corboss_ouverture)
-- rejouee apres paiement : dos tourne dans la preparation, extinction
-- progressive de l'ecran, retournement lent face au joueur, flash,
-- applaudissements (sons natifs de la sequence).
local function animation_corboss(personnage)
  if personnage == nil then return end
  UI:ResetSpeaker()
  tourner(personnage, Direction.Up, 8)
  GAME:FadeOut(false, 30)
  son('DUN_Switcher')
  GAME:WaitFrames(18)
  emote(personnage, 'exclaim')
  son('DUN_Encore_2')
  pcall(function() local h=CH('PLAYER'); if h then GROUND:CharTurnToCharAnimated(personnage,h,8) end end)
  GAME:FadeIn(18)
  emote(personnage, 'happy')
  son('DUN_Encore')
  GAME:WaitFrames(12)
end

-- Ectoplasma : sa sequence validee du workspace (v2, runtime/ectoplasma_entree)
-- rejouee apres paiement : il se tourne vers l'entree noire de son stand,
-- phase obscure dans l'ombre (sons natifs Spectre de la sequence), puis
-- il revient de face derriere son comptoir.
local function animation_ectoplasma(personnage)
  if personnage == nil then return end
  UI:ResetSpeaker()
  tourner(personnage, Direction.Up, 4)
  son('DUN_Shadow_Sneak')
  GAME:WaitFrames(14)
  son('DUN_Shadow_Force')
  pcall(function() GROUND:CharSetAnim(personnage, 'Attack', false) end)
  GAME:WaitFrames(16)
  son('DUN_Curse')
  GAME:WaitFrames(12)
  son('DUN_Dark_Pulse')
  GAME:WaitFrames(8)
  pcall(function() GROUND:CharEndAnim(personnage) end)
  son('DUN_Shadow_Sneak')
  pcall(function() local h=CH('PLAYER'); if h then GROUND:CharTurnToCharAnimated(personnage,h,8) end end)
  emote(personnage, 'happy')
end

animation_marchand = function(personnage, cle)
  if cle == 'mimikyu' then animation_mimikyu(personnage)
  elseif cle == 'corboss' then animation_corboss(personnage)
  elseif cle == 'ectoplasma' then animation_ectoplasma(personnage) end
end

local function graine_suivante()
  SV.Destiny = SV.Destiny or {}
  local d = SV.Destiny
  local g = (tonumber(d.GraineMarcheNoir) or 12345) * 48271
    + (tonumber(d.JourneeVille) or 0) * 97 + 7919
  d.GraineMarcheNoir = g % 2147483647
  if d.GraineMarcheNoir <= 0 then d.GraineMarcheNoir = d.GraineMarcheNoir + 2147483646 end
  return d.GraineMarcheNoir
end

local function tirer_uniforme(liste)
  for _ = 1, #liste do
    local id = liste[(graine_suivante() % #liste) + 1]
    if _DATA:GetItem(id) ~= nil then return id end
  end
  return 'orb_escape'
end

local function tirer_pondere(liste)
  local total = 0
  for _, entree in ipairs(liste) do total = total + entree[2] end
  local ticket = graine_suivante() % total
  for _, entree in ipairs(liste) do
    ticket = ticket - entree[2]
    if ticket < 0 and _DATA:GetItem(entree[1]) ~= nil then return entree[1] end
  end
  return 'orb_escape'
end

local function tirer_cadeau()
  local jet = graine_suivante() % 100 + 1
  if jet <= 55 then
    return tirer_pondere(TRESORS_CAISSE), 'Un tresor de donjon, rien de moins.'
  elseif jet <= 83 then
    return tirer_uniforme(Z_TYPES), 'Un Cristal Z ! Choisis-le bien, il ne se trouve pas partout.'
  elseif jet <= 93 then
    return tirer_uniforme(MEGAS), 'Une Mega-Gemme ! De quoi faire froncer les sourcils de Corboss.'
  elseif jet <= 99 then
    return tirer_uniforme(Z_SIGNATURES), 'Un Cristal Z de signature… rare, meme ici.'
  else
    return 'mega_delta_meteorite', 'La Meteorite Delta elle-meme. Ne le repetez a personne.'
  end
end

local function caisse_mystere(personnage)
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue('Psst… Une caisse mystere de mon stand, pour ' .. tostring(PRIX_CAISSE_MIMIKYU) .. ' Black Tickets. Je vais la chercher au fond, derriere le comptoir. Ne bouge pas.')
  if not monnaie.PeutPayer(PRIX_CAISSE_MIMIKYU) then
    UI:WaitShowDialogue('Il vous manque des Black Tickets. Le tableau paie les missions capture et vol, tu sais.')
    return
  end
  UI:ChoiceMenuYesNo('Ouvrir une caisse mystere pour ' .. tostring(PRIX_CAISSE_MIMIKYU) .. ' Black Tickets ?', false)
  UI:WaitForChoice()
  if not UI:ChoiceResult() then return end
  local cadeau, texte_fin = tirer_cadeau()
  if not place_pour({InvItem(cadeau, 1)}) then
    UI:WaitShowDialogue('Ton sac est plein, la caisse ne peut pas s’ouvrir. Fais de la place et reviens.')
    return
  end
  monnaie.Payer(PRIX_CAISSE_MIMIKYU)
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue('Regarde bien ce qui sort de l’ombre…')
  pcall(animation_mimikyu, personnage)
  -- Revelation protegee : si le menu libelle echoue, le cadeau est quand meme donne.
  pcall(function() UI:SpoilsMenu({{Item = InvItem(cadeau, 1)}}); UI:WaitForChoice() end)
  GAME:GivePlayerItem(cadeau, 1, false)
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue(texte_fin .. ' Chut. Ce que la caisse contenait reste entre nous.')
end

-- Ouverture des boites scellees du joueur :
-- menu natif d'expertise, prix par boite, revelation en SpoilsMenu.
local function boites_scellees(personnage)
  if GAME:GetPlayerBagCount() + GAME:GetPlayerEquippedCount() == 0 then
    UI:WaitShowDialogue('Ton sac est vide. Rapporte une boite scellee d’un donjon, et nous verrons ce qu’elle cache.')
    return
  end
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue('Montre-moi les boites scellees de tes donjons. Je les ouvre, tu gardes le tresor.')
  UI:AppraiseMenu()
  UI:WaitForChoice()
  local panier = UI:ChoiceResult()
  if panier == nil or #panier == 0 then return end
  local total = #panier * PRIX_OUVERTURE_BOITE
  UI:SetSpeaker(personnage)
  if not monnaie.PeutPayer(total) then
    UI:WaitShowDialogue('Il vous manque des Black Tickets pour ouvrir tout cela. Choisissez moins de boites, ou rapportez-en des missions du tableau.')
    return
  end
  UI:ChoiceMenuYesNo('Ouvrir ' .. tostring(#panier) .. ' boite(s) pour ' .. tostring(total) .. ' Black Tickets ?', false)
  UI:WaitForChoice()
  if not UI:ChoiceResult() then return end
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
    local cache = boite.HiddenValue
    local entree = _DATA:GetItem(cache)
    tresor[#tresor + 1] = {
      Box = boite,
      Item = RogueEssence.Dungeon.InvItem(cache, false, entree ~= nil and entree.MaxStack or 1),
    }
    if entree ~= nil and entree.Rarity > 0 and SV.unlocked_trades ~= nil then
      SV.unlocked_trades[cache] = true
    end
  end
  monnaie.Payer(total)
  UI:SetSpeaker(personnage)
  UI:WaitShowDialogue('Recule un peu… je vais chercher ca au fond du stand.')
  pcall(animation_mimikyu, personnage)
  pcall(function() UI:SpoilsMenu(tresor); UI:WaitForChoice() end)
  for ii = 1, #tresor do
    local objet = tresor[ii].Item
    GAME:GivePlayerItem(objet.ID, objet.Amount, false, objet.HiddenValue)
  end
end

function boutiques.Ouvrir(personnage, cle, map)
  -- Patron de la guilde de référence : le marchand se retourne vers le client (et son
  -- partenaire le regarde), puis avance vers le joueur jusqu'a son
  -- comptoir (pas a pas, arrete par les obstacles).
  local hero = CH('PLAYER')
  local maisonX, maisonY = 0, 0
  pcall(function() maisonX = personnage.Position.X; maisonY = personnage.Position.Y end)
  local deplace = false
  pcall(function() if hero then GROUND:CharTurnToCharAnimated(personnage, hero, 8) end end)
  pcall(function() local tp = CH('Teammate1'); if tp then GROUND:CharTurnToCharAnimated(tp, personnage, 8) end end)
  if map ~= nil and hero ~= nil and maisonX ~= 0 then
    -- Avance pas a pas vers le joueur (max 48 px), en s'arretant sur la
    -- premiere case bloquee : le marchand vient jusqu'au comptoir sans
    -- jamais le traverser, de quelque cote qu'on l'aborde.
    local cx, cy = maisonX, maisonY
    for _ = 1, 6 do
      local dxh = hero.Position.X - cx
      local dyh = hero.Position.Y - cy
      if dxh == 0 and dyh == 0 then break end
      local nx, ny = cx, cy
      if math.abs(dxh) >= math.abs(dyh) then
        nx = cx + ((dxh > 0) and 8 or -8)
      else
        ny = cy + ((dyh > 0) and 8 or -8)
      end
      if map:GetObstacle(math.floor(nx / 8), math.floor(ny / 8)) ~= 0 then break end
      cx, cy = nx, ny
    end
    if cx ~= maisonX or cy ~= maisonY then
      deplace = pcall(function() GROUND:MoveToPosition(personnage, cx, cy, false, 1) end)
    end
  end
  pcall(function() if hero then GROUND:CharTurnToCharAnimated(personnage, hero, 8) end end)
  local texte = annonces[cle]
  if texte == nil then return end
  local stock = nil
  if cle == 'corboss' or cle == 'ectoplasma' then stock = boutiques.Stock(cle) end
  UI:SetSpeaker(personnage)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue(texte.accueil)
  while true do
    UI:SetSpeaker(personnage)
    UI:SetSpeakerEmotion('Normal')
    local choix_liste
    if cle == 'mimikyu' then
      choix_liste = {
        'Caisse mystere (' .. tostring(PRIX_CAISSE_MIMIKYU) .. ' Black Tickets)',
        'Ouvrir mes boites scellees (' .. tostring(PRIX_OUVERTURE_BOITE) .. ' Black Tickets par boite)',
        'Solde de Black Tickets',
        'Quitter',
      }
    elseif cle == 'corboss' then
      choix_liste = {'Acheter des Mega-Gemmes', 'Solde de Black Tickets', 'Quitter'}
    else
      choix_liste = {'Acheter : Cristaux Z et CT sur mesure', 'Solde de Black Tickets', 'Quitter'}
    end
    UI:BeginChoiceMenu('Que souhaitez-vous faire ?', choix_liste, 1, #choix_liste)
    UI:WaitForChoice()
    local choix = UI:ChoiceResult()
    if cle == 'mimikyu' then
      if choix == 1 then caisse_mystere(personnage)
      elseif choix == 2 then boites_scellees(personnage)
      elseif choix == 3 then afficher_solde(personnage)
      else break end
    else
      if choix == 1 then acheter(personnage, stock, cle)
      elseif choix == 2 then afficher_solde(personnage)
      else break end
    end
  end
  if deplace then pcall(function() GROUND:MoveToPosition(personnage, maisonX, maisonY, false, 1) end) end
  UI:ResetSpeaker()
end

return boutiques
