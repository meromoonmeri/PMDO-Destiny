--[[ init.lua — Quiz de personnalité PMD Destiny (map personality_test)
     Arrivée : enchaînement depuis intro_halo (intro halo arc-en-ciel +
     titres voice-over + transition blanche) — voir
     Data/Script/destiny/ground/intro_halo/init.lua.
     Flux (schéma de sélection complet, code entièrement rédigé pour
     PMD Destiny) :
       purge de l'équipe par défaut → 20 questions sans compteur affiché
       → nature (max de points, réponses récentes en départage) → ruban
       incolore sur fond bleu EoS, maintien puis relâchement du joueur :
       révélation centrée, teintée selon le type du starter
       → recommandation selon la nature ou choix libre
       → sexe → talent → confirmation → choix du partenaire (pool complet, espèce
       différente du héros) → sexe + talent du partenaire → NOM du
       partenaire (NameMenu + confirmation) → la faille du rêve : héros
       endormi dans la prairie du réveil (zrv2_zone_reveil_nuit), puis scène
       du partenaire sur cliffdaytest (version nuit) → donjon Bois Perdus
       (4 étages à l’aller, 4 au retour) → retrouvailles dans la même prairie.
     Données : questions et recommandations dans quiz_data.lua ; 85 choix
     source dans starters_source.lua, plus les choix Destiny sans doublon.
]]

require 'origin.common'

local quiz_data = require 'destiny.ground.personality_test.quiz_data'
local starter_pool = require 'destiny.starter_pool'
local talents_depart = require 'destiny.talents_depart'
local recrutement = require 'destiny.recrutement'

local personality_test = {}

-- Entrées FrameInput.InputType de RogueEssence (PMDC 0.8.12) :
-- 0 = Confirm, 29 = LeftMouse, 30 = RightMouse. IsInputDown lit l'état de la frame courante.
local INPUT_CONFIRM = 0
local INPUT_LEFT_MOUSE = 29
local INPUT_RIGHT_MOUSE = 30
local CHARGE_MAX = 150 -- secours sans VFX : environ 2,5 s à 60 images/s

-- ----------------------------------------------------------------- helpers

