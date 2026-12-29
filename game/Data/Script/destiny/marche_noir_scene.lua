require 'origin.common'

-- Marché noir : logique commune des 4 variantes d'ambiance (Mission 2).
--
-- Le ground historique `reverie_marche_noir` (4 calques commutés par script)
-- reste présent comme repli : les anciennes sauvegardes dessus sont
-- redirigées vers la variante du moment (`reverie_marche_noir_aube`, `_jour`,
-- `_crepuscule`, `_nuit`), position exacte du héros conservée via
-- `SV.Destiny.PassageMarcheNoir`, sur le patron de `falaise_promontoire_*`
-- (PassageAmbiancePromontoire). Chaque variante a son propre script
-- d'entrée qui appelle `make(moment)` ci-dessous ; aucun dialogue, passage
-- ou collision ne change, seul le calque porté par le fichier change.
local marche_noir_scene = {}

local DEFS = {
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
}

local NOMS_ACTUALITES = {
  'Cornebre', 'Gloupti', 'Farfuret', 'Roublenard', 'Scorvol', 'Tenefix',
  'Ectoplasma', 'Corboss', 'Mimiqui', 'CornebreGuet', 'Fouinar', 'Cradopaud', 'Miaouss', 'Crocorible',
}


local AMBIANCES = {
  jour = '00 Jour — eau animée',
  aube = '01 Aube — eau animée',
  crepuscule = '02 Crépuscule — eau et braseros animés',
  nuit = '03 Nuit — eau et braseros animés',
}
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


local function make(moment_vise)
  local CARTE = moment_vise == 'legacy' and 'reverie_marche_noir' or ('reverie_marche_noir_' .. moment_vise)
  local marche_noir = require('destiny.souterrain_scene').make(2, DEFS)
  require('destiny.marche_noir_actualites').Brancher(marche_noir, NOMS_ACTUALITES)
  local humeur_precedente = nil
  local sortie_en_cours = false

  local equipe_scene = require('destiny.equipe_scene')
  local cinematique = require('destiny.cinematique')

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

  -- Variante à calque unique : pas de commutation de Layers, seul l'effet
  -- d'ambiance moteur (LUT/palette via SetDestinyAmbiance) est appliqué,
  -- comme le faisait appliquer_ambiance sur le ground historique.
  local function appliquer_effet_ambiance(map)
    if map ~= nil and map.SetDestinyAmbiance ~= nil then
      pcall(function() map:SetDestinyAmbiance(moment_actuel(), false) end)
    end
  end

  if CARTE == 'reverie_marche_noir' then
    appliquer_effet_ambiance = appliquer_ambiance
  end

  local function case_libre(map, x, y)
    if x < 0 or y < 0 then return false end
    if map == nil or map.Width == nil or map.Height == nil or map.GetObstacle == nil then
      return x + 16 <= 672 and y + 16 <= 448
    end
    if x + 16 > map.Width * 8 or y + 16 > map.Height * 8 then return false end
    for cx = math.floor(x / 8), math.floor((x + 15) / 8) do
      for cy = math.floor(y / 8), math.floor((y + 15) / 8) do
        if map:GetObstacle(cx, cy) ~= 0 then return false end
      end
    end
    return true
  end

  local function position_partenaire(map, hx, hy)
    local candidats = {
      {0, 24}, {0, -24}, {-24, 0}, {24, 0},
      {16, 16}, {16, -16}, {-16, 16}, {-16, -16},
    }
    for _, d in ipairs(candidats) do
      local px, py = hx + d[1], hy + d[2]
      if case_libre(map, px, py) then return px, py end
    end
    return hx, math.min(hy + 24, 432)
  end

  local function carte_attendue()
    return 'reverie_marche_noir_' .. moment_actuel()
  end

  -- Restauration de la position exacte après une migration d'ambiance
  -- (patron restaurer_passage de falaise_promontoire_*) : le héros est
  -- replacé au pixel près, le partenaire sur une case libre voisine.
  local function restaurer_passage(map)
    if CARTE == 'reverie_marche_noir' then return end
    local passage = SV ~= nil and SV.Destiny ~= nil and SV.Destiny.PassageMarcheNoir or nil
    if passage == nil or passage.carte ~= CARTE then return end
    SV.Destiny.PassageMarcheNoir = nil
    local hero = CH('PLAYER')
    if hero == nil or passage.x == nil or passage.y == nil then return end
    GROUND:TeleportTo(hero, passage.x, passage.y, passage.dir or hero.Direction)
    local partenaire = CH('Teammate1') or CH('Partner')
    if partenaire ~= nil then
      local px, py = position_partenaire(map, passage.x, passage.y)
      GROUND:TeleportTo(partenaire, px, py, passage.dir or hero.Direction)
    end
  end

  -- Si le moment courant désigne une autre variante (ou toujours, pour le
  -- ground historique), on migre : position du héros stockée, puis entrée
  -- sur la bonne carte. En accès Dev direct sans MomentScenario forcé, la
  -- carte ouverte n'est pas redirigée (patron promontoire/pont) : le
  -- ground historique reste autonome dans l'éditeur avec ses 4 calques.
  local function synchroniser_carte(map, avec_fondu)
    local attendue = carte_attendue()
    if attendue == CARTE then return false end
    if sortie_en_cours then return true end
    if not avec_fondu and meteo ~= nil and meteo.AccesDirectDevSansScenario ~= nil
        and meteo.AccesDirectDevSansScenario() then
      return false
    end
    sortie_en_cours = true
    local hero = CH('PLAYER')
    if hero ~= nil and hero.Position ~= nil and (hero.Position.X > 0 or hero.Position.Y > 0) then
      SV.Destiny = SV.Destiny or {}
      SV.Destiny.PassageMarcheNoir = {
        carte = attendue,
        x = hero.Position.X,
        y = hero.Position.Y,
        dir = hero.Direction,
      }
    end
    if avec_fondu then GAME:FadeOut(false, 20) end
    GAME:EnterGroundMap('reverie', attendue, 'entrance')
    return true
  end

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

