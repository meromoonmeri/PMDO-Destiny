-- Scène partagée des 4 ambiances de l'Étang du Doyen (etangdudoyen_*).
-- Prépare l'animation de nage du Grand Doyen devant la dernière pierre :
--   * Masque l'ombre standard au sol (HideShadow = true) pour éviter le disque noir sur l'eau
--   * Active et positionne le calque AnimLayer 'Nage_Grand_Doyen' (Etang_Nage_Ondes_<Ambiance>)
--     à (MapLoc.X - 8, MapLoc.Y + 4), soit exactement sous ShadowOffset = (0, 4).
require 'origin.common'
local equipe_scene = require 'destiny.equipe_scene'
local cinematique = require 'destiny.cinematique'
local meteo_reverie = require 'destiny.meteo_reverie'

local scene = {}
local NOMS_DOYEN = {'Grand_Doyen', 'Doyen_Draco', 'Doyen_Melotic', 'Draco'}
local interaction_en_cours = false
local cinematique_en_cours = false

local function each_list(col, fn)
  if col == nil then return end
  if luanet ~= nil and luanet.each ~= nil then
    for item in luanet.each(col) do
      fn(item)
    end
    return
  end
  if type(col) == 'table' then
    for _, item in ipairs(col) do
      fn(item)
    end
  end
end

local function case_libre(map, x, y)
  if x < 0 or y < 0 then return false end
  if map == nil or map.Width == nil or map.Height == nil or map.GetObstacle == nil then
    return x <= 752 and y <= 560
  end
  if x + 16 > map.Width * 8 or y + 16 > map.Height * 8 then return false end
  for cx = math.floor(x / 8), math.floor((x + 15) / 8) do
    for cy = math.floor(y / 8), math.floor((y + 15) / 8) do
      if map:GetObstacle(cx, cy) ~= 0 then return false end
    end
  end
  return true
end

function scene.PositionPartenaire(map, hx, hy)
  local candidats = {
    {0, 24}, {-24, 0}, {24, 0}, {0, -24},
    {-16, 16}, {16, 16}, {-16, -16}, {16, -16},
  }
  for _, d in ipairs(candidats) do
    local px, py = hx + d[1], hy + d[2]
    if case_libre(map, px, py) then return px, py end
  end
  local max_y = (map ~= nil and map.Height ~= nil) and (map.Height * 8 - 24) or 552
  return hx, math.min(hy + 20, max_y)
end

function scene.TrouverDoyen()
  for _, nom in ipairs(NOMS_DOYEN) do
    local ch = CH(nom)
    if ch ~= nil then return ch end
  end
  return nil
end

function scene.AppliquerOndes(map, actif, x, y)
  if map == nil or map.Decorations == nil then return end
  each_list(map.Decorations, function(deco)
    if deco ~= nil and deco.Name == 'Nage_Grand_Doyen' then
      deco.Visible = (actif == true)
      if x ~= nil and y ~= nil and deco.Anims ~= nil then
        each_list(deco.Anims, function(anim)
          if anim ~= nil then
            anim.MapLoc = RogueElements.Loc(x - 8, y + 4)
          end
        end)
      end
    end
  end)
end

function scene.PreparerNage(map, personnage, x, y, dir)
  if personnage == nil then
    scene.AppliquerOndes(map, false)
    return nil
  end
  if x ~= nil and y ~= nil then
    GROUND:TeleportTo(personnage, x, y, dir or personnage.Direction or Direction.UpRight)
  elseif dir ~= nil then
    pcall(function() GROUND:EntTurn(personnage, dir) end)
  end
  pcall(function() personnage.HideShadow = true end)
  local px = personnage.Position ~= nil and personnage.Position.X or (x or 248)
  local py = personnage.Position ~= nil and personnage.Position.Y or (y or 272)
  scene.AppliquerOndes(map, true, px, py)
  return personnage
end

-- Peuplement du Doyen et de ses gardes selon l'ambiance : les variantes
-- jour/crepuscule placent Dracoloss sur la plateforme centrale (marqueur
-- centre_pierre) ; aube/nuit le remplacent par Melotic dans l'eau devant la
-- plateforme (animation de nage des ondes). Les deux gardes changent avec le
-- regime : point vert = Lougarok (forme Jour avec Dracoloss, forme Nuit avec
-- Melotic), point bleu = Mentali avec Dracoloss, Noctali avec Melotic.
local POSTES = {
  plateforme = {376, 224},
  melotic = {320, 272},
  vert = {272, 416},
  bleu = {460, 424},
}

local function regime_de(amb)
  if amb == 'aube' or amb == 'nuit' then return 'melotic' end
  return 'draco'
end

-- La cinématique de première arrivée ne joue qu'une fois par sauvegarde.
local function premiere_terminee()
  return SV ~= nil and SV.Destiny ~= nil
    and SV.Destiny.EtangDoyenPremiereVisite == 'terminee'
end

-- En mode dev (éditeur Test Map / panneau Travel), la scène doit rester
-- vérifiable : rejeu de la première visite et accès direct aux variantes
-- d'ambiance, sans dépendre de la sauvegarde ni de l'équipe complète.
local function mode_dev()
  local ok, dev = pcall(function()
    return (_ZONE ~= nil and _ZONE.InDevZone == true)
      or (RogueEssence ~= nil and RogueEssence.DiagManager ~= nil
        and RogueEssence.DiagManager.Instance ~= nil
        and RogueEssence.DiagManager.Instance.DevMode == true)
  end)
  return ok and dev == true
end

-- Même compteur de journée que la ville (incrémenté par la sieste au
-- café Spinda) : il fait tourner l'histoire quotidienne de chaque PNJ.
local function journee_etang()
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.JourneeVille ~= nil then
    return math.max(0, math.floor(tonumber(SV.Destiny.JourneeVille) or 0))
  end
  return 0
end

