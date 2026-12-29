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
 local cinematic_marche
 local tick,busy,leaving=0,false,false
 local function stop(a,s)
  if s and s.walk then TASK:StopEntityTask(a);s.walk=false;GROUND:CharEndAnim(a) end
 end
 function m.Init(map)
  actors={};tick=0;busy=false;leaving=false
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

 -- Première descente au marché noir — réécrite de zéro (v14) :
 -- le partenaire présente les souterrains, puis le Cornebre déjà placé
 -- sur la carte (251,208, contre sa table) les accueille : il se tourne
 -- vers eux, descend dans le couloir libre (rangée y208 puis y216, jamais
 -- à travers les étals), et les fait visiter en file indienne pendant
 -- qu'Ectoplasma reste à son comptoir. Mise en scène alignée sur le guide
 -- Palika et les scènes validées : mouvements parallèles désynchronisés
 -- de 6 frames (jamais multiples de 4), caméra panoramique à vitesse constante (horizontale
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

  -- Exécute des tâches en parallèle (modèle des scènes validées).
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

  local function marcher(acteur, x, y, vitesse)
    pcall(function() GROUND:MoveToPosition(acteur, x, y, false, vitesse or 1) end)
  end

  -- Geste d'arrière-plan : l'acteur se tourne (vitesse 5) puis émote,
  -- sans SON (les SFX sont réservés aux réactions des héros).
  local function geste_bg(acteur, dir, delai, emote)
    if acteur == nil then return end
    cinematique.TournerGroupe({{acteur, dir, delai or 0, 5}})
    if emote ~= nil and emote ~= '' then
      pcall(function() GROUND:CharSetEmote(acteur, emote, 1) end)
    end
  end

  -- Panoramique du guide : horizontale d'abord, puis verticale, à
  -- vitesse constante, sans dérive sur l'autre axe.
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
  -- Les figurants visibles restent « vivants » en arrière-plan (Idle) tant
  -- qu'ils ne sont pas dans l'échange : le guet qui surveille l'entrée et
  -- Ectoplasma derrière son comptoir.
  if guet ~= nil then pcall(function() GROUND:CharSetAnim(guet, 'Idle', true) end) end
  -- Ectoplasma n'est pas mis en Idle : son animation de flottement le
  -- ferait sortir de derrière son comptoir. Il reste tel quel, seul un
  -- signe (émote) signale sa présence au moment du coup d'œil de Cornebre.

  local ok, err = pcall(function()
    GAME:MoveCamera(160, 216, 1, false)
    GAME:FadeIn(30)
    GAME:WaitFrames(75)  -- laisser découvrir les souterrains (guide)

    -- Ouverture : le partenaire part en éclaireur vers l'est, le héros
    -- suit 6 frames plus tard (désync guide, jamais multiple de 4).
    executer_en_parallele({
      function()
        marcher(partenaire, 136, 216, 1)
        cinematique.TournerGroupe({{partenaire, Direction.UpRight, 0, 5}})
      end,
      function()
        GAME:WaitFrames(6)
        marcher(hero, 112, 216, 1)
        cinematique.TournerGroupe({{hero, Direction.Right, 0, 4}})
      end,
    })
    cinematique.Respirer(20)
    geste_bg(guet, Direction.UpRight, 0, 'question')
    dire_marche(partenaire, hero, 'Worried', 'On est sous Réverie...\nloin du sentier.')
    cinematique.Respirer(20)
    cinematique.RegarderGroupe({
      {partenaire, hero, 0, 5},
      {hero, partenaire, 6, 4},
    })
    dire_marche(partenaire, hero, 'Worried', 'Des roublards vivent ici.\nReste près de moi.')
    cinematique.Respirer(20)

    -- Cornebre, sur son poste à l'est, remarque les visiteurs : rotation
    -- rapide vers l'ouest, hésitation, puis les héros réagissent en
    -- décalé (le partenaire d'abord, plus expressif).
    cinematique.TournerGroupe({{corb, Direction.Left, 0, 6}})
    cinematique.Respirer(14)
    cinematique.Emote(corb, 'question', nil)
    cinematique.Respirer(18)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'notice', 'EVT_Emote_Exclaim') end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'exclaim', nil) end,
    })
    cinematique.Respirer(20)
    cinematique.RegarderGroupe({
      {partenaire, corb, 0, 4},
      {hero, corb, 6, 4},
    })
    cinematique.Respirer(16)

    -- Cornebre descend de son poste et vient à leur rencontre dans le
    -- couloir libre : ouest en rangée y208 (au nord de la table de
    -- Gloupti), coup d'œil au sud vers Gloupti, puis descente en y216
    -- devant les héros. Les héros pivottent pour le suivre des yeux.
    cinematique.TournerGroupe({{corb, Direction.DownLeft, 0, 5}})
    cinematique.Respirer(14)
    executer_en_parallele({
      function()
        marcher(corb, 208, 208, 1.5)
        cinematique.TournerGroupe({{corb, Direction.Down, 0, 5}})
        GAME:WaitFrames(18)
        geste_bg(gloupti, Direction.Up, 0, 'happy')
        cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
        marcher(corb, 168, 208, 1.5)
        marcher(corb, 168, 216, 1)
        cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
      end,
      function()
        GAME:WaitFrames(6)
        cinematique.TournerGroupe({{partenaire, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(18)
        cinematique.TournerGroupe({{hero, Direction.Right, 0, 4}})
      end,
    })
    cinematique.Respirer(24)
    cinematique.Emote(corb, 'happy', nil)
    cinematique.Respirer(12)
    dire_marche(corb, hero, 'Happy', 'Tiens, tiens... des visiteurs\ndans mes souterrains.')
    cinematique.Respirer(20)
    executer_en_parallele({
      function() cinematique.RegarderGroupe({{partenaire, corb, 0, 4}}) end,
      function() GAME:WaitFrames(6); cinematique.RegarderGroupe({{hero, corb, 0, 4}}) end,
    })
    dire_marche(partenaire, hero, 'Worried', 'Euh... on vient de Réverie.\nOn voulait juste voir.')
    cinematique.Respirer(16)
    executer_en_parallele({
      function() cinematique.RegarderGroupe({{hero, partenaire, 0, 5}}) end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'sweatdrop', 'EVT_Emote_Sweatdrop') end,
    })
    cinematique.Respirer(14)
    dire_marche(corb, hero, 'Sigh', 'Voir ? Ici, tout s’achète...\nou se troque.')
    cinematique.Respirer(20)

    -- Cornebre désigne le comptoir au nord-ouest : Ectoplasma ne bouge
    -- pas de son poste, il se tourne simplement vers les visiteurs.
    cinematique.TournerGroupe({{corb, Direction.UpLeft, 0, 5}})
    cinematique.Respirer(16)
    if ecto ~= nil then pcall(function() GROUND:CharSetEmote(ecto, 'happy', 1) end) end
    cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
    cinematique.Respirer(12)
    dire_marche(partenaire, hero, 'Worried', 'On n’a rien à troquer...\non regarde, promis.')
    cinematique.Respirer(20)
    cinematique.Emote(corb, 'happy', nil)
    dire_marche(corb, hero, 'Happy', 'Alors regardez.\nLes yeux, c’est gratuit.')
    cinematique.Respirer(24)
    cinematique.TournerGroupe({{corb, Direction.Right, 0, 4}})
    cinematique.Respirer(14)
    dire_marche(corb, hero, 'Normal', 'Suivez-moi. Je vous montre...\nde loin, toujours.')
    cinematique.Respirer(24)

    -- Visite guidée en file indienne dans la rangée libre y208 : Cornebre
    -- mène, le partenaire suit à 6 frames, le héros à 12. La caméra
    -- panoramique vers l'est en même temps.
    executer_en_parallele({
      function() panoramique(272, 216, 1) end,
      function()
        marcher(corb, 168, 208, 1.5)
        marcher(corb, 288, 208, 1.5)
        cinematique.TournerGroupe({{corb, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(6)
        marcher(partenaire, 160, 208, 1)
        marcher(partenaire, 256, 208, 1)
        cinematique.TournerGroupe({{partenaire, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(18)
        marcher(hero, 128, 208, 1)
        marcher(hero, 224, 208, 1)
        cinematique.TournerGroupe({{hero, Direction.Right, 0, 4}})
      end,
    })
    cinematique.Respirer(20)

    -- Arrêt devant la table au sud : Gloupti et Farfuret réagissent en
    -- arrière-plan, désynchronisés, pendant que le groupe se tourne.
    executer_en_parallele({
      function() geste_bg(gloupti, Direction.Up, 0, 'happy') end,
      function() GAME:WaitFrames(6); geste_bg(farfuret, Direction.Up, 0, 'question') end,
    })
    cinematique.TournerGroupe({
      {corb, Direction.Down, 0, 4},
      {partenaire, Direction.DownRight, 6, 4},
      {hero, Direction.Down, 18, 4},
    })
    cinematique.Respirer(20)
    dire_marche(partenaire, hero, 'Surprised', 'Ces caisses sentent la baie...\net autre chose.')
    cinematique.Respirer(20)
    cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
    dire_marche(corb, hero, 'Sigh', 'Gloupti les garde.\nNe demande pas ce qu’il y a dedans.')
    cinematique.Respirer(20)

    -- Vers l'est : Roublenard et Scorvol se tournent vers le groupe.
    cinematique.TournerGroupe({
      {corb, Direction.Right, 0, 4},
      {partenaire, Direction.Right, 6, 4},
      {hero, Direction.Right, 18, 4},
    })
    executer_en_parallele({
      function() geste_bg(roublenard, Direction.Left, 0, 'happy') end,
      function() GAME:WaitFrames(6); geste_bg(scorvol, Direction.Left, 0, 'question') end,
    })
    cinematique.Respirer(16)
    dire_marche(corb, hero, 'Normal', 'Là-bas, Roublenard vend\ndes plans très secrets.')
    cinematique.Respirer(18)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'question', 'EVT_Emote_Confused') end,
      function() GAME:WaitFrames(6); cinematique.RegarderGroupe({{hero, corb, 0, 4}}) end,
    })
    dire_marche(partenaire, hero, 'Normal', 'Et Scorvol, il vend quoi ?')
    cinematique.Respirer(18)
    dire_marche(corb, hero, 'Happy', 'Des cartes. Pas toujours\nles vraies, paraît-il.')
    cinematique.Respirer(20)
    cinematique.Emote(partenaire, 'sweatdrop', nil)
    cinematique.RegarderGroupe({
      {partenaire, hero, 0, 5},
      {hero, partenaire, 6, 4},
    })
    dire_marche(partenaire, hero, 'Worried', 'On regarde de loin...\nles pattes bien ici.')
    cinematique.Respirer(24)

    -- Retour : le partenaire repart le premier vers l'ouest, le héros
    -- suit à 6 frames, Cornebre les raccompagne des yeux puis regagne
    -- son poste (251,208) en dernier, dans la même rangée libre.
    executer_en_parallele({
      function() panoramique(160, 216, 1) end,
      function()
        cinematique.TournerGroupe({{partenaire, Direction.Left, 0, 4}})
        marcher(partenaire, 160, 208, 1)
        marcher(partenaire, 136, 216, 1)
        cinematique.TournerGroupe({{partenaire, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(6)
        cinematique.TournerGroupe({{hero, Direction.Left, 0, 4}})
        marcher(hero, 128, 208, 1)
        marcher(hero, 112, 216, 1)
        cinematique.TournerGroupe({{hero, Direction.Right, 0, 4}})
      end,
      function()
        GAME:WaitFrames(18)
        cinematique.TournerGroupe({{corb, Direction.Left, 0, 4}})
        marcher(corb, 251, 208, 1.5)
        cinematique.TournerGroupe({{corb, Direction.Down, 0, 4}})
      end,
    })
    cinematique.Respirer(24)
    cinematique.Emote(corb, 'happy', nil)
    cinematique.RegarderGroupe({
      {partenaire, corb, 0, 4},
      {hero, corb, 6, 4},
    })
    cinematique.Respirer(12)
    dire_marche(partenaire, hero, 'Normal', 'Bon... on regarde.\nDe loin. Les pattes ici.')
    cinematique.Respirer(30)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'happy', nil) end,
      function() GAME:WaitFrames(6); cinematique.Emote(hero, 'exclaim', nil) end,
    })
    cinematique.Respirer(20)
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
 return m
end
return S