local function premiere_arrivee(map)
  local d = SV.Destiny
  if d == nil or d.MarcheNoirIntroEnCours ~= true then return false end
  -- Le banc d'essai PMDO expose parfois le partenaire sous le nom `Partner`,
  -- alors que la sauvegarde joueur emploie `Teammate1`.
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1') or CH('Partner')
  if hero == nil or partenaire == nil then return false end
  local guide = CH('Crocorible')
  local vendeurs = {
    Corboss = CH('Corboss'), Ectoplasma = CH('Ectoplasma'),
    Roublenard = CH('Roublenard'), Mimiqui = CH('Mimiqui'),
  }
  local habitants = {
    Cornebre = CH('Cornebre'), Gloupti = CH('Gloupti'), Farfuret = CH('Farfuret'),
    Scorvol = CH('Scorvol'), Tenefix = CH('Tenefix'),
  }
  local ai_a_restaurer = {}
  for _, nom in ipairs({'Corboss', 'Ectoplasma', 'Roublenard', 'Mimiqui', 'Crocorible',
    'Cornebre', 'Gloupti', 'Farfuret', 'Scorvol', 'Tenefix'}) do
    local vendeur = nom == 'Crocorible' and guide or vendeurs[nom] or habitants[nom]
    if vendeur ~= nil and vendeur.AIEnabled ~= false then
      ai_a_restaurer[#ai_a_restaurer + 1] = vendeur
    end
  end

  -- Visite à la manière de Réverie Town : le héros, le partenaire et
  -- Crocorible restent immobiles près de l'entrée et s'orientent vers
  -- chaque étal pendant que la caméra effectue les travellings.
  local function orienter_groupe(direction)
    GROUND:CharAnimateTurnTo(hero, direction, 4)
    GROUND:CharAnimateTurnTo(partenaire, direction, 4)
    if guide ~= nil then
      GROUND:CharAnimateTurnTo(guide, direction, 4)
    end
  end

  local function cadrer(cam_x, cam_y, duree)
    GAME:MoveCamera(cam_x, cam_y, duree, false)
  end

  marche_noir.SetBusy(true)
  GAME:CutsceneMode(true)
  local ok, erreur = pcall(function()
    AI:DisableCharacterAI(partenaire)
    for _, vendeur in ipairs(ai_a_restaurer) do AI:DisableCharacterAI(vendeur) end

    -- Arrivée en deux temps : laisser le marché se révéler, puis accueillir le duo.
    GROUND:TeleportTo(hero, 320, 384, Direction.Up)
    GROUND:TeleportTo(partenaire, 344, 384, Direction.Up)
    cadrer(332, 360, 1)
    GAME:WaitFrames(60)
    cinematique.Emote(partenaire, 'exclaim', 'EVT_Emote_Exclaim_2')
    GAME:WaitFrames(16)
    parler(partenaire, 'Surprised', 'Oh… c’est donc ça, le marché noir ! Je m’attendais à une petite échoppe cachée, pas à tout un quartier.')
    GROUND:CharAnimateTurnTo(hero, Direction.UpLeft, 4)
    GAME:WaitFrames(12)
    GROUND:CharAnimateTurnTo(hero, Direction.UpRight, 4)
    penser(hero, 'Surprised', 'Il y a vraiment de tout, ici… et tout le monde a l’air de se connaître.')

    if guide ~= nil then
      GROUND:CharAnimateTurnTo(guide, Direction.Down, 4)
      GAME:WaitFrames(12)
      regarder(guide, partenaire)
      parler(guide, 'Happy', 'Par ici… Restez près de moi, je vous conduis au marché noir. Je vais vous montrer les étals et les passages importants.')
      regarder(partenaire, guide)
      parler(partenaire, 'Happy', 'Volontiers ! On a entendu parler de l’endroit, mais on ne savait pas à quoi s’attendre.')
      parler(guide, 'Normal', 'C’est souvent comme ça la première fois. Regardez bien autour de vous : ici, on peut vite se laisser distraire.')
      GROUND:CharSetEmote(partenaire, 'question', 1)
      parler(partenaire, 'Normal', 'Tu veux dire, par les étals ?')
      regarder(guide, partenaire)
      parler(guide, 'Happy', 'Par les étals, les rumeurs… et parfois par une caisse qui n’a rien demandé !')
      parler(partenaire, 'Normal', 'Tout le monde a l’air de se connaître, même ceux qui se disputent.')
      parler(guide, 'Happy', 'Ça fait partie des habitudes. Ici, ça crie un peu, puis ça finit par se régler autour d’un comptoir.')
    end

    -- Le premier plan prend le pouls du quartier sur la table de gauche.
    orienter_groupe(Direction.UpLeft)
    cadrer(256, 224, 140)
    GAME:WaitFrames(24)
    local cornebre = habitants.Cornebre
    local gloupti = habitants.Gloupti
    local farfuret = habitants.Farfuret
    if cornebre ~= nil then
      GROUND:CharSetEmote(cornebre, 'exclaim', 1)
      parler(cornebre, 'Worried', 'La caisse de Corboss a éternué. Je te jure que je l’ai entendue !')
    end
    if gloupti ~= nil then
      parler(gloupti, 'Happy', 'Si c’est la caisse de pommes, moi je veux bien enquêter.')
    end
    if farfuret ~= nil then
      GROUND:CharSetEmote(farfuret, 'question', 1)
      parler(farfuret, 'Worried', 'Le premier qui l’ouvre nettoie la salle !')
    end
    parler(partenaire, 'Surprised', 'Ils parlent vraiment tous de cette caisse ?')
    if guide ~= nil then
      parler(guide, 'Happy', 'Seulement depuis qu’elle a commencé à grincer. Allons d’abord voir le patron.')
    end
    GAME:WaitFrames(20)

    -- 1. Corboss tient le comptoir central et veille aux règles du marché.
    orienter_groupe(Direction.Up)
    cadrer(336, 168, 120)
    GAME:WaitFrames(20)
    local corboss = vendeurs.Corboss
    if corboss ~= nil then
      GROUND:CharAnimateTurnTo(corboss, Direction.Down, 4)
      parler(guide, 'Normal', 'Là-bas, c’est le comptoir de Corboss. C’est lui qui veille aux échanges et qui règle les histoires quand deux clients ne sont pas d’accord.')
      parler(corboss, 'Happy', 'Tant qu’on se parle avant de s’énerver, ça se passe plutôt bien.')
      parler(partenaire, 'Normal', 'Et si je veux juste regarder ?')
      parler(corboss, 'Normal', 'Alors tu regardes. Personne n’a à acheter pour avoir le droit de faire un tour.')
      parler(partenaire, 'Happy', 'Bon. Je peux donc regarder encore un peu avant de choisir.')
      parler(corboss, 'Happy', 'Exactement. Les curieux sont les bienvenus aussi.')
      parler(guide, 'Normal', 'Demande le prix, vérifie ce qu’on te propose, puis décide. C’est la règle la plus utile ici.')
      GROUND:CharSetEmote(corboss, 'sweating', 1)
      parler(corboss, 'Worried', 'Et les caisses fermées, on n’y touche pas. Même si un Cornebre raconte qu’elles éternuent.')
      if cornebre ~= nil then
        parler(cornebre, 'Worried', 'Mais je l’ai entendue !')
      end
      parler(partenaire, 'Surprised', 'D’accord… je vais éviter de lui poser des questions, à la caisse.')
      GAME:WaitFrames(20)
    end

    -- 2. Ectoplasma renseigne sur les objets et les offres de son étal.
    local ectoplasma = vendeurs.Ectoplasma
    orienter_groupe(Direction.UpLeft)
    cadrer(160, 184, 150)
    GAME:WaitFrames(20)
    if ectoplasma ~= nil then
      GROUND:CharAnimateTurnTo(ectoplasma, Direction.Down, 4)
      parler(partenaire, 'Surprised', 'Oh ! Regarde tout ce qu’il y a là. Je ne reconnais même pas la moitié de ces objets.')
      parler(guide, 'Normal', 'Ectoplasma connaît bien les marchandises. Demande-lui à quoi sert un objet et compare les offres avant de choisir.')
      parler(ectoplasma, 'Happy', 'C’est le bon réflexe. Ce qui est exposé est à vendre, mais demande avant de prendre : certains objets se ressemblent sans servir à la même chose.')
      parler(partenaire, 'Normal', 'Et si je ne sais toujours pas lequel choisir ?')
      parler(ectoplasma, 'Normal', 'Tu peux prendre ton temps. Je préfère répondre à trois questions plutôt que voir quelqu’un regretter son achat.')
      parler(guide, 'Normal', 'Et si tu prépares une exploration, dis-le-lui. Il saura te montrer les objets qui peuvent t’être utiles.')
      parler(partenaire, 'Happy', 'Je vais déjà essayer de comprendre ce qu’il y a sur l’étal !')
      parler(guide, 'Happy', 'Tu vois ? Ici, on peut regarder sans se faire pousser vers la sortie… ni vers la caisse.')
      parler(partenaire, 'Happy', 'Ça me plaît déjà, ce marché.')
      penser(hero, 'Normal', 'Mieux vaut comprendre ce qu’on emporte avant de le mettre dans son sac.')
      GAME:WaitFrames(20)
    end

    -- 3. Roublenard échange surtout des gemmes contre des cartes et des tuyaux.
    local roublenard = vendeurs.Roublenard
    orienter_groupe(Direction.UpRight)
    cadrer(416, 192, 180)
    GAME:WaitFrames(20)
    local scorvol, tenefix = habitants.Scorvol, habitants.Tenefix
    if roublenard ~= nil then
      GROUND:CharAnimateTurnTo(roublenard, Direction.Down, 4)
      parler(guide, 'Normal', 'De l’autre côté, c’est la table de Roublenard. Il échange des gemmes contre des plans et des renseignements sur les galeries.')
      parler(partenaire, 'Surprised', 'Ah, c’est donc ça, les gemmes dont tout le monde parle ?')
      parler(partenaire, 'Normal', 'On peut voir le plan avant de décider si on l’échange ?')
      parler(roublenard, 'Happy', 'Bien sûr. Tu le regardes, tu me poses tes questions, et après seulement tu te décides.')
      if scorvol ~= nil then
        parler(scorvol, 'Worried', 'Tu pourrais au moins finir le plan avant de le vendre. Le mien s’arrête au milieu du lac !')
      end
      if tenefix ~= nil then
        parler(tenefix, 'Normal', 'Et ma gemme est déjà dans sa poche. Je me demande comment il fait.')
      end
      parler(roublenard, 'Happy', 'Un bon plan, ça vaut une gemme… et un brouillon, ça vaut une discussion. C’est pour ça qu’on se met d’accord avant !')
      parler(partenaire, 'Worried', 'Et si je ne suis pas sûr que le plan soit bon ?')
      parler(guide, 'Normal', 'Tu demandes des détails. Si ça ne te convainc pas, tu gardes ta gemme.')
      parler(roublenard, 'Normal', 'Voilà. Je préfère qu’on négocie avant plutôt qu’on se dispute après.')
      penser(hero, 'Normal', 'Les gemmes ont l’air précieuses ici. Il faudra bien réfléchir avant d’en échanger une.')
      GAME:WaitFrames(20)
    end

    -- 4. Mimiqui sert de repère et connaît les sorties du réseau souterrain.
    local mimiqui = vendeurs.Mimiqui
    orienter_groupe(Direction.UpRight)
    cadrer(512, 184, 110)
    GAME:WaitFrames(20)
    if mimiqui ~= nil then
      GROUND:CharAnimateTurnTo(mimiqui, Direction.Down, 4)
      parler(guide, 'Normal', 'Et Mimiqui, lui, connaît tous les passages. Si vous cherchez la sortie ou si vous vous perdez, demandez-lui.')
      parler(partenaire, 'Normal', 'Tu sais vraiment où mènent toutes les galeries ?')
      parler(mimiqui, 'Happy', 'Je sais surtout comment retrouver la sortie. La galerie de gauche remonte vers Réverie.')
      parler(mimiqui, 'Normal', 'Et l’entrée par laquelle vous êtes arrivés est juste au sud. Les galeries se ressemblent, alors gardez ces deux repères en tête.')
      parler(partenaire, 'Worried', 'Et si je me trompe de chemin ?')
      parler(mimiqui, 'Normal', 'Tu reviens me voir. Je ne bouge pas d’ici.')
      parler(partenaire, 'Happy', 'D’accord. Ça, je devrais pouvoir m’en souvenir.')
    end
    GAME:WaitFrames(20)

    -- Retour de la caméra sur le groupe resté près de l'entrée.
    cadrer(332, 352, 170)
    GAME:WaitFrames(20)
    if guide ~= nil then
      regarder(guide, partenaire)
      regarder(partenaire, guide)
      regarder(hero, guide)
      parler(guide, 'Happy', 'Et voilà, vous avez vu l’essentiel. Le reste, vous le découvrirez en discutant avec les gens.')
      GROUND:CharSetEmote(partenaire, 'sweating', 1)
      parler(partenaire, 'Worried', 'Ça fait beaucoup à retenir d’un coup !')
      parler(guide, 'Normal', 'Pas besoin de tout retenir. Pour les objets, Ectoplasma. Pour les chemins, Mimiqui. Et pour les échanges, tu prends ton temps.')
      parler(partenaire, 'Happy', 'Ça, je peux retenir. Merci pour la visite !')
      parler(guide, 'Happy', 'Avec plaisir. Regardez autant que vous voulez, et appelez-moi si vous avez besoin d’un coup de main.')
    end
    penser(hero, 'Happy', 'Je ne connais pas encore tous les recoins, mais je sais déjà par où commencer.')
    GAME:WaitFrames(20)
    GROUND:EntTurn(hero, Direction.Up)
    GROUND:EntTurn(partenaire, Direction.Up)
    UI:ResetSpeaker()
    GAME:WaitFrames(30)
  end)

  UI:ResetSpeaker()
  if not ok then print('[Destiny] Première arrivée au Marché noir interrompue : ' .. tostring(erreur)) end
  for _, vendeur in ipairs(ai_a_restaurer) do
    pcall(function() AI:EnableCharacterAI(vendeur) end)
  end
  d.MarcheNoirIntroEnCours = nil
  d.MarcheNoirVisite = true
  pcall(function() equipe_scene.Suivre(partenaire, hero) end)
  pcall(function() GAME:MoveCamera(0, 0, 1, true) end)
  marche_noir.SetBusy(false)
  GAME:CutsceneMode(false)
  return true
end

  local init_base = marche_noir.Init
  function marche_noir.Init(map)
    init_base(map)
    sortie_en_cours = false
    humeur_precedente = nil
    appliquer_effet_ambiance(map, true)
  end

  local enter_base = marche_noir.Enter
  function marche_noir.Enter(map)
    -- Migration d'ambiance d'abord (avant le FadeIn de souterrain_scene) :
    -- si une redirection part, la carte neuve restaurera la position exacte
    -- via PassageMarcheNoir. premiere_arrivee ne pose CutsceneMode qu'après
    -- ses gardes et le rabaisse dans tous les cas (voir son pcall).
    if synchroniser_carte(map, false) then return end
    enter_base(map)
    restaurer_passage(map)
    appliquer_effet_ambiance(map, true)
    premiere_arrivee(map)
  end

  local game_load_base = marche_noir.GameLoad
  function marche_noir.GameLoad(map)
    -- Le GameLoad de souterrain_scene appelle m.Init puis m.Enter : il
    -- atteint donc le Enter ci-dessus (avec les mêmes gardes), puis on
    -- réapplique l'ambiance si aucune migration n'est partie.
    game_load_base(map)
    if not sortie_en_cours then appliquer_effet_ambiance(map, true) end
  end

  local update_base = marche_noir.Update
  function marche_noir.Update(map, time)
    update_base(map, time)
    appliquer_effet_ambiance(map, false)
    -- Un MomentScenario peut changer le moment pendant la visite : on
    -- migre alors vers la variante correspondante (patron promontoire).
    if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MomentScenario ~= nil
        and carte_attendue() ~= CARTE then
      synchroniser_carte(map, true)
    end
  end

  -- Comptoirs PMU (Mission 3) : toucher le comptoir depuis le sud
  -- déclenche le dialogue du marchand (son MapChar, masqué derrière le
  -- buste, reste l'acteur du dialogue et de la cinématique).
  local function brancher_comptoir(nom_comptoir, nom_vendeur)
    marche_noir[nom_comptoir .. '_Touch'] = function(obj, hero)
      if hero ~= nil and hero.EntName ~= 'PLAYER' then return end
      if marche_noir.IsBusy() then return end
      local vendeur = CH(nom_vendeur)
      local action = marche_noir[nom_vendeur .. '_Action']
      if vendeur ~= nil and action ~= nil then action(vendeur, hero) end
    end
  end
  brancher_comptoir('ComptoirEctoplasma', 'Ectoplasma')
  brancher_comptoir('ComptoirCorboss', 'Corboss')
  brancher_comptoir('ComptoirMimikyu', 'Mimiqui')

  return marche_noir
end

marche_noir_scene.make = make
return marche_noir_scene