local function espece_de(personnage)
  if personnage == nil then return nil end
  local ok, espece = pcall(function() return personnage.Data.BaseForm.Species end)
  if ok then return espece end
  return nil
end

local function retirer_figurant(nom)
  if CH(nom) ~= nil then pcall(function() GROUND:RemoveCharacter(nom) end) end
end

local function creer_figurant(map, nom, espece, forme, genre, surnom, x, y, dir)
  local existant = CH(nom)
  if existant ~= nil then
    local forme_ok = true
    local ok, bf = pcall(function() return existant.Data.BaseForm end)
    if ok and bf ~= nil then
      local ok2, sp = pcall(function() return bf.Species end)
      local ok3, fm = pcall(function() return bf.Form end)
      if ok2 and sp ~= espece then forme_ok = false end
      if ok3 and fm ~= nil and fm ~= (forme or 0) then forme_ok = false end
    end
    if forme_ok then
      pcall(function() GROUND:TeleportTo(existant, x, y, dir) end)
      return existant
    end
    retirer_figurant(nom)
    existant = nil
  end
  local data = RogueEssence.Dungeon.CharData()
  data.BaseForm = RogueEssence.Dungeon.MonsterID(espece, forme or 0, 'normal', genre)
  data.Level = 5
  local acteur = RogueEssence.Ground.GroundChar(
    data, RogueElements.Loc(x, y), dir or Direction.Down, nom)
  if acteur.Data ~= nil and surnom ~= nil then acteur.Data.Nickname = surnom end
  pcall(function() AI:DisableCharacterAI(acteur) end)
  pcall(function() acteur:ReloadEvents() end)
  local cible = map
  if cible == nil and GAME.GetCurrentGround ~= nil then cible = GAME:GetCurrentGround() end
  if cible ~= nil and cible.AddMapChar ~= nil then cible:AddMapChar(acteur) end
  return acteur
end

function scene.PeuplementDoyen(map, amb)
  if map == nil then return end
  local reg = regime_de(amb)
  local function poser(nom, espece, forme, genre, surnom, poste)
    local ok, acteur = pcall(function()
      return creer_figurant(map, nom, espece, forme, genre, surnom,
        poste[1], poste[2], Direction.Down)
    end)
    if not ok then
      print('[Destiny] etang, pose ' .. nom .. ' : ' .. tostring(acteur))
      return nil
    end
    return acteur
  end
  if reg == 'draco' then
    retirer_figurant('Doyen_Melotic')
    local d = poser('Doyen_Draco', 'dragonite', 0, Gender.Genderless, 'Dracoloss', POSTES.plateforme)
    if d ~= nil then pcall(function() d.HideShadow = false end) end
    scene.AppliquerOndes(map, false)
    -- Forme du garde vert selon l'ambiance : Jour (0) le jour,
    -- Crépusculaire (2) au crépuscule ; aube/nuit : forme Nuit (1) ci-dessous.
    local forme_vert = 0
    if amb == 'crepuscule' then forme_vert = 2 end
    poser('Doyen_Lougarok', 'lycanroc', forme_vert, Gender.Male, 'Lougarok', POSTES.vert)
    poser('Doyen_Mentali', 'espeon', 0, Gender.Male, 'Mentali', POSTES.bleu)
  else
    retirer_figurant('Doyen_Draco')
    poser('Doyen_Melotic', 'milotic', 0, Gender.Female, 'Mélotic', POSTES.melotic)
    poser('Doyen_Lougarok', 'lycanroc', 1, Gender.Male, 'Lougarok', POSTES.vert)
    poser('Doyen_Mentali', 'umbreon', 0, Gender.Male, 'Noctali', POSTES.bleu)
  end
end

function scene.AmbianceDeCarte(carte)
  if carte ~= nil then
    local amb = string.match(carte, 'etangdudoyen_(%a+)$')
    if amb ~= nil then return amb end
  end
  return 'jour'
end

function scene.SynchroniserDoyen(map, amb)
  scene.PeuplementDoyen(map, amb)
  if regime_de(amb) == 'melotic' then
    local melo = CH('Doyen_Melotic') or scene.TrouverDoyen()
    if melo ~= nil then return scene.PreparerNage(map, melo) end
    scene.AppliquerOndes(map, false)
    return nil
  end
  scene.AppliquerOndes(map, false)
  return CH('Doyen_Draco')
end

function scene.SynchroniserNageDoyen(map)
  local doyen = scene.TrouverDoyen()
  if doyen == nil then
    scene.AppliquerOndes(map, false)
    return nil
  end
  return scene.PreparerNage(map, doyen)
end