-- Chaque lettre reçoit une couleur de l'arc-en-ciel (itération UTF-8 sûre).
local function arc_en_ciel(texte)
  local teintes = { '#FF4D4D', '#FF9E2B', '#FFE12B', '#8CE02B', '#2BD9FF', '#3B76FF', '#A64DFF' }
  local out, i = {}, 0
  for car in texte:gmatch('[%z\1-\127\194-\244][\128-\191]*') do
    if car == ' ' or car == '-' then
      table.insert(out, car)
    else
      table.insert(out, '[color=' .. teintes[(i % #teintes) + 1] .. ']' .. car .. '[color]')
      i = i + 1
    end
  end
  return table.concat(out)
end

local function hex_rgb(hex)
  if type(hex) ~= 'string' then return nil end
  local r = tonumber(hex:sub(2, 3), 16)
  local g = tonumber(hex:sub(4, 5), 16)
  local b = tonumber(hex:sub(6, 7), 16)
  if r == nil or g == nil or b == nil then return nil end
  return r, g, b
end

local function melanger_hex(debut_hex, fin_hex, ratio)
  local r1, g1, b1 = hex_rgb(debut_hex)
  local r2, g2, b2 = hex_rgb(fin_hex)
  if r1 == nil or r2 == nil then return debut_hex or fin_hex or '#FFFFFF' end
  ratio = math.max(0, math.min(1, ratio or 0))
  return string.format('#%02X%02X%02X',
    math.floor(r1 + (r2 - r1) * ratio + 0.5),
    math.floor(g1 + (g2 - g1) * ratio + 0.5),
    math.floor(b1 + (b2 - b1) * ratio + 0.5))
end

-- Nom du starter coloré selon son type. Pour un double type, le nom forme
-- un dégradé lettre par lettre entre les deux couleurs de types.
local function nom_colore_type(starter)
  local couleurs = starter.couleurs_types or {}
  if #couleurs == 0 and starter.couleur_type ~= nil then
    couleurs = { starter.couleur_type }
  end
  if #couleurs == 0 then return starter.nom end
  if #couleurs == 1 then
    return '[color=' .. couleurs[1] .. ']' .. starter.nom .. '[color]'
  end

  local lettres = {}
  for car in starter.nom:gmatch('[%z\1-\127\194-\244][\128-\191]*') do
    table.insert(lettres, car)
  end
  local visibles = 0
  for _, car in ipairs(lettres) do
    if car ~= ' ' and car ~= '-' then visibles = visibles + 1 end
  end
  local out, rang = {}, 0
  for _, car in ipairs(lettres) do
    if car == ' ' or car == '-' then
      table.insert(out, car)
    else
      local ratio = 0
      if visibles > 1 then ratio = rang / (visibles - 1) end
      local couleur = melanger_hex(couleurs[1], couleurs[2], ratio)
      table.insert(out, '[color=' .. couleur .. ']' .. car .. '[color]')
      rang = rang + 1
    end
  end
  return table.concat(out)
end

local function entree_maintenue(id)
  local ok, down = pcall(function() return GAME:IsInputDown(id) end)
  return ok and down == true
end

local function geste_etoile_maintenu()
  -- Souris (clic gauche ou droit) ou Confirm pour les configurations clavier.
  return entree_maintenue(INPUT_RIGHT_MOUSE)
    or entree_maintenue(INPUT_LEFT_MOUSE)
    or entree_maintenue(INPUT_CONFIRM)
end

local function borner(valeur, minimum, maximum)
  if valeur < minimum then return minimum end
  if valeur > maximum then return maximum end
  return valeur
end

-- Position de la souris dans l'écran interne 320×240.
-- MouseLoc est exprimé en pixels de fenêtre : on retire le zoom de PMDO.
-- Tant que la souris est à (0, 0) ou hors cadre, on renvoie le centre
-- de l'étoile avec souris_ok = false pour éviter de tirer vers le coin.
local function souris_ecran()
  local ok, x, y = pcall(function()
    local loc = _GAME.MetaInputManager.MouseLoc
    local zoom = RogueEssence.Content.GraphicsManager.WindowZoom
    if type(zoom) ~= "number" or zoom < 1 then zoom = 1 end
    return loc.X / zoom, loc.Y / zoom
  end)
  if ok and type(x) == "number" and type(y) == "number"
     and x > 0 and y > 0 and x < 320 and y < 240 then
    return borner(x, 8, 312), borner(y, 8, 232), true
  end
  return 160, 104, false
end

local function nature_par_slug(slug)
  for _, n in ipairs(quiz_data.natures) do
    if n.slug == slug then return n end
  end
  return nil
end

local function calculer_nature(scores, historique)
  local best_score = -1
  for _, n in ipairs(quiz_data.natures) do
    local s = scores[n.slug] or 0
    if s > best_score then best_score = s end
  end

  local candidats = {}
  for _, n in ipairs(quiz_data.natures) do
    if (scores[n.slug] or 0) == best_score then
      table.insert(candidats, n.slug)
    end
  end

  -- En cas d'égalité parfaite, ce sont les réponses les plus récentes qui
  -- départagent les natures encore à égalité (et non l'ordre de la liste).
  historique = historique or {}
  for idx = #historique, 1, -1 do
    if #candidats <= 1 then break end
    local points = historique[idx] or {}
    local meilleur_local = -1
    for _, slug in ipairs(candidats) do
      local s = points[slug] or 0
      if s > meilleur_local then meilleur_local = s end
    end
    local retenus = {}
    for _, slug in ipairs(candidats) do
      if (points[slug] or 0) == meilleur_local then
        table.insert(retenus, slug)
      end
    end
    candidats = retenus
  end

  return candidats[1]
end

-- Animation principale de la révélation.
--
-- ScriptableMenu est un InteractableMenu de RogueEssence dont le callback
-- Lua est appelé à chaque frame. Ce callback ne doit jamais attendre : il
-- déplace seulement les MenuDirTex, choisit les poses du halo/de l'étoile,
-- lit les entrées courantes, puis ferme le menu quand la scène est terminée.
-- Le script principal reprend ensuite après UI:WaitForChoice().
--
-- Le menu hôte est placé entièrement hors écran. L'overlay plein écran est
-- volontairement débordant (-16 en x/y) afin qu'un sprite centré ou presque
-- sur le point de la souris ne soit pas coupé par la zone du menu.
-- V4 : ruban d'aura EoS adapté, rendue en banques natives PMDO.
-- Le fond opaque est un calque de menu temporaire : la carte Dream reste intacte.
-- Provenances : art/source/ruban_aura_v4/ et art/source/quiz_etoile_v3/.
local function former_etoile_fluide(starter, options)
  options = options or {}
  local incolore = options.incolore == true
  local type_slug = incolore and 'Normal' or (starter.etoile_type or 'Normal')
  local palettes = {Normal=true, Feu=true, Eau=true, Plante=true, Electrik=true, Glace=true, Tenebres=true}
  if not palettes[type_slug] then type_slug = 'Normal' end
  local etat = {frames=0, charge=0, delai=0, etape=incolore and 'apparition' or 'revelation',
    arme=false, entree_vue=false, secours=false, ferme=false, termine=false, erreur=false,
    fond_pose=-1, forme_pose=-1, aura_pose=-1, souffle=false}
  local fond, forme, aura, fond_anim, forme_anim, aura_anim
  local diagnostics = {}
  local function signaler(etape, err)
    if diagnostics[etape] then return end
    diagnostics[etape] = true
    print('[Destiny] ruban V4 (' .. etape .. ') : ' .. tostring(err))
  end
  local function son(nom)
    local ok, err = pcall(function() SOUND:PlayBattleSE('Destiny_Quiz_Etoile_' .. nom .. '_V3') end)
    if not ok then signaler('son ' .. nom, err) end
  end
  local function souffle(actif)
    if actif == etat.souffle then return end
    etat.souffle = actif
    local ok, err = pcall(function()
      if actif then SOUND:LoopBattleSE('Destiny_Quiz_Etoile_Souffle_V3')
      else SOUND:FadeOutBattleSE('Destiny_Quiz_Etoile_Souffle_V3', 10) end
    end)
    if not ok then signaler('boucle sonore', err) end
  end
  local function fermer()
    if etat.ferme then return end
    souffle(false)
    etat.ferme = true
    local ok, err = pcall(function() _MENU:RemoveMenu() end)
    if not ok then etat.erreur=true;signaler('fermeture',err) end
  end
  local function pose(anim, valeur, cle)
    if etat[cle] ~= valeur then
      anim.StartFrame=valeur;anim.EndFrame=valeur;etat[cle]=valeur
    end
  end
  local function afficher()
    local fp, sp, ap = 0, 25, 0
    if etat.etape == 'apparition' then
      sp=math.max(1,math.min(24,etat.frames));ap=0
    elseif etat.etape == 'maintien' then
      fp=1+math.min(47,math.floor(etat.charge/420*47))
      sp=25+math.floor(etat.frames/2)%24
      ap=math.floor(etat.frames/2)%48
    elseif etat.etape == 'pret' then
      fp=49+math.floor(etat.delai/3)%16
      sp=25+math.floor(etat.frames/2)%24
      ap=72+math.floor(etat.frames/3)%24
    elseif etat.etape == 'revelation' then
      local t=etat.frames
      fp=65+math.min(15,math.floor(t/2))
      sp=49+math.min(31,math.floor(t/2))
      if t>=64 then sp=81+math.floor((t-64)/3)%16 end
      ap=t<48 and (48+math.min(23,math.floor(t/2))) or (72+math.floor(t/3)%24)
    end
    pose(fond_anim,fp,'fond_pose');pose(forme_anim,sp,'forme_pose');pose(aura_anim,ap,'aura_pose')
    -- En attente, pas de cercles tournants : l'objet reste lisible comme le ruban.
    aura.Loc = (etat.etape=='attente' or etat.etape=='apparition') and
      RogueElements.Loc(-500,-500) or RogueElements.Loc(16,16)
  end
  local function maj_interne()
    etat.frames=etat.frames+1
    if not incolore then
      if etat.frames==1 then son('Revelation') end
      afficher()
      if etat.frames>=180 then etat.termine=true;fermer() end
      return
    end
    local mx,my,souris_ok=souris_ecran()
    local touche=entree_maintenue(INPUT_CONFIRM)
    local gauche=entree_maintenue(INPUT_LEFT_MOUSE)
    local droite=entree_maintenue(INPUT_RIGHT_MOUSE)
    local brut=touche or gauche or droite
    if not brut then etat.arme=true end
    local dans_ruban=souris_ok and math.abs(mx-160)<=78 and math.abs(my-120)<=70
    local actif=etat.arme and (touche or ((gauche or droite) and dans_ruban))
    if actif then etat.entree_vue=true end
    if etat.frames>=2700 and not etat.entree_vue then etat.secours=true end
    actif=actif or etat.secours
    if etat.etape=='apparition' then
      if etat.frames>=24 then etat.etape='attente' end
    elseif etat.etape=='attente' then
      if actif then etat.etape='maintien';etat.charge=0;son('Toucher');souffle(true) end
    elseif etat.etape=='maintien' then
      if not actif then
        -- Comme EoS : relâcher trop tôt réinitialise le maintien, pas de cumul de clics.
        etat.etape='attente';etat.charge=0;souffle(false)
      else
        etat.charge=etat.charge+1
        if etat.charge>=420 then
          etat.etape='pret';etat.delai=0;souffle(false);son('Pret')
        end
      end
    elseif etat.etape=='pret' then
      etat.delai=etat.delai+1
      -- Relâchement explicite après une brève respiration, comme le ruban EoS.
      if etat.delai>=45 and (not brut or etat.secours) then etat.termine=true;fermer() end
    end
    afficher()
  end
  local function maj_menu(_input)
    if etat.ferme then return end
    local ok,err=pcall(maj_interne)
    if not ok then etat.erreur=true;signaler('mise à jour',err);fermer() end
  end
  local ok,hote=pcall(function()
    local menu=RogueEssence.Menu.ScriptableMenu('DESTINY_QUIZ_RUBAN_V4',400,400,16,16,maj_menu)
    local overlay=RogueEssence.Menu.SummaryMenu('DESTINY_QUIZ_RUBAN_V4_OVERLAY',
      RogueElements.Rect.FromPoints(RogueElements.Loc(-16,-16),RogueElements.Loc(336,256)))
    menu.Borderless=true;overlay.Borderless=true
    local tex=RogueEssence.Menu.MenuDirTex.TexType.Object or RogueEssence.Menu.MenuDirTex.TexType.OBJ
    local function couche(label,banque,x,y)
      local anim=RogueEssence.Content.AnimData(banque,1);anim.StartFrame=0;anim.EndFrame=0
      local element=RogueEssence.Menu.MenuDirTex(label,RogueElements.Loc(x,y),tex,anim)
      overlay.Elements:Add(element);return element,anim
    end
    fond,fond_anim=couche('DESTINY_FOND_EOS','Quiz_Ruban_Fond_Aura_V5',16,16)
    -- Pendentif puis aura : les petits éclats passent aussi devant les facettes.
    forme,forme_anim=couche('DESTINY_RUBAN_V4','Quiz_Ruban_Forme_'..type_slug..'_V4',80,28)
    aura,aura_anim=couche('DESTINY_AURA_V3','Quiz_Etoile_Aura_'..type_slug..'_V3',16,16)
    menu.LowerSummaryMenus:Insert(0,overlay)
    afficher();return menu
  end)
  if not ok or hote==nil then signaler('construction',hote);return false end
  local ouvert,err=pcall(function() UI:SetCustomMenu(hote) end)
  if not ouvert then souffle(false);signaler('ouverture',err);return false end
  UI:WaitForChoice()
  souffle(false)
  return etat.termine and not etat.erreur,160,120
end

-- Révélation V4 : ruban incolore, maintien continu puis relâchement,
-- fond bleu tramé et révélation sur lumière crème adaptés de la scène du ruban EoS.
local function reveler_starter(nature, starter)
  UI:ResetSpeaker()
  UI:WaitShowVoiceOver("L'analyse est terminée...", -1)
  UI:WaitShowVoiceOver("Un ruban sans couleur apparaît au cœur de ton rêve...\nIl attend la teinte de ton aura.", -1)
  UI:WaitShowVoiceOver("Maintiens le ruban ou la touche de confirmation pendant que ton aura se rassemble.\nRelâche quand il scintille pour révéler sa couleur !", -1)

  -- Phase 1 : ruban vierge, maintien continu puis relâchement avant la couleur.
  local ok_incolore, ancre_x, ancre_y = former_etoile_fluide(starter, { incolore = true })
  if not ok_incolore then ancre_x, ancre_y = nil, nil end

  -- Chemin V3 : maintien puis relâchement, révélation centrée sur fond temporaire.
  -- Le secours ci-dessous ne sert que si le menu
  -- scriptable ou l'un de ses sprites ne peut pas être construit ; même
  -- dans ce cas, aucun fond n'est remplacé et rien n'est écrit en bas.
  if not former_etoile_fluide(starter, { auto = true, ancre_x = ancre_x, ancre_y = ancre_y }) then
    -- Évite qu'une pression déjà maintenue pour fermer la boîte de dialogue
    -- soit comptée comme le début du geste (attente bornée à deux secondes).
    local attente_relachement = 0
    while geste_etoile_maintenu() and attente_relachement < 120 do
      GAME:WaitFrames(1)
      attente_relachement = attente_relachement + 1
    end

    local charge = 0
    local seuil_sonore = 0
    local frames_total = 0
    local entree_vue = false
    local mode_secours = false

    while charge < CHARGE_MAX do
      local maintenu = geste_etoile_maintenu()
      if maintenu then entree_vue = true end

      if mode_secours or maintenu then
        charge = math.min(CHARGE_MAX, charge + 1)
      else
        charge = math.max(0, charge - 0.35)
      end

      frames_total = frames_total + 1
      -- Dernier anti-blocage : si aucune entrée n'a jamais été détectée
      -- (configuration ou rejeu sans souris), la scène finit seule.
      if frames_total >= 2700 and not entree_vue then
        mode_secours = true
      end

      local nouveau_seuil = math.floor((charge / CHARGE_MAX) * 5)
      if nouveau_seuil > seuil_sonore then
        seuil_sonore = nouveau_seuil
        if seuil_sonore < 5 then SOUND:PlaySE('Menu/Skip') end
      elseif nouveau_seuil < seuil_sonore then
        seuil_sonore = nouveau_seuil
      end
      GAME:WaitFrames(1)
    end
  end
  SOUND:PlayBattleSE('EVT_Battle_Flash')
  GAME:FadeOut(true, 8)
  GAME:FadeIn(24)
  GAME:WaitFrames(35)

  -- Le fond Dream de la carte n'a jamais été remplacé : il reste donc tel
  -- quel derrière le portrait natif du starter. Le nom vide évite le
  -- préfixe « Nom : » ; la phrase porte le nom coloré selon le type.
  UI:ResetSpeaker()
  UI:SetSpeaker('', false, starter.espece, starter.forme, 'normal', Gender.Genderless)
  UI:SetSpeakerEmotion('Happy')
  UI:WaitShowDialogue('Quelqu’un comme toi serait ' .. nom_colore_type(starter) .. ' !')
  UI:ResetSpeaker()

  UI:WaitShowVoiceOver('Nature [color=' .. nature.hex .. ']' .. nature.fr .. '[color].\n' ..
    (nature.description or ''), -1)
end

local construire_pool = starter_pool.construire

-- Le menu de sélection natif PMDO utilise le même portrait bordé que le
-- sélecteur du projet de référence. Les libellés propres à Destiny gardent la
-- distinction entre formes et le replay continue d'enregistrer un indice.
local function choisir_dans_pool(pool, titre)
  local labels = {}
  for _, s in ipairs(pool) do table.insert(labels, s.nom) end

  if _DATA.CurrentReplay ~= nil then
    UI:BeginMultiPageMenu(16, 16, 112, titre, labels, 12, 1, -1)
    UI:WaitForChoice()
    return pool[UI:ChoiceResult()]
  end

  local ListType = luanet.import_type('System.Collections.Generic.List`1')
  local StartChar = luanet.import_type('RogueEssence.Data.StartChar')
  local choix = LUA_ENGINE:MakeGenericType(ListType, { StartChar }, {})
  for _, s in ipairs(pool) do
    local id = RogueEssence.Dungeon.MonsterID(s.espece, s.forme, 'normal', Gender.Genderless)
    choix:Add(StartChar(id, s.nom))
  end
  local function selection(index)
    local code = index + 1
    _DATA:LogUIPlay(code)
    UI:GetChoiceAction(code):Invoke()
  end
  local menu = RogueEssence.Menu.ChooseMonsterMenu(titre, choix, 0, selection, nil, false, 12)
  UI:SetCustomMenu(menu)
  UI:WaitForChoice()
  return pool[UI:ChoiceResult()]
end

local function choisir_genre(question)
  UI:BeginChoiceMenu(question, { "Garçon", "Fille", "Non-binaire" }, 1, 1)
  UI:WaitForChoice()
  local choix = UI:ChoiceResult()
  if choix == 2 then return Gender.Female end
  if choix == 3 then return Gender.Genderless end
  return Gender.Male
end

-- ------------------------------------------------------------- map callbacks

function personality_test.Init(map)
end

function personality_test.Enter(map)
  personality_test.PlotScripting()
end

function personality_test.Exit(map)
end

function personality_test.Update(map)
end

function personality_test.GameSave(map)
end

function personality_test.GameLoad(map)
  personality_test.PlotScripting()
end

function personality_test.PlotScripting()
  if SV.Destiny ~= nil and (SV.Destiny.ReveilFait or SV.Destiny.PartenaireParti) then
    -- la séquence du rêve est déjà engagée : ne jamais renvoyer le héros
    -- vers une autre ville pendant qu'il est encore allongé.
    GAME:FadeIn(20)
    return
  end
  personality_test.Quiz()
end

-- ------------------------------------------------------------ scène du quiz

function personality_test.Quiz()
  GAME:CutsceneMode(true)
  -- Seul le fond du rêve et les menus doivent être visibles pendant le quiz.
  GROUND:Hide('PLAYER')
  UI:ResetSpeaker()
  -- arrivée depuis l'intro halo : le fondu blanc se lève sur le fond Dream
  GAME:FadeIn(40)
  SOUND:PlayBGM("Welcome to the World of Pokémon!.ogg", true)
  GAME:WaitFrames(20)

  -- purge de l'équipe par défaut créée par la Nouvelle partie (missingno) :
  -- le héros est créé par le quiz lui-même
  local party_count = _DATA.Save.ActiveTeam.Players.Count
  for ii = 1, party_count, 1 do
    _DATA.Save.ActiveTeam.Players:RemoveAt(0)
  end
  local assembly_count = GAME:GetPlayerAssemblyCount()
  for i = 1, assembly_count, 1 do
    _DATA.Save.ActiveTeam.Assembly:RemoveAt(0)
  end

  -- 20 questions — chaque choix distribue +4/+2 sur les 16 natures.
  -- Aucun compteur n'est affiché : seules les situations comptent.
  local scores = {}
  local historique_reponses = {}
  for _, n in ipairs(quiz_data.natures) do scores[n.slug] = 0 end

  for _, q in ipairs(quiz_data.questions) do
    local intitules = {}
    for _, c in ipairs(q.choix) do table.insert(intitules, c.texte) end
    UI:BeginChoiceMenu(q.texte, intitules, 1, 1)
    UI:WaitForChoice()
    local choix = UI:ChoiceResult()
    local points_choisis = q.choix[choix].points
    table.insert(historique_reponses, points_choisis)
    for slug, pts in pairs(points_choisis) do
      scores[slug] = (scores[slug] or 0) + pts
    end
  end

  -- nature = score maximal, départagée par les réponses récentes.
  local slug = calculer_nature(scores, historique_reponses)
  local nature = nature_par_slug(slug)
  local starter_id = quiz_data.mapping[slug]
  local starter = quiz_data.starters[starter_id]

  reveler_starter(nature, starter)

  UI:ChoiceMenuYesNo("Veux-tu garder ce résultat ?\nSinon, choisis librement ton Pokémon.", true)
  UI:WaitForChoice()
  local pool_heros = construire_pool(nil)
  if not UI:ChoiceResult() then
    starter = choisir_dans_pool(pool_heros, "Ton héros")
  else
    -- Réutilise l'entrée complète source correspondant à la recommandation.
    for _, s in ipairs(pool_heros) do
      if s.espece == starter.espece and s.forme == starter.forme then starter = s; break end
    end
  end

  local genre, talent
  local ok = false
  while not ok do
    genre = choisir_genre("Quel est ton sexe ?")
    talent = talents_depart.choisir(starter.espece, starter.forme, starter.nom, 'héros')
    local msg = "Êtes-vous sûr de sélectionner ce Pokémon ?\n" .. starter.nom
    if starter.mega_famille then
      msg = msg .. "\nUne évolution de cette lignée possède une forme de " .. arc_en_ciel(quiz_data.mega_texte) .. "."
    end
    UI:ChoiceMenuYesNo(msg, true)
    UI:WaitForChoice()
    ok = UI:ChoiceResult()
    if not ok then starter = choisir_dans_pool(pool_heros, "Ton héros") end
  end

  -- création du héros (niveau 5, talent choisi)
  local mon_id = RogueEssence.Dungeon.MonsterID(starter.espece, starter.forme, 'normal', genre)
  -- "none" est le rang initial de Destiny (StartParams.xml) ; "unranked"
  -- est un identifiant de projet de Palikadude absent des données de cette Quest.
  _DATA.Save.ActiveTeam:SetRank("none")
  _DATA.Save.ActiveTeam.Money = 0
  _DATA.Save.NoSwitching = true
  -- Nouvelle partie : aucun recrutement tant que l’Assemblée / la boutique
  -- des Zones d’Accueil n’est pas disponible dans le scénario.
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.RecrutementDebloque = false
  recrutement.synchroniser()
  _DATA.Save.ActiveTeam.Players:Add(_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand, mon_id, 5, talent, 0))
  _DATA.Save.ActiveTeam.Players[0].IsFounder = true
  GAME:SetTeamLeaderIndex(0)
  -- Le changement de meneur recrée l'entité PLAYER : la recacher jusqu'à la
  -- transition, pour ne pas superposer le sprite aux textes du rêve.
  GROUND:Hide('PLAYER')

  -- ---------------------------------------------------- choix du partenaire
  UI:WaitShowVoiceOver("Un Pokémon ne part jamais seul...\nQui sera ton partenaire ?", -1)

  -- La règle Destiny interdit toujours la même espèce pour le partenaire.
  -- Les formes régionales restent clairement identifiées dans les libellés.
  local pool_partenaire = construire_pool(starter.espece)
  local partenaire, ok_partenaire
  repeat
    partenaire = choisir_dans_pool(pool_partenaire, "Partenaire")
    UI:ChoiceMenuYesNo("Est-ce que " .. partenaire.nom .. " convient comme partenaire ?", true)
    UI:WaitForChoice()
    ok_partenaire = UI:ChoiceResult()
  until ok_partenaire

  local pgenre = choisir_genre("Quel est le sexe de ton partenaire ?")
  local partner_id = RogueEssence.Dungeon.MonsterID(partenaire.espece, partenaire.forme, 'normal', pgenre)
  local ptalent = talents_depart.choisir(partenaire.espece, partenaire.forme, partenaire.nom, 'partenaire')

  -- création du partenaire
  _DATA.Save.ActiveTeam.Players:Add(_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand, partner_id, 5, ptalent, 0))

  -- ------------------------------------------------------- nom du partenaire
  local nom = ""
  local ok_nom = false
  while not ok_nom do
    UI:NameMenu("Quel est le nom de ton partenaire ?", "Un petit surnom, et l'aventure est lancée.", 60)
    UI:WaitForChoice()
    nom = UI:ChoiceResult()
    if nom == "" then
      nom = _DATA:GetMonster(partner_id.Species).Name:ToLocal()
    end
    UI:ChoiceMenuYesNo("Le nom [color=#FFFF00]" .. nom .. "[color] convient-il ?", true)
    UI:WaitForChoice()
    ok_nom = UI:ChoiceResult()
  end

  local hero = GAME:GetPlayerPartyMember(0)
  local partner = GAME:GetPlayerPartyMember(1)
  GAME:SetCharacterNickname(partner, nom)
  GAME:SetTeamName(nom)

  -- les deux restent dans l'équipe (fondateurs / partenaires inséparables)
  _DATA.Save.ActiveTeam.Players[0].IsFounder = true
  _DATA.Save.ActiveTeam.Players[0].IsPartner = true
  _DATA.Save.ActiveTeam.Players[1].IsFounder = true
  _DATA.Save.ActiveTeam.Players[1].IsPartner = true
  _DATA.Save.ActiveTeam.Players[0]:FullRestore()
  _DATA.Save.ActiveTeam.Players[1]:FullRestore()
  local hTbl = LTBL(hero)
  local pTbl = LTBL(partner)
  hTbl.Importance = 'Hero'
  pTbl.Importance = 'Partner'

  -- ------------------------------------- la faille : le rêve se fend
  -- Avant de rejoindre le partenaire, la faille dépose le héros, déjà
  -- endormi, au marqueur reveil de la prairie ZRV2. Son monologue intérieur
  -- se joue sur fond noir, puis le fondu se lève brièvement sur lui avant
  -- de basculer vers la maison du partenaire.
  -- La musique du questionnaire s'éteint avant la première voix de la
  -- cinématique. Elle ne reprendra pas sur les cartes nocturnes.
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.PrologueHeros = 'a_voir'
  SOUND:FadeOutBGM(60)
  GAME:WaitFrames(60)
  UI:WaitShowVoiceOver("Une faille s'ouvre dans le rêve...", -1)
  GAME:FadeOut(false, 120)
  GAME:WaitFrames(60)
  GAME:CutsceneMode(false)
  GAME:EnterGroundMap('reverie', 'zrv2_zone_reveil_nuit', 'reveil')
end

return personality_test
