local S={x=320,y=288}
local cinematique = require 'destiny.cinematique'
function S.acces(map)
 if not map or map:FindObject('DescenteMarche') then return end
 local a=RogueEssence.Ground.GroundObject()
 a.EntName='DescenteMarche'
 a.Collider=RogueElements.Rect(S.x,S.y,24,16)
 a.Passable=false
 a:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
 a:OnMapInit();map:AddObject(a)
end
local ids={'reverie_defile','reverie_marche_noir','reverie_lacets'}
function S.make(k,defs)
 local m,actors={},{}
 local cinematic_grille, cinematic_marche, map_ref, ouvrir_grille
 local tick,busy,leaving=0,false,false
 local function stop(a,s)
  if s and s.walk then TASK:StopEntityTask(a);s.walk=false;GROUND:CharEndAnim(a) end
 end
 function m.Init(map)
  actors={};tick=0;busy=false;leaving=false;map_ref=map
  if k==1 then pcall(function()
   if SV~=nil and SV.Destiny~=nil and SV.Destiny.GrilleMarcheOuverte=='oui' then ouvrir_grille(map,false) end
  end) end
  map.EdgeView=RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  for i,d in ipairs(defs) do actors[d[1]]={next=45*i,walk=false,target=5} end
  local hero=CH('PLAYER')
  -- Une cinématique précédente peut avoir laissé le héros sans collision.
  -- Restaurer l'état normal à chaque entrée dans ces cartes.
  if hero then hero.CollisionDisabled=false end
  if hero and GAME:GetPlayerPartyCount()>1 then
   local team=require 'destiny.equipe_scene'
   local x,y=hero.Position.X,hero.Position.Y
   for _,v in ipairs({{16,0},{-16,0},{0,16},{0,-16}}) do
    local u,w=x+v[1],y+v[2]
    local ok=true
    for i=math.floor(u/8),math.floor((u+15)/8) do for j=math.floor(w/8),math.floor((w+15)/8) do if map:GetObstacle(i,j)~=0 then ok=false end end end
    if ok then
     local partner=team.Partenaire(u,w,hero.Direction)
     if partner then team.Suivre(partner,hero);partner.CollisionDisabled=true end
     break
    end
   end
  end
 end
 function m.Enter(map)
  if k==2 and cinematic_marche(map) then return end
  GAME:FadeIn(20)
 end
 function m.GameLoad(map) m.Init(map);m.Enter(map) end
 function m.GameSave(map) end
 function m.Exit(map)
  leaving=true
  for name,s in pairs(actors) do stop(CH(name),s) end
 end
 local function hook(d)
  m[d[1]..'_Action']=function(a,hero)
   if busy or leaving then return end
   busy=true;local s=actors[d[1]];stop(a,s)
   UI:SetSpeaker(a);UI:WaitShowDialogue(d[2]);UI:ResetSpeaker()
   s.next=tick+105;busy=false
  end
 end
 for _,d in ipairs(defs) do hook(d) end
 local reactions={'question','exclaim','happy','happy','question','exclaim','happy','exclaim','sweating','question','exclaim','happy','question'}
 local function ligne_libre(map,x1,y1,x2,y2)
  local dx,dy=x2-x1,y2-y1
  local dist=math.sqrt(dx*dx+dy*dy)
  local etapes=math.max(1,math.floor(dist/4))
  for i=1,etapes-1 do
   local x=math.floor((x1+dx*i/etapes)/8)
   local y=math.floor((y1+dy*i/etapes)/8)
   if map:GetObstacle(x,y)~=0 then return false end
  end
  return true
 end
 local function advance(map,a,s,d)
  if d.route then
   local route=d.route
   s.i=s.i or 2;s.dir=s.dir or 1
   local goal=route[s.i]
   if not ligne_libre(map,a.Position.X,a.Position.Y,goal[1],goal[2]) then s.next=tick+90;return end
   s.walk=true
   local task=TASK:StartEntityTask(a,function()
    GROUND:MoveToPosition(a,goal[1],goal[2],false,1)
    s.walk=false
    if math.abs(a.Position.X-goal[1])>1 or math.abs(a.Position.Y-goal[2])>1 then
     s.next=tick+45;return
    end
    local edge=s.i==1 or s.i==#route
    if edge then s.dir=-s.dir;GROUND:CharSetEmote(a,d[1]=='Gloupti' and 'happy' or 'question',1) end
    s.i=s.i+s.dir;s.next=tick+(edge and 105 or 2)
   end)
   if task==nil then s.walk=false;s.next=tick+45 end
   return
  end
  local t=s.target
  if not ligne_libre(map,a.Position.X,a.Position.Y,d[t],d[t+1]) then s.next=tick+90;return end
  s.walk=true
  local task=TASK:StartEntityTask(a,function()
   GROUND:MoveToPosition(a,d[t],d[t+1],false,1)
   s.walk=false;s.target=8-t;s.next=tick+90
  end)
  if task==nil then s.walk=false;s.next=tick+40 end
 end
 function m.Update(map,time)
  if leaving or busy then return end
  tick=tick+1
  for i,d in ipairs(defs) do
   local s=actors[d[1]]
   if s and not s.walk and tick>=s.next then
    local a=CH(d[1])
    if a and not a.IsInteracting then
     if k==2 then GROUND:CharSetEmote(a,reactions[i],1);s.next=tick+540
     else advance(map,a,s,d) end
    end
   end
  end
 end
 local function dire_marche(locuteur, hero, emotion, texte)
  if locuteur == nil or texte == nil then return end
  local placement = 'standard'
  if hero ~= nil and locuteur.Position ~= nil and hero.Position ~= nil
      and locuteur.Position.X > hero.Position.X then
    placement = 'droite'
  end
  cinematique.Dire(locuteur, emotion or 'Normal', texte, placement)
 end

 -- Ouverture de la grille du marché : passage libéré, tentative
 -- d'animation d'ouverture (API objet protégée par pcall, le passage
 -- reste fonctionnel même si l'anim n'est pas reconnue en jeu).
 ouvrir_grille = function(map, animer)
  local grille = nil
  pcall(function() grille = map:FindObject('GrilleMarche') end)
  if grille == nil then return end
  pcall(function() grille.Passable = true end)
  pcall(function() grille.CurrentAnim.EndFrame = 15 end)
  pcall(function() grille.ObjectAnim.EndFrame = 15 end)
  if animer then pcall(function() GROUND:CharSetAnim(grille, 'Open', true) end) end
 end

 -- Scène 1 devant la grille (carte défilé, une seule fois) — squelette
 -- du guide : héros immobiles au seuil de la zone, regards pivotés,
 -- Crocorible avance de 24 px et énonce les trois règles, gardes en
 -- Idle d'arrière-plan jusqu'à leur réplique, grille qui tremble puis
 -- se lève, gardes écartés de 24 px, centre libéré pour le passage.
 cinematic_grille = function(map)
  if k ~= 1 or busy or leaving then return false end
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.GrilleMarcheOuverte == 'oui' then return false end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  local croc = CH('Crocorible')
  local masc = CH('Mascaïman')
  local esc = CH('Escroco')
  if hero == nil or croc == nil then return false end
  busy = true
  GAME:CutsceneMode(true)
  if partenaire ~= nil then pcall(function() AI:DisableCharacterAI(partenaire) end) end
  for _, a in ipairs({masc, esc}) do
   if a ~= nil then pcall(function() GROUND:CharSetAnim(a, 'Idle', true) end) end
  end
  local ok, err = pcall(function()
   -- Caméra centrée sur le groupe, au-dessus de la boîte de dialogue.
   GAME:MoveCamera(croc.Position.X, 120, 1, false)
   GAME:FadeIn(20)
   GAME:WaitFrames(30)
   -- Les héros ne bougent pas : ils pivotent vers les gardes.
   cinematique.TournerGroupe({{croc, Direction.Down, 0, 5}, {masc, Direction.Down, 6, 5}, {esc, Direction.Down, 12, 5}})
   if partenaire ~= nil then cinematique.TournerGroupe({{partenaire, Direction.Up, 0, 5}}) end
   cinematique.TournerGroupe({{hero, Direction.Up, 6, 5}})
   cinematique.Respirer(20)
   -- Crocorible avance de 24 px vers les héros (espacement du guide).
   local fx, fy = croc.Position.X, croc.Position.Y
   if ligne_libre(map, fx, fy, fx, fy + 24) then
    pcall(function() GROUND:MoveToPosition(croc, fx, fy + 24, false, 1) end)
   end
   cinematique.Respirer(16)
   cinematique.Emote(croc, 'notice', nil)
   cinematique.Respirer(12)
   dire_marche(croc, hero, 'Normal', "Hé ! On passe pas comme ça, les ptits.\nIci, c'est le Marché noir.")
   cinematique.Respirer(20)
   dire_marche(croc, hero, 'Normal', "Règle n°1 : c'qui se voit en bas,\nça reste en bas. Compris ?")
   cinematique.Respirer(16)
   if partenaire ~= nil then
    cinematique.Emote(partenaire, 'sweatdrop', nil)
    cinematique.Respirer(10)
    dire_marche(partenaire, hero, 'Worried', "Euh… oui ! Promis,\non dit rien là-haut !")
    cinematique.Respirer(16)
   end
   dire_marche(croc, hero, 'Normal', "Règle n°2 : pas de bagarre.\nIci on troque, on se dispute pas.")
   cinematique.Respirer(16)
   dire_marche(hero, hero, 'Normal', "Bien sûr ! On n'est pas\ndes bagarreurs, promis !")
   cinematique.Respirer(16)
   dire_marche(croc, hero, 'Normal', "Règle n°3 : on demande rien.\nOn propose, on échange. C'est tout.")
   cinematique.Respirer(16)
   if masc ~= nil then
    cinematique.TournerGroupe({{masc, Direction.DownRight, 0, 5}})
    cinematique.Emote(masc, 'question', nil)
    cinematique.Respirer(12)
    dire_marche(masc, hero, 'Worried', "Les ptits ont bien compris, chef ?")
    cinematique.Respirer(16)
   end
   dire_marche(croc, hero, 'Happy', "On verra bien. Ouvre l'œil, toi.")
   cinematique.Respirer(16)
   if esc ~= nil then cinematique.Emote(esc, 'notice', nil); cinematique.Respirer(12) end
   dire_marche(croc, hero, 'Happy', "Alors… bienvenue en bas, les ptits.")
   cinematique.Respirer(20)
   -- La grille tremble, puis se lève.
   local grille = nil
   pcall(function() grille = map:FindObject('GrilleMarche') end)
   if grille ~= nil then
    local gx = nil
    pcall(function() gx = grille.Position.X end)
    if gx ~= nil then
     for i = 1, 3 do
      local dx = (i % 2 == 0) and -4 or 4
      pcall(function() grille.Position.X = gx + dx end)
      GAME:WaitFrames(6)
     end
     pcall(function() grille.Position.X = gx end)
    end
   end
   cinematique.Respirer(10)
   ouvrir_grille(map, true)
   GAME:WaitFrames(30)
   -- Les gardes s'écartent de 24 px, Crocorible libère le centre.
   if masc ~= nil and ligne_libre(map, masc.Position.X, masc.Position.Y, masc.Position.X - 24, masc.Position.Y) then
    pcall(function() GROUND:MoveToPosition(masc, masc.Position.X - 24, masc.Position.Y, false, 1) end)
   end
   if esc ~= nil and ligne_libre(map, esc.Position.X, esc.Position.Y, esc.Position.X + 24, esc.Position.Y) then
    pcall(function() GROUND:MoveToPosition(esc, esc.Position.X + 24, esc.Position.Y, false, 1) end)
   end
   if ligne_libre(map, croc.Position.X, croc.Position.Y, 208, 104) then
    pcall(function() GROUND:MoveToPosition(croc, 208, 104, false, 1) end)
    cinematique.TournerGroupe({{croc, Direction.Left, 0, 5}})
   end
   cinematique.Respirer(20)
   if partenaire ~= nil then cinematique.Emote(partenaire, 'happy', nil) end
   cinematique.Respirer(14)
  end)
  if ok then
   SV.Destiny = SV.Destiny or {}
   SV.Destiny.GrilleMarcheOuverte = 'oui'
  end
  UI:ResetSpeaker()
  pcall(function()
   local team = require 'destiny.equipe_scene'
   if partenaire ~= nil then team.Suivre(partenaire, hero) end
  end)
  pcall(function() GAME:MoveCamera(0, 0, 1, true) end)
  GAME:CutsceneMode(false)
  busy = false
  if not ok then print('[Destiny] grille marche : ' .. tostring(err)) end
  return true
 end

 -- Première descente au marché noir — réécrite de zéro (v14) :
 -- le partenaire présente les souterrains, puis le Cornebre déjà placé
 -- sur la carte (251,208, contre sa table) les accueille : il se tourne
 -- vers eux, descend dans le couloir libre (rangée y208 puis y216, jamais
 -- à travers les étals), et les fait visiter en file indienne pendant
 -- qu'Ectoplasma reste à son comptoir. Mise en scène alignée sur le guide
 -- Palika et les scènes validées : mouvements parallèles désynchronisés
 -- de 6 frames, caméra panoramique à vitesse constante (horizontale
 -- d'abord), pauses courtes de 10 à 30 frames, gestes d'arrière-plan
 -- (guet, Gloupti, Farfuret, Roublenard, Scorvol) au moment où le groupe
 -- les remarque. Aucun téléport pendant l'action, aucune collision
 -- touchée sur les Pokémon : seuls des trajets alignés sur la carte.
 cinematic_marche = function(map)
  if busy or leaving then return false end
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MarcheNoirPremiereVisite == 'terminee' then return false end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  local corb = CH('Cornebre')
  if hero == nil or partenaire == nil or corb == nil then return false end
  local ecto = CH('Ectoplasma')
  local guet = CH('CornebreGuet')
  local gloupti = CH('Gloupti')
  local farfuret = CH('Farfuret')
  local roublenard = CH('Roublenard')
  local scorvol = CH('Scorvol')
  busy = true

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

  -- Seuls les PNJ marchent : le héros et son partenaire restent
  -- immobiles à l’entrée pendant toute la visite.
  local function marcher(acteur, x, y, vitesse)
    pcall(function() GROUND:MoveToPosition(acteur, x, y, false, vitesse or 1) end)
  end

  local function geste_bg(acteur, dir, delai, emote)
    if acteur == nil then return end
    cinematique.TournerGroupe({{acteur, dir, delai or 0, 5}})
    if emote ~= nil and emote ~= '' then
      pcall(function() GROUND:CharSetEmote(acteur, emote, 1) end)
    end
  end

  -- Panoramique du guide : horizontale d’abord, puis verticale, à
  -- vitesse constante, sans dérive sur l’autre axe.
  local function panoramique(x, y, vitesse)
    local centre = {X = 160, Y = 216}
    pcall(function() centre = GAME:GetCameraCenter() end)
    if centre == nil or centre.X == nil or centre.Y == nil then centre = {X = 160, Y = 216} end
    vitesse = vitesse or 1.5
    if x ~= centre.X then
      GAME:MoveCamera(x, centre.Y, math.ceil(math.abs(x - centre.X) / vitesse), false)
    end
    if y ~= centre.Y then
      GAME:MoveCamera(x, y, math.ceil(math.abs(y - centre.Y) / vitesse), false)
    end
  end

  local function restaurer()
    UI:ResetSpeaker()
    pcall(function()
      local team = require 'destiny.equipe_scene'
      team.Suivre(partenaire, hero)
    end)
    GAME:MoveCamera(0, 0, 1, true)
    GAME:CutsceneMode(false)
    busy = false
  end

  GAME:CutsceneMode(true)
  pcall(function() AI:DisableCharacterAI(partenaire) end)
  if guet ~= nil then pcall(function() GROUND:CharSetAnim(guet, 'Idle', true) end) end
  -- Arrière-plan au calme jusqu'à leur moment (guide) : tous les
  -- PNJ non impliqués passent en Idle dès l'ouverture.
  for _, a in ipairs({gloupti, farfuret, roublenard, scorvol, CH('Tenefix'), CH('Fouinar')}) do
   if a ~= nil then pcall(function() GROUND:CharSetAnim(a, 'Idle', true) end) end
  end

  local ok, err = pcall(function()
    -- Ouverture sur l’entrée : les héros découvrent les souterrains
    -- sans bouger d’un pas, le guet veille en arrière-plan.
    GAME:MoveCamera(160, 216, 1, false)
    GAME:FadeIn(30)
    GAME:WaitFrames(60)

    dire_marche(partenaire, hero, 'Worried', 'On est sous Réverie…\nÇa fait tout noir, ici !')
    cinematique.Respirer(16)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'sweatdrop', nil) end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'sweatdrop', 'EVT_Emote_Sweatdrop') end,
    })
    cinematique.Respirer(20)
    geste_bg(guet, Direction.UpRight, 0, 'question')

    -- Cornebre remarque les visiteurs et descend de son poste pour
    -- venir à leur hauteur, dans le couloir libre. Les héros pivotent
    -- sur place pour le suivre des yeux, sans quitter leur case.
    cinematique.TournerGroupe({{corb, Direction.Left, 0, 6}})
    cinematique.Respirer(14)
    cinematique.Emote(corb, 'question', nil)
    cinematique.Respirer(18)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'notice', 'EVT_Emote_Exclaim') end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'exclaim', nil) end,
    })
    cinematique.Respirer(20)
    executer_en_parallele({
      function()
        marcher(corb, 208, 208, 1.25)
        cinematique.TournerGroupe({{corb, Direction.Down, 0, 5}})
        GAME:WaitFrames(18)
        geste_bg(gloupti, Direction.Up, 0, 'happy')
        cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
        marcher(corb, 176, 208, 1.25)
        marcher(corb, 176, 216, 1)
        cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
      end,
      function()
        GAME:WaitFrames(10)
        cinematique.TournerGroupe({{partenaire, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(16)
        cinematique.TournerGroupe({{hero, Direction.Right, 0, 4}})
      end,
    })
    cinematique.Respirer(24)
    cinematique.Emote(corb, 'happy', nil)
    cinematique.Respirer(12)
    dire_marche(corb, hero, 'Happy', 'Héhé ! Des visiteurs !\nBienvenue dans mes souterrains !')
    cinematique.Respirer(20)
    dire_marche(partenaire, hero, 'Worried', 'Euh… salut ! On vient de Réverie.\nOn voulait juste voir, promis !')
    cinematique.Respirer(16)
    executer_en_parallele({
      function() cinematique.RegarderGroupe({{hero, partenaire, 0, 5}}) end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'sweatdrop', 'EVT_Emote_Sweatdrop') end,
    })
    cinematique.Respirer(14)
    dire_marche(hero, hero, 'Normal', 'On regarde, et on touche à rien.\nC’est d’accord ?')
    cinematique.Respirer(18)
    dire_marche(corb, hero, 'Normal', 'Ha ! Ici, tout s’achète…\nou s’échange contre un truc.')
    cinematique.Respirer(20)
    dire_marche(partenaire, hero, 'Worried', 'Alors… on peut juste regarder ?')
    cinematique.Respirer(16)
    cinematique.Emote(corb, 'happy', nil)
    dire_marche(corb, hero, 'Happy', 'Bien sûr ! Regarder, c’est gratuit.\nMais toucher, ça coûte cher !')
    cinematique.Respirer(24)

    -- La visite se fait par changements de plan : les héros restent à
    -- l’entrée pendant que Cornebre va montrer chaque coin du marché
    -- et que la caméra le suit en panoramique.
    cinematique.TournerGroupe({{corb, Direction.DownRight, 0, 5}})
    cinematique.Respirer(14)
    executer_en_parallele({
      function() panoramique(216, 224, 1) end,
      function()
        marcher(corb, 208, 208, 1.25)
        marcher(corb, 224, 208, 1.25)
        cinematique.TournerGroupe({{corb, Direction.Down, 0, 4}})
      end,
    })
    cinematique.Respirer(20)
    executer_en_parallele({
      function() geste_bg(gloupti, Direction.Up, 0, 'happy') end,
      function() GAME:WaitFrames(6); geste_bg(farfuret, Direction.Up, 0, 'question') end,
    })
    cinematique.Respirer(16)
    dire_marche(corb, hero, 'Normal', 'Là, c’est la table de Gloupti.\nLes caisses, on n’y touche pas !')
    cinematique.Respirer(20)

    executer_en_parallele({
      function() panoramique(320, 208, 1) end,
      function()
        marcher(corb, 264, 208, 1.25)
        marcher(corb, 288, 208, 1.25)
        cinematique.TournerGroupe({{corb, Direction.Right, 0, 4}})
      end,
    })
    cinematique.Respirer(20)
    executer_en_parallele({
      function() geste_bg(roublenard, Direction.Left, 0, 'happy') end,
      function() GAME:WaitFrames(6); geste_bg(scorvol, Direction.Left, 0, 'question') end,
    })
    cinematique.Respirer(16)
    dire_marche(corb, hero, 'Normal', 'Et là-bas, c’est Roublenard !\nIl vend des plans trop secrets !')
    cinematique.Respirer(18)
    dire_marche(partenaire, hero, 'Normal', 'Et Scorvol, il vend quoi ?')
    cinematique.Respirer(18)
    dire_marche(corb, hero, 'Happy', 'Des cartes ! Mais chut…\npas toujours les vraies !')
    cinematique.Respirer(24)

    executer_en_parallele({
      function() panoramique(192, 160, 1) end,
      function()
        marcher(corb, 240, 208, 1.25)
        marcher(corb, 208, 208, 1.25)
        cinematique.TournerGroupe({{corb, Direction.UpLeft, 0, 5}})
      end,
    })
    cinematique.Respirer(18)
    if ecto ~= nil then pcall(function() GROUND:CharSetEmote(ecto, 'happy', 1) end) end
    cinematique.Respirer(12)
    dire_marche(corb, hero, 'Normal', 'Et là-haut, c’est Ectoplasma !\nLui, il vend de tout… en douce.')
    cinematique.Respirer(18)
    dire_marche(partenaire, hero, 'Worried', 'De tout… même des trucs\npas très nets ?')
    cinematique.Respirer(16)
    cinematique.Emote(corb, 'happy', nil)
    dire_marche(corb, hero, 'Happy', 'Surtout des trucs\npas très nets !')
    cinematique.Respirer(24)

    -- Retour au plan large : Cornebre regagne son poste tout seul,
    -- les héros lui disent au revoir depuis l’entrée, sans bouger.
    executer_en_parallele({
      function() panoramique(160, 216, 1) end,
      function()
        cinematique.TournerGroupe({{corb, Direction.Right, 0, 4}})
        marcher(corb, 251, 208, 1.25)
        cinematique.TournerGroupe({{corb, Direction.Down, 0, 4}})
      end,
    })
    cinematique.Respirer(24)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'happy', nil) end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'exclaim', nil) end,
    })
    cinematique.Respirer(18)
    dire_marche(partenaire, hero, 'Happy', 'On a bien vu ! On rentre, promis !')
    cinematique.Respirer(18)
    dire_marche(corb, hero, 'Happy', 'Revenez quand vous voulez…\navec des affaires à échanger !')
    cinematique.Respirer(24)
  end)

  if ok then
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.MarcheNoirPremiereVisite = 'terminee'
  end
  restaurer()
  if not ok then print('[Destiny] marche noir, premiere visite : ' .. tostring(err)) end
  return true
 end

 local function go(hero,delta)
  if busy or leaving or (hero and hero.EntName~='PLAYER') then return end
  leaving=true;GAME:FadeOut(false,20)
  local dest=k+delta
  if dest==0 then
   SV.Destiny=SV.Destiny or {};SV.Destiny.PassageQuartier={x=544,y=1400,px=568,py=1400,dir='Down'}
   GAME:EnterGroundMap('town02_waterfallvillage','reverie_centre','entrance')
  elseif dest==4 then
   local target=require('destiny.meteo_reverie').CartePromontoire()
   SV.Destiny=SV.Destiny or {};SV.Destiny.PassageAmbiancePromontoire={carte=target,x=S.x,y=S.y+24,dir='Down'}
   GAME:EnterGroundMap('falaise_promontoire',target,'entrance')
  else GAME:EnterGroundMap('reverie',ids[dest],delta==1 and 'entrance' or 'retour') end
 end
 function m.Passage0_Touch(obj,hero) go(hero,-1) end
 function m.Passage1_Touch(obj,hero) go(hero,1) end
 function m.ZoneGrille_Touch(obj,hero)
  if k==1 and map_ref~=nil then cinematic_grille(map_ref) end
 end
 return m
end
return S