-- Histoires quotidiennes des habitants de l'étang. Chaque liste tourne
-- avec JourneeVille : une histoire nouvelle par jour, puis retour au début
-- du cycle. Les lignes sont {locuteur, émotion de portrait, texte} ;
-- « partenaire » désigne les interjections du partenaire du joueur.
local HISTOIRES = {
  draco = {
    {
      {'pnj', 'Normal', 'À l’époque des premières équipes de secours, un petit Pokémon perdu pleurait tout seul au-dessus du Grand Canyon… On m’a demandé de le descendre avant l’orage.'},
      {'partenaire', 'Surprised', 'Vous faisiez partie des secours ?!'},
      {'pnj', 'Happy', 'Non, petit. J’étais juste le taxi le plus lent du ciel. Voler lentement, c’est laisser aux autres le temps de respirer.'},
    },
    {
      {'pnj', 'Sigh', 'On raconte qu’un explorateur a un jour pris la Tour du Temps pour un simple escalier vers les étoiles… La tour lui a vite appris le contraire.'},
      {'partenaire', 'Worried', 'Elle fait si peur que ça ?'},
      {'pnj', 'Normal', 'Elle ne fait pas peur. Elle demande du respect. Les Engrenages du Temps ne se gagnent pas en courant, mais en marchant jusqu’au bout.'},
    },
    {
      {'pnj', 'Happy', 'Le capitaine Alakazam et son équipe de sauvetage passaient si vite que je n’ai jamais su s’ils marchaient… ou s’ils trichaient avec l’espace-temps.'},
      {'partenaire', 'Joyous', 'Je parie qu’ils téléportaient tout le monde !'},
      {'pnj', 'Normal', 'Peut-être. Mais même Alakazam s’arrêtait pour écouter ceux qui restaient au sol. La vitesse sans écoute ne sauve personne.'},
    },
    {
      {'pnj', 'Normal', 'Un petit Shaymin m’a confié, un soir d’Explorateurs du Ciel, qu’il ne voulait pas être un héros célèbre… seulement voir jusqu’où le ciel pouvait aller.'},
      {'partenaire', 'Happy', 'Et il a vu loin ?'},
      {'pnj', 'Joyous', 'Jusqu’au Pic Ciel. Parfois, la plus courageuse des voyages commence par un simple « et si… ? »'},
    },
    {
      {'pnj', 'Sigh', 'Pendant la nuit où le Temps s’est brisé, même les étoiles avaient peur de tomber. Darkrai dansait dans les rêves pendant que le monde cherchait son souffle.'},
      {'partenaire', 'Worried', 'Mais tout est rentré dans l’ordre, non ?'},
      {'pnj', 'Normal', 'Parce que de petits explorateurs ont refusé de détourner les yeux. Ici, à l’étang, nous gardons le souvenir de cette nuit dans l’eau calme.'},
    },
    {
      {'pnj', 'Happy', 'Le secret d’un bon récit ? C’est comme un jus du café Spinda : il faut le laisser reposer toute une nuit avant de le servir aux amis.'},
      {'partenaire', 'Surprised', 'Donc vos histoires sont à la carte ?!'},
      {'pnj', 'Joyous', 'Elles sont à la journée, petit. Revenez demain : l’eau aura une autre histoire à vous souffler.'},
    },
    {
      {'pnj', 'Normal', 'À l’époque des sauvetages, c’est Pelipper qui portait les lettres des équipes… et les parapluies quand le ciel décidait de pleuvoir sur tout le monde.'},
      {'partenaire', 'Happy', 'Et Pijako, alors ?'},
      {'pnj', 'Happy', 'Pijako est l’annonceur de la Grande Guilde. Deux talents pour traverser le ciel : livrer les nouvelles… ou crier assez fort pour qu’on ne les manque jamais.'},
    },
  },
  melotic = {
    {
      {'pnj', 'Normal', 'Au temps des équipes de secours, j’ai chanté un soir au bord du Grand Canyon pour calmer un petit Pokémon qui tremblait comme une feuille.'},
      {'partenaire', 'Happy', 'Votre voix l’a endormi ?'},
      {'pnj', 'Happy', 'Non… elle lui a donné le courage de rester éveillé jusqu’à l’arrivée des secours. Parfois, chanter c’est déjà tendre la patte.'},
    },
    {
      {'pnj', 'Sigh', 'Uxie veille sur les savoirs des lacs, loin du bruit des donjons. Quand l’eau est calme, on peut encore entendre ce qu’il a voulu nous apprendre.'},
      {'partenaire', 'Worried', 'C’est quoi, ce qu’il voulait nous apprendre ?'},
      {'pnj', 'Normal', 'Que le Temps ne se rattrape pas en nageant plus vite… mais en écoutant le courant avant de partir.'},
    },
    {
      {'pnj', 'Normal', 'Un héros ailé a traversé la neige du Pic Ciel aux côtés de Shaymin, dans les récits d’Explorateurs du Ciel. Le froid mordait, mais les fleurs tenaient bon.'},
      {'partenaire', 'Surprised', 'Des fleurs… dans la neige ?'},
      {'pnj', 'Happy', 'Quand le cœur veut fleurir, même l’hiver finit par s’écarter un peu. Shaymin le sait depuis toujours.'},
    },
    {
      {'pnj', 'Worried', 'Quand la nuit avale les rêves, restez près de l’eau calme. Darkrai recule devant une surface qui ne ment pas… elle dit seulement ce qu’on voit déjà.'},
      {'partenaire', 'Sigh', 'C’est rassurant… et pas du tout.'},
      {'pnj', 'Normal', 'Un étang ne promet pas d’empêcher les cauchemars. Il promet seulement de ne pas les amplifier.'},
    },
    {
      {'pnj', 'Happy', 'Le grand Lokhlass du bord de mer emmenait autrefois les équipes vers une station balnéaire hors du temps. On y mangeait, on rit… et on oubliait presque les donjons.'},
      {'partenaire', 'Joyous', 'Presque ?!'},
      {'pnj', 'Joyous', 'Presque. L’aventure, petit voyageur, finit toujours par rappeler ceux qui l’aiment.'},
    },
    {
      {'pnj', 'Normal', 'Cradopaud, le doyen de la mare voisine, jurait connaître l’âge de chaque nénuphar du coin. Il ne se trompait qu’une fois sur deux… mais avec panache.'},
      {'partenaire', 'Happy', 'Comme vous, avec les histoires ?'},
      {'pnj', 'Happy', 'Surtout avec les fins. Une belle histoire ne se termine jamais tout à fait : elle laisse des ondes.'},
    },
    {
      {'pnj', 'Sigh', 'On dit qu’au Printemps Lumineux d’autrefois, des Pokémon venus d’ailleurs venaient écouter chanter la source… avant de repartir vers leur propre ciel.'},
      {'partenaire', 'Surprised', 'Venus du futur ?!'},
      {'pnj', 'Normal', 'Ou du passé, ou d’un rêve. L’étang ne demande pas les passeports. Il demande juste qu’on s’y arrête.'},
    },
  },
  lougarok = {
    {
      {'pnj', 'Determined', 'Je monte la garde de jour… enfin de crépuscule… enfin, vous voyez l’idée. Le roc ne change jamais de poste, lui, il change juste de lumière.'},
      {'partenaire', 'Worried', 'Et quand on ne sait pas quelle forme on va rencontrer ?'},
      {'pnj', 'Happy', 'On montre les crocs, on renifle l’air… et on accueille les visiteurs comme il se doit.'},
    },
    {
      {'pnj', 'Happy', 'À l’époque des équipes de sauvetage, je courais après les Pokémon perdus dans les plaines… surtout après mon propre déjeuner, d’ailleurs.'},
      {'partenaire', 'Surprised', 'Vous confondiez les secours et le goûter ?'},
      {'pnj', 'Determined', 'Un garde affamé est un garde distrait. La règle d’or, c’est de manger avant la patrouille.'},
    },
    {
      {'pnj', 'Sigh', 'La Tour du Temps ? J’ai essayé d’y monter une fois. Le gardien m’a regardé comme si j’apportais mes emplettes dans un musée.'},
      {'partenaire', 'Joyous', 'Et du coup, vous êtes redescendu ?'},
      {'pnj', 'Normal', 'En courant. Les escaliers des légendes, c’est pour les héros patients. Moi, je préfère garder l’étang.'},
    },
    {
      {'pnj', 'Happy', 'On m’a raconté que Shaymin traversait le ciel pour faire fleurir le Pic Ciel. Moi, je fais lever le soleil sur l’étang… enfin, je fais semblant.'},
      {'partenaire', 'Happy', 'C’est déjà un beau travail !'},
      {'pnj', 'Determined', 'Exactement. Et quand je fais semblant très fort, le vrai soleil finit souvent par arriver.'},
    },
    {
      {'pnj', 'Normal', 'Mentali dit que je parle trop fort. Noctali dit que je ronfle trop fort. Au moins, tout l’étang sait quand je suis de garde.'},
      {'partenaire', 'Worried', 'C’est… rassurant ?'},
      {'pnj', 'Happy', 'Un étang silencieux, c’est suspect. Un garde bruyant, c’est un garde qu’on entend venir sauver les gens.'},
    },
  },
  mentali = {
    {
      {'pnj', 'Normal', 'Zapdos gardait autrefois le Grand Canyon, dans les récits des premières équipes de secours. J’ai toujours préféré les éclairs qui illuminent les livres…' },
      {'partenaire', 'Happy', 'Plutôt que ceux qui brûlent les bibliothèques ?'},
      {'pnj', 'Happy', 'Exactement. La foudre impressionne, mais un bon livre console.'},
    },
    {
      {'pnj', 'Happy', 'À la Grande Guilde, Pijako annonçait les équipes au lever du jour. Moi, je notais leurs noms avant même qu’ils aient trouvé leurs bottes.'},
      {'partenaire', 'Surprised', 'Vous les connaissiez déjà ?'},
      {'pnj', 'Normal', 'Je sens les intentions avant les présentations. C’est un don… et parfois une très mauvaise habitude en réception.'},
    },
    {
      {'pnj', 'Sigh', 'Uxie m’a laissé un jour lire une page du lac des Savoirs. Je n’ai rien retenu de précis… mais je me souviens du silence autour.'},
      {'partenaire', 'Worried', 'C’est tout ?'},
      {'pnj', 'Normal', 'Parfois, le silence est la leçon. Les lacs ne crient pas leurs secrets, ils les reflètent.'},
    },
    {
      {'pnj', 'Normal', 'Je sens les tempêtes avant les nuages. C’est pour ça que je laisse volontiers la garde de nuit à Noctali quand le ciel devient bizarre.'},
      {'partenaire', 'Happy', 'Chacun son ciel, alors !'},
      {'pnj', 'Happy', 'Chacun son étang. Le mien brille au soleil, le sien écoute les étoiles.'},
    },
    {
      {'pnj', 'Happy', 'Shaymin offrait des fleurs à ceux qui traversaient le Pic Ciel. Une récompense simple pour un voyage immense.'},
      {'partenaire', 'Joyous', 'Une fleur comme médaille, c’est joli !'},
      {'pnj', 'Normal', 'La plus belle des médailles : elle prouve qu’on a survécu… et qu’on a pensé à remercier.'},
    },
  },
  noctali = {
    {
      {'pnj', 'Normal', 'J’ai gardé des rêves qui voulaient s’enfuir. Darkrai détestait ça : impossible de voler ce que la nuit garde pour elle-même.'},
      {'partenaire', 'Worried', 'Il… il venait vraiment voler les rêves ?'},
      {'pnj', 'Sigh', 'Dans les récits d’Explorateurs, disons qu’il aimait trop les porter ailleurs. Moi, je préfère qu’ils restent avec ceux qui les ont faits.'},
    },
    {
      {'pnj', 'Determined', 'Alakazam disait qu’une équipe de sauvetage doit être rapide. Moi je dis qu’elle doit d’abord savoir où elle met les pattes dans le noir.'},
      {'partenaire', 'Happy', 'Lentement, mais sûrement ?'},
      {'pnj', 'Normal', 'Sûrement, mais pas lentement quand il le faut. La nuit demande des yeux ouverts et des pattes prudentes.'},
    },
    {
      {'pnj', 'Sigh', 'La Tour du Temps de nuit est la plus belle… si on oublie Dialga, les marches, et le vertige.'},
      {'partenaire', 'Surprised', 'Vous oubliez beaucoup de choses, pour un gardien !'},
      {'pnj', 'Normal', 'Garder, ce n’est pas tout retenir. C’est veiller sur ce qui compte, même quand on oublie le reste.'},
    },
    {
      {'pnj', 'Normal', 'Dans le Cratère Sombre des anciens récits, même la lune semblait retenir son souffle. C’est là qu’on mesure la valeur d’une patte tendue.'},
      {'partenaire', 'Worried', 'Vous y êtes déjà allé ?'},
      {'pnj', 'Sigh', 'Disons que la nuit m’y a déjà mené plus d’une fois. On n’en revient pas pareil… on en revient veillant.'},
    },
    {
      {'pnj', 'Happy', 'Les étoiles ne dorment jamais. C’est pour ça qu’elles me comprennent.'},
      {'partenaire', 'Surprised', 'C’est très… noctali, comme phrase.'},
      {'pnj', 'Happy', 'Merci. Je la garde pour les nuits où l’étang a besoin qu’on lui parle doucement.'},
    },
  },
}

local function histoire_du_jour(liste)
  if liste == nil or #liste == 0 then return nil end
  return liste[(journee_etang() % #liste) + 1]
end

-- Placer le portrait du locuteur à gauche ou à droite selon sa position
-- par rapport au héros, comme dans les dialogues de foyer.
local function dire_a(locuteur, hero, emotion, texte)
  if locuteur == nil or texte == nil then return end
  local placement = 'standard'
  if hero ~= nil and locuteur.Position ~= nil and hero.Position ~= nil
      and locuteur.Position.X > hero.Position.X then
    placement = 'droite'
  end
  cinematique.Dire(locuteur, emotion or 'Normal', texte, placement)
end

local function jouer_histoire(personnage, hero, lignes)
  if lignes == nil then return end
  local partenaire = CH('Teammate1')
  for _, ligne in ipairs(lignes) do
    local locuteur = personnage
    if ligne[1] == 'partenaire' and partenaire ~= nil then locuteur = partenaire end
    dire_a(locuteur, hero, ligne[2], ligne[3])
    cinematique.Respirer(10)
  end
end

-- Interaction quotidienne : le PNJ abordé raconte l'histoire du jour
-- (la même jusqu'à la prochaine sieste, une nouvelle ensuite).
function scene.DialogueDoyen(personnage, activator)
  if interaction_en_cours or cinematique_en_cours then return end
  local hero = CH('PLAYER') or activator
  if personnage == nil or hero == nil or hero.EntName ~= 'PLAYER' then return end
  local nom = nil
  local ok_nom, nom_lu = pcall(function() return personnage.EntName end)
  if ok_nom then nom = nom_lu end
  local espece = espece_de(personnage)
  local liste = nil
  local ouverture = nil
  if nom == 'Doyen_Draco' or espece == 'dragonite' then
    liste = HISTOIRES.draco
    ouverture = 'Approche, petit voyageur. L’étang a une histoire pour toi aujourd’hui…'
  elseif nom == 'Doyen_Melotic' or espece == 'milotic' then
    liste = HISTOIRES.melotic
    ouverture = 'Nage près de moi, voyageur. L’eau a une histoire pour toi aujourd’hui…'
  elseif nom == 'Doyen_Lougarok' or espece == 'lycanroc' then
    liste = HISTOIRES.lougarok
    ouverture = 'Psitt… garde de l’étang, histoire du jour. Ça te dit ?'
  elseif nom == 'Doyen_Mentali' or espece == 'espeon' or espece == 'umbreon' then
    if espece == 'umbreon' then
      liste = HISTOIRES.noctali
      ouverture = 'La nuit est calme. Parfait pour une histoire du jour…'
    else
      liste = HISTOIRES.mentali
      ouverture = 'Bienvenue à l’étang. Laisse-moi te raconter l’histoire du jour…'
    end
  end
  if liste == nil then return end
  local histoire = histoire_du_jour(liste)
  if histoire == nil then return end

  interaction_en_cours = true
  local partenaire = CH('Teammate1')
  local suit = partenaire ~= nil and partenaire.AIEnabled == true
  GAME:CutsceneMode(true)
  local ok, err = pcall(function()
    if suit then AI:DisableCharacterAI(partenaire) end
    pcall(function() GROUND:CharSetAnim(personnage, 'Idle', true) end)
    cinematique.RegarderGroupe({
      {personnage, hero, 0, 4},
    })
    if ouverture ~= nil then
      dire_a(personnage, hero, 'Normal', ouverture)
      cinematique.Respirer(10)
    end
    jouer_histoire(personnage, hero, histoire)
    pcall(function() GROUND:CharEndAnim(personnage) end)
  end)
  UI:ResetSpeaker()
  if suit and partenaire ~= nil then
    pcall(function() equipe_scene.Suivre(partenaire, hero) end)
  end
  GAME:CutsceneMode(false)
  interaction_en_cours = false
  if not ok then print('[Destiny] etang, dialogue : ' .. tostring(err)) end
end

-- Cinématique de première arrivée : les gardes accueillent le héros et
-- son partenaire, le partenaire cherche le Doyen des yeux, puis le Doyen
-- paraît — Dracoloss descend en volant sur la plateforme (régime draco),
-- Mélotic émerge de l'eau devant elle (régime melotic). Sans partenaire
-- présent, la scène est simplement différée à une prochaine visite.
local SCENE_HERO = {368, 448}
local SCENE_PARTENAIRE = {400, 456}
-- Le groupe avance ensuite vers la plateforme avant l'apparition du Doyen.
local SCENE_AVANCE_HERO = {376, 384}
local SCENE_AVANCE_PARTENAIRE = {408, 392}
local SCENE_VOL_DEPART = {272, 72}
-- Mélotic émerge devant la cascade, derrière (au nord de) la plateforme.
local SCENE_EAU_DEPART = {376, 168}

local function executer_en_parallele(taches)
  if TASK ~= nil and TASK.BranchCoroutine ~= nil and TASK.JoinCoroutines ~= nil then
    local branches = {}
    for _, tache in ipairs(taches) do
      table.insert(branches, TASK:BranchCoroutine(tache))
    end
    if #branches > 0 then TASK:JoinCoroutines(branches) end
    return
  end
  for _, tache in ipairs(taches) do tache() end
end

function scene.JouerPremiereVisite(map, amb)
  if premiere_terminee() and not mode_dev() then return false end
  if cinematique_en_cours then return true end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  if partenaire == nil and mode_dev() then
    -- Test Map dev en solo : partenaire temporaire pour jouer la scène.
    partenaire = creer_figurant(map, 'Teammate1', 'riolu', 0, Gender.Male, nil,
      SCENE_PARTENAIRE[1], SCENE_PARTENAIRE[2], Direction.Up)
    if partenaire ~= nil then
      print('[Destiny][dev] partenaire temporaire cree pour la premiere visite')
    end
  end
  if hero == nil or partenaire == nil then return false end
  local reg = regime_de(amb)
  local doyen_nom = reg == 'melotic' and 'Doyen_Melotic' or 'Doyen_Draco'
  local doyen = CH(doyen_nom)
  local garde_vert = CH('Doyen_Lougarok')
  local garde_bleu = CH('Doyen_Mentali')
  if doyen == nil or garde_vert == nil or garde_bleu == nil then return false end

  cinematique_en_cours = true
  GAME:CutsceneMode(true)
  pcall(function() hero.CollisionDisabled = true end)
  pcall(function() AI:DisableCharacterAI(partenaire) end)

  -- Le Doyen attend son entrée : Dracoloss au nord, Mélotic sous la
  -- surface devant la plateforme, ondes masquées pour l'instant.
  if reg == 'melotic' then
    pcall(function() GROUND:TeleportTo(doyen, SCENE_EAU_DEPART[1], SCENE_EAU_DEPART[2], Direction.Down) end)
    pcall(function() doyen.HideShadow = true end)
    pcall(function() GROUND:Hide(doyen_nom) end)
    scene.AppliquerOndes(map, false)
  else
    pcall(function() GROUND:TeleportTo(doyen, SCENE_VOL_DEPART[1], SCENE_VOL_DEPART[2], Direction.Down) end)
    pcall(function() doyen.HideShadow = true end)
    pcall(function() GROUND:Hide(doyen_nom) end)
  end

  -- Départ au bas de l'escalier (hors collider de sortie, y560) : le plan
  -- d'ouverture les fait monter à leur place. Gardes rapprochés du centre.
  pcall(function() GROUND:TeleportTo(hero, 360, 512, Direction.Up) end)
  pcall(function() GROUND:TeleportTo(partenaire, 392, 520, Direction.Up) end)
  pcall(function() GROUND:TeleportTo(garde_vert, 288, 408, Direction.Down) end)
  pcall(function() GROUND:TeleportTo(garde_bleu, 448, 408, Direction.Down) end)

  -- Panoramique selon le guide PMDO : horizontal d'abord, puis vertical,
  -- à vitesse constante (1 à 2 px/frame), sans dérive sur l'autre axe.
  local function panoramique(x, y, vitesse)
    local centre = {X = 376, Y = 336}
    pcall(function() centre = GAME:GetCameraCenter() end)
    vitesse = vitesse or 1.5
    if x ~= centre.X then
      GAME:MoveCamera(x, centre.Y, math.ceil(math.abs(x - centre.X) / vitesse), false)
    end
    if y ~= centre.Y then
      GAME:MoveCamera(x, y, math.ceil(math.abs(y - centre.Y) / vitesse), false)
    end
  end

  -- Ouverture : plan d'ensemble, fondu, puis la musique (c'est celle de
  -- la carte, elle continuera ensuite sans jamais être coupée).
  GAME:MoveCamera(376, 336, 1, false)
  GAME:FadeIn(30)
  SOUND:PlayBGM('Luminous Spring.ogg', true)
  GAME:WaitFrames(45)

  local function restaurer()
    UI:ResetSpeaker()
    pcall(function()
      if reg == 'melotic' then
        GROUND:Unhide(doyen_nom)
        scene.PreparerNage(map, doyen)
      else
        GROUND:TeleportTo(doyen, POSTES.plateforme[1], POSTES.plateforme[2], Direction.Down)
        doyen.HideShadow = false
        GROUND:Unhide(doyen_nom)
      end
    end)
    if hero ~= nil then pcall(function() hero.CollisionDisabled = false end) end
    if partenaire ~= nil and hero ~= nil then
      pcall(function() equipe_scene.Suivre(partenaire, hero) end)
    end
    GAME:MoveCamera(0, 0, 1, true)
    GAME:CutsceneMode(false)
    cinematique_en_cours = false
  end

  local ok, err = pcall(function()
    -- Plan de l'accueil : la caméra descend pour garder les quatre
    -- acteurs au-dessus de la boîte de dialogue. Les gardes se tournent
    -- vers les visiteurs, désynchronisés de 2 frames.
    -- y424 (au lieu de 400) : les quatre acteurs restent au-dessus de la
    -- boîte de dialogue pendant tout l'échange d'accueil.
    panoramique(376, 424, 1.5)
    executer_en_parallele({
      function() pcall(function() GROUND:MoveToPosition(hero, SCENE_HERO[1], SCENE_HERO[2], false, 1) end) end,
      function() pcall(function() GROUND:MoveToPosition(partenaire, SCENE_PARTENAIRE[1], SCENE_PARTENAIRE[2], false, 1) end) end,
    })
    cinematique.RegarderGroupe({
      {garde_vert, hero, 0, 4},
      {garde_bleu, hero, 2, 4},
    })
    -- Le garde vert avance d'un pas vers les visiteurs avant d'aboyer.
    pcall(function() GROUND:MoveToPosition(garde_vert, 312, 408, false, 1) end)
    cinematique.Emote(garde_vert, 'exclaim', 'EVT_Emote_Exclaim')
    dire_a(garde_vert, hero, 'Determined', 'Halte ! On ne passe pas sans se présenter !')
    cinematique.Respirer(20)
    cinematique.RegarderGroupe({{garde_bleu, partenaire, 0, 4}})
    cinematique.Emote(garde_bleu, 'happy', nil)
    dire_a(garde_bleu, hero, 'Happy', 'Du calme. Ce sont les explorateurs de Réverie.')
    cinematique.Respirer(20)
    -- Le partenaire cherche le Doyen des yeux, puis demande.
    cinematique.TournerGroupe({{partenaire, Direction.UpLeft, 0, 5}})
    cinematique.Respirer(25)
    cinematique.TournerGroupe({{partenaire, Direction.Up, 0, 4}})
    cinematique.RegarderGroupe({{partenaire, hero, 0, 4}})
    dire_a(partenaire, hero, 'Normal', 'Euh... on vient pour le Grand Doyen.\nIl est là ? Tu le vois, toi ?')
    cinematique.Respirer(20)
    dire_a(garde_vert, hero, 'Worried', 'Le Maître ? Ben... il était là, il y a deux secondes...')
    cinematique.Emote(garde_vert, 'sweatdrop', 'EVT_Emote_Sweatdrop')
    cinematique.Respirer(20)
    dire_a(garde_bleu, hero, 'Sigh', 'Il fait toujours ça. Attendez... le voilà.')
    cinematique.Respirer(20)

    -- Le partenaire remarque l'arrivée ; le héros réagit un peu après,
    -- moins fort que lui (un seul SFX, pour la première réaction).
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'notice', 'EVT_Emote_Exclaim') end,
      function() GAME:WaitFrames(6) cinematique.Emote(hero, 'exclaim', nil) end,
    })
    if reg == 'melotic' then
      dire_a(partenaire, hero, 'Surprised', 'Là ! Juste devant !')
    else
      dire_a(partenaire, hero, 'Surprised', 'Là-haut... !')
    end
    cinematique.Respirer(20)
    cinematique.RegarderGroupe({
      {garde_vert, doyen, 0, 4},
      {garde_bleu, doyen, 2, 4},
      {partenaire, doyen, 6, 4},
      {hero, doyen, 4, 4},
    })
    cinematique.Respirer(20)

    -- Le groupe avance vers la plateforme : c'est en s'en approchant,
    -- et en le remarquant, que le Doyen paraît (ombre puis arrivée).
    executer_en_parallele({
      function() pcall(function() GROUND:MoveToPosition(hero, SCENE_AVANCE_HERO[1], SCENE_AVANCE_HERO[2], false, 1) end) end,
      function() pcall(function() GROUND:MoveToPosition(partenaire, SCENE_AVANCE_PARTENAIRE[1], SCENE_AVANCE_PARTENAIRE[2], false, 1) end) end,
    })
    cinematique.Respirer(10)

    -- Le Doyen paraît : la caméra suit lentement son arrivée.
    if reg == 'melotic' then
      -- Approche en ombre dans l'eau sombre, puis émergence écumeuse
      -- devant la cascade, derrière (au nord de) la plateforme : comme
      -- si elle sortait de plonger, l'ombre glisse sous la surface
      -- (ondes mobiles à l'ouest) jusqu'au pied des chutes.
      panoramique(376, 240, 2)
      pcall(function() doyen.HideShadow = false end)
      pcall(function() GROUND:TeleportTo(doyen, 296, 316, Direction.Down) end)
      scene.AppliquerOndes(map, true, 296, 316)
      -- L'ombre et les ondes avancent ensemble, par pas de téléportation
      -- (un acteur caché ne se déplace pas avec MoveToPosition).
      local tav = 0
      while tav < 1 do
        tav = math.min(1, tav + 0.02)
        local ax = math.floor(296 + (SCENE_EAU_DEPART[1] - 296) * tav + 0.5)
        local ay = math.floor(316 + (SCENE_EAU_DEPART[2] - 316) * tav + 0.5)
        scene.AppliquerOndes(map, true, ax, ay)
        pcall(function() GROUND:TeleportTo(doyen, ax, ay, Direction.Down) end)
        GAME:WaitFrames(2)
      end
      SOUND:PlayBattleSE('DUN_Bubble')
      pcall(function() GROUND:Unhide(doyen_nom) end)
      pcall(function() GROUND:TeleportTo(doyen, SCENE_EAU_DEPART[1], SCENE_EAU_DEPART[2], Direction.Down) end)
      -- Écume d'émergence : les ondes s'élargissent autour d'elle.
      for _, decal in ipairs({0, 6, -6, 10, -10, 0}) do
        scene.AppliquerOndes(map, true, SCENE_EAU_DEPART[1] + decal, SCENE_EAU_DEPART[2])
        GAME:WaitFrames(3)
      end
      pcall(function() GROUND:CharSetAnim(doyen, 'Hop', false) end)
      cinematique.Respirer(20)
      SOUND:PlayBattleSE('DUN_Waterfall')
      pcall(function() GROUND:EntTurn(doyen, Direction.Down) end)
      cinematique.Emote(doyen, 'happy', nil)
      scene.PreparerNage(map, doyen)
    else
      SOUND:PlayBattleSE('DUN_Fly')
      pcall(function() GROUND:Unhide(doyen_nom) end)
      -- Son ombre portée arrive avec lui pendant tout le vol.
      pcall(function() doyen.HideShadow = false end)
      pcall(function() GROUND:TeleportTo(doyen, SCENE_VOL_DEPART[1], SCENE_VOL_DEPART[2], Direction.Down) end)
      if not pcall(function() GROUND:CharSetAnim(doyen, 'Fly', true) end) then
        pcall(function() GROUND:CharSetAnim(doyen, 'Hop', true) end)
      end
      executer_en_parallele({
        function() GAME:MoveCamera(376, 256, 96, false) end,
        function()
          pcall(function() GROUND:MoveToPosition(doyen, 330, 120, false, 2) end)
          pcall(function() GROUND:MoveToPosition(doyen, 376, 152, false, 2) end)
          pcall(function() GROUND:MoveToPosition(doyen, POSTES.plateforme[1], POSTES.plateforme[2], false, 1) end)
        end,
      })
      pcall(function() GROUND:CharEndAnim(doyen) end)
      pcall(function() GROUND:CharSetAnim(doyen, 'Hop', false) end)
      GAME:WaitFrames(16)
      pcall(function() GROUND:CharEndAnim(doyen) end)
      pcall(function() doyen.HideShadow = false end)
      pcall(function() GROUND:EntTurn(doyen, Direction.Down) end)
      cinematique.Emote(doyen, 'happy', nil)
    end
    cinematique.Respirer(30)
    dire_a(doyen, hero, 'Happy', 'Ah... vous voilà. Bonjour, les explorateurs.')
    cinematique.Respirer(20)
    dire_a(doyen, hero, 'Normal', 'Repassez quand vous voulez... j’aurai une histoire pour vous.')
    cinematique.Respirer(20)

    -- Retour au plan de l'accueil pour la chute.
    panoramique(376, 424, 2)
    dire_a(garde_bleu, hero, 'Happy', 'Il aime bien les nouveaux visages, le Maître.')
    cinematique.Respirer(20)
    cinematique.Emote(garde_vert, 'exclaim', nil)
    dire_a(garde_vert, hero, 'Determined', 'Et moi je monte la garde. Jour, nuit... toujours là !')
    cinematique.Respirer(20)
    dire_a(partenaire, hero, 'Happy', '(Il a l’air tellement fier...)')
    cinematique.Respirer(20)
  end)

  if ok then
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.EtangDoyenPremiereVisite = 'terminee'
  end
  restaurer()
  if not ok then print('[Destiny] etang, premiere visite : ' .. tostring(err)) end
  return true
end

function scene.InitCarte(map, amb, state)
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  state.sortie_en_cours = false
  state.frames = 0
  if map ~= nil then
    map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
    if map.SetDestinyAmbiance ~= nil then
      pcall(function() map:SetDestinyAmbiance(amb, false) end)
    end
  end
  state.ambiance = amb
  scene.SynchroniserDoyen(map, amb)
  local hero = CH('PLAYER')
  if hero ~= nil and GAME ~= nil and GAME.GetPlayerPartyCount ~= nil and GAME:GetPlayerPartyCount() > 1 then
    local px, py = scene.PositionPartenaire(map, hero.Position.X, hero.Position.Y)
    local partner = equipe_scene.Partenaire(px, py, hero.Direction)
    equipe_scene.Suivre(partner, hero)
  end
end

function scene.SynchroniserAmbiance(carte, state, avec_fondu)
  -- En dev, la variante ouverte directement est toujours respectée,
  -- même depuis UpdateCarte (avec_fondu) : seul le jeu normal resynchronise.
  if meteo_reverie.AccesDirectDevSansScenario ~= nil
      and meteo_reverie.AccesDirectDevSansScenario() then
    return false
  end
  if meteo_reverie.SynchroniserZone ~= nil then meteo_reverie.SynchroniserZone() end
  local attendu = meteo_reverie.CarteEtangDoyen()
  if attendu == carte then return false end
  if state.sortie_en_cours then return true end
  state.sortie_en_cours = true
  local hero = CH('PLAYER')
  if hero ~= nil and (hero.Position.X > 0 or hero.Position.Y > 0) then
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.PassageAmbianceEtangDoyen = {
      carte = attendu,
      x = hero.Position.X,
      y = hero.Position.Y,
      dir = hero.Direction,
    }
  end
  if avec_fondu then GAME:FadeOut(false, 20) end
  GAME:EnterGroundMap('reverie', attendu, 'entrance')
  return true
end

function scene.RestaurerPassage(map, carte)
  local passage = SV ~= nil and SV.Destiny ~= nil and SV.Destiny.PassageAmbianceEtangDoyen or nil
  if passage ~= nil and passage.carte == carte then
    SV.Destiny.PassageAmbianceEtangDoyen = nil
    local hero = CH('PLAYER')
    if hero ~= nil and passage.x ~= nil and passage.y ~= nil then
      GROUND:TeleportTo(hero, passage.x, passage.y, passage.dir or hero.Direction)
      local partenaire = CH('Teammate1')
      if partenaire ~= nil then
        local px, py = scene.PositionPartenaire(map, passage.x, passage.y)
        GROUND:TeleportTo(partenaire, px, py, passage.dir or hero.Direction)
      end
    end
    return true
  end
  return false
end

function scene.EnterCarte(map, carte, state)
  state.sortie_en_cours = false
  state.frames = 0
  cinematique_en_cours = false
  if scene.SynchroniserAmbiance(carte, state, false) then return end
  scene.RestaurerPassage(map, carte)
  scene.SynchroniserDoyen(map, scene.AmbianceDeCarte(carte))
  if scene.JouerPremiereVisite(map, scene.AmbianceDeCarte(carte)) then return end
  GAME:FadeIn(20)
  SOUND:PlayBGM('Luminous Spring.ogg', true)
end

function scene.GameLoadCarte(map, amb, carte, state)
  scene.InitCarte(map, amb, state)
  if scene.SynchroniserAmbiance(carte, state, false) then return end
  scene.RestaurerPassage(map, carte)
  scene.SynchroniserDoyen(map, amb)
  if scene.JouerPremiereVisite(map, amb) then return end
  GAME:FadeIn(20)
  SOUND:PlayBGM('Luminous Spring.ogg', true)
end

function scene.SortieAutorisee(state)
  -- Grâce anti-boucle : un héros qui spawne sur le collider de sortie
  -- (Test Map dev, marqueurs de warp) ne doit pas déclencher le retour
  -- au sentier avant ~45 frames d'Update.
  return state ~= nil and (state.frames or 0) >= 45
end

function scene.UpdateCarte(carte, state)
  if state ~= nil then state.frames = (state.frames or 0) + 1 end
  if mode_dev() and meteo_reverie.AccesDirectDevSansScenario ~= nil
      and meteo_reverie.AccesDirectDevSansScenario() then
    return
  end
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MomentScenario ~= nil
      and meteo_reverie.CarteEtangDoyen() ~= carte then
    scene.SynchroniserAmbiance(carte, state, true)
  end
end

return scene
