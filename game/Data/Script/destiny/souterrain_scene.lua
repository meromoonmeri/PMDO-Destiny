local S={x=320,y=288}
local cinematique = require 'destiny.cinematique'
local meteo_reverie = require 'destiny.meteo_reverie'
function S.acces(map)
 if not map or map:FindObject('DescenteMarche') then return end
 local a=RogueEssence.Ground.GroundObject()
 a.EntName='DescenteMarche'
 a.Collider=RogueElements.Rect(S.x,S.y,24,16)
 a.Passable=false
 a:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
 a:OnMapInit();map:AddObject(a)
end
local ids={'reverie_defile','reverie_marche_noir'}  -- 1.0.0 : chemin v19 seul, puis la salle (lacets retirés)
function S.make(k,defs,carte_id)
 local m,actors={},{}
 local cinematic_marche
 local grille_appliquer,grille_est_ouverte,cinematic_defile,carte
 local tick,busy,leaving=0,false,false
 local visiteurs_nuit={}
 local carte_attendue=carte_id or ids[k]
 local function tourner_vers_hero(cible)
  local hero=CH('PLAYER'); if not cible or not hero then return end
  pcall(function() GROUND:CharTurnToCharAnimated(cible,hero,8) end)
 end
 local function spectateur_reagit(dlg,jour)
  if (SV.Destiny.SpectateurJour or -1)==jour then return end
  local tp=CH('Teammate1'); if not tp then return end
  local pool=dlg.SPECTATEUR or {}
  if #pool==0 then return end
  SV.Destiny.SpectateurJour=jour
  local txt=pool[(jour%#pool)+1]
  pcall(function() local h=CH('PLAYER'); if h then GROUND:CharTurnToCharAnimated(tp,h,6) end end)
  local ok=pcall(function() UI:SetSpeaker(tp); UI:WaitShowDialogue(txt); UI:ResetSpeaker() end)
  if not ok then print('[Destiny] spectateur: reaction') end
 end
 local function jouer_dialogue(a, ent, espece, repli)
  -- Interruption : si ce PNJ discute avec un partenaire proche, il se
  -- retourne vers le joueur (et son partenaire) avant la conversation.
  pcall(function()
   local dlg=require 'destiny.dialogues_pnj_data'
   local hero=CH('PLAYER')
   if hero and dlg.SCENES and hero.Position then
    for _,sc in ipairs(dlg.SCENES) do
     local autre=nil
     if sc.a==ent then autre=sc.b elseif sc.b==ent then autre=sc.a end
     if autre then
      local oc=CH(autre)
      if oc and oc.Position then
       local dx=oc.Position.X-hero.Position.X; local dy=oc.Position.Y-hero.Position.Y
       if dx*dx+dy*dy<=120*120 then tourner_vers_hero(oc) end
      end
     end
    end
   end
  end)
 tourner_vers_hero(a)
 pcall(function() local tp=CH('Teammate1'); if tp then GROUND:CharTurnToCharAnimated(tp,a,8) end end)
  local ok, res = pcall(function() return require('destiny.dialogues_pnj_data').Choisir(ent, espece) end)
  if ok and res and res.lignes then
   if res.emote then pcall(function() GROUND:CharSetEmote(a, res.emote, 1); GAME:WaitFrames(10) end) end
   UI:SetSpeaker(a)
   for _, ln in ipairs(res.lignes) do UI:WaitShowDialogue(ln) end
   UI:ResetSpeaker()
   return true
  end
  if repli and repli ~= '' then
   UI:SetSpeaker(a); UI:WaitShowDialogue(repli); UI:ResetSpeaker()
   return true
  end
  return false
 end
 local function stop(a,s)
  if s and s.walk then TASK:StopEntityTask(a);s.walk=false;GROUND:CharEndAnim(a) end
 end
 local function synchroniser_ambiance_marche(avec_fondu)
  if k~=2 or leaving then return false end
  local attendu=meteo_reverie.CarteMarcheNoir()
  if attendu==carte_attendue then return false end
  local hero=CH('PLAYER')
  if hero~=nil and (hero.Position.X>0 or hero.Position.Y>0) then
   SV.Destiny=SV.Destiny or {}
   SV.Destiny.PassageAmbianceMarcheNoir={carte=attendu,x=hero.Position.X,y=hero.Position.Y,dir=hero.Direction}
  end
  if avec_fondu then GAME:FadeOut(false,20) end
  GAME:EnterGroundMap('reverie',attendu,'entrance')
  return true
 end
 local function restaurer_passage_ambiance(map)
  local passage=SV~=nil and SV.Destiny~=nil and SV.Destiny.PassageAmbianceMarcheNoir or nil
  if passage==nil or passage.carte~=carte_attendue then return end
  SV.Destiny.PassageAmbianceMarcheNoir=nil
  local hero=CH('PLAYER')
  if hero==nil or passage.x==nil then return end
  GROUND:TeleportTo(hero,passage.x,passage.y,passage.dir or hero.Direction)
  local tp=CH('Teammate1')
  if tp~=nil then
   local px,py=passage.x,passage.y
   for _,v in ipairs({{16,0},{-16,0},{0,16},{0,-16}}) do
    local u,w=passage.x+v[1],passage.y+v[2]
    local ok=true
    for i=math.floor(u/8),math.floor((u+15)/8) do for j=math.floor(w/8),math.floor((w+15)/8) do if map:GetObstacle(i,j)~=0 then ok=false end end end
    if ok then px,py=u,w; break end
   end
   GROUND:TeleportTo(tp,px,py,passage.dir or hero.Direction)
  end
 end
 function m.Init(map)
  carte=map
  if k==1 and grille_appliquer then grille_appliquer(map, grille_est_ouverte()) end
  actors={};tick=0;busy=false;leaving=false
  map.EdgeView=RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  for i,d in ipairs(defs) do actors[d[1]]={next=45*i,walk=false,target=5} end
  local hero=CH('PLAYER')
  -- Une cinématique précédente peut avoir laissé le héros sans collision.
  -- Restaurer l'état normal à chaque entrée dans ces cartes.
  if hero then hero.CollisionDisabled=false end
  -- PNJ Marché noir : animation / emote choisies dans l'éditeur (recuit auto).
  if k==2 then pcall(function()
   local data=require 'destiny.marche_pnj_data'
   for _,p in ipairs(data) do local a=CH(p.ent)
    if a then
     if p.anim and p.anim~='' then pcall(function() GROUND:CharSetAnim(a,p.anim,true) end) end
     if p.emote and p.emote~='' then pcall(function() GROUND:CharSetEmote(a,p.emote,1) end) end
    end
   end
  end) end
  -- PNJ sans nom d'entite (ent = slug d'espece, crees par le recuit) :
  -- hook d'action generique sur le catalogue de dialogues, pour ceux
  -- sans defs (les defs gardent leur hook dedie). Visiteurs de la nuit :
  -- les especes de la rotation du soir (dialogues_pnj_data.NUITS) sont
  -- spawnees a l'entree sud du marche, meme patron pcall que
  -- CrocoribleGuide ; elles parlent avec leurs variantes de nuit.
  if k==2 then pcall(function()
   local dlg=require 'destiny.dialogues_pnj_data'
   local data=require 'destiny.marche_pnj_data'
   for _,p in ipairs(data) do
    if m[p.ent..'_Action']==nil and (dlg.ENTITES[p.ent]~=nil or dlg.ESPECES[p.ent]~=nil) then
     local ent_nom=p.ent
     m[ent_nom..'_Action']=function(a,hero)
      if busy or leaving then return end
      busy=true
      local s=actors[ent_nom];stop(a,s)
      jouer_dialogue(a,ent_nom,ent_nom,nil)
      if s then s.next=tick+105 end
      busy=false
     end
    end
   end
   -- Plans de nuit : appliques seulement la nuit. Le jour (et aube/
   -- crepuscule), la foule du ground reste entiere (aucun absent retire,
   -- aucun echange) et les visiteurs spawnes ci-dessous donnent la vie
   -- de jour aux emplacements du plan ; le promeneur marche toujours.
   local plan_nuit=dlg.DISPOSITION_NUIT[dlg.NuitActuelle()]
   local plan=(meteo_reverie.EstNuit() and plan_nuit) or nil
   local liste=(plan and plan.visiteurs) or dlg.NUITS[dlg.NuitActuelle()] or {}
   if plan then for _,ent_abs in ipairs(plan.absents or {}) do pcall(function() GROUND:RemoveCharacter(ent_abs) end) end end
   SV.Destiny.Promeneur=(plan_nuit and plan_nuit.promeneur) or nil; SV.Destiny.PromIdx=1; SV.Destiny.PromAtt=0
   -- Spawn sur case libre : un point du plan tombe parfois dans
   -- l'empreinte d'un meuble cuit ; on decale au plus proche libre.
   local function case_libre(x,y)
    for i=math.floor(x/8),math.floor((x+15)/8) do for j=math.floor(y/8),math.floor((y+15)/8) do if map:GetObstacle(i,j)~=0 then return false end end end
    return true
   end
   local function place_libre(x,y)
    if case_libre(x,y) then return x,y end
    for rayon=8,48,8 do
     for dx=-rayon,rayon,8 do for dy=-rayon,rayon,8 do
      if math.max(math.abs(dx),math.abs(dy))==rayon and case_libre(x+dx,y+dy) then return x+dx,y+dy end
     end end
    end
    return x,y
   end
   -- Echanges de la nuit : placement direct a l'ouverture (aucun
   -- deplacement a travers la salle, aucun passage dans les murs).
   if plan and plan.deplacements and #plan.deplacements>=2 then
    local function ent_espece(e)
     return (dlg.ENTITES[e] and dlg.ENTITES[e].espece) or (dlg.ENT_PAR_ESPECE and dlg.ENT_PAR_ESPECE[e]) or e
    end
    local function replacer(e, espece, x, y, dir)
     pcall(function() GROUND:RemoveCharacter(e) end)
     local ok2,act2=pcall(function()
      local d=RogueEssence.Dungeon.CharData()
      d.BaseForm=RogueEssence.Dungeon.MonsterID(espece,0,'normal',Gender.Male)
      d.Nickname=(dlg.ENTITES[e] or dlg.ESPECES[espece] or {}).nom or e
      d.Level=5
      local ux,uy=place_libre(x,y)
      local act=GROUND:CreateCharacterFromCharData(e,RogueEssence.Dungeon.Character(d),ux,uy,dir or Direction.Down)
      AI:DisableCharacterAI(act)
      pcall(function() GROUND:CharSetAnim(act,'Idle',true) end)
      return act
     end)
     if ok2 and act2 then return act2 end
     return nil
    end
    for i=1,#plan.deplacements-1,2 do
     local da,db=plan.deplacements[i],plan.deplacements[i+1]
     local ca,cb=CH(da.ent),CH(db.ent)
     if ca and cb then
      local dir_a,dir_b=ca.Direction,cb.Direction
      local oxa,oya=ca.Position.X,ca.Position.Y
      local oxb,oyb=cb.Position.X,cb.Position.Y
      local ea,eb=ent_espece(da.ent),ent_espece(db.ent)
      if not replacer(da.ent,ea,da.x,da.y,dir_b) then replacer(da.ent,ea,oxa,oya,dir_a) end
      if not replacer(db.ent,eb,db.x,db.y,dir_a) then replacer(db.ent,eb,oxb,oyb,dir_b) end
     end
    end
   end
   for i,v in ipairs(liste) do
    local point=(v.x and {v.x,v.y}) or dlg.POINTS_VISITEURS[i]
    if point then
     local nom='VisiteurNuit'..tostring(i)
     local ok,a=pcall(function()
      local d=RogueEssence.Dungeon.CharData()
      d.BaseForm=RogueEssence.Dungeon.MonsterID(v.espece,0,'normal',Gender.Male)
      d.Nickname=v.nom
      d.Level=5
      local ux,uy=place_libre(point[1],point[2])
      local act=GROUND:CreateCharacterFromCharData(nom,RogueEssence.Dungeon.Character(d),ux,uy,Direction.Down)
      AI:DisableCharacterAI(act)
      pcall(function() GROUND:CharSetAnim(act,'Idle',true) end)
      return act
     end)
     if ok and a then
      visiteurs_nuit[#visiteurs_nuit+1]=nom
      local espece_v=v.espece; local nom_v=nom
      m[nom_v..'_Action']=function(acteur,hero)
       if busy or leaving then return end
       busy=true
       jouer_dialogue(acteur,nom_v,espece_v,nil)
       busy=false
      end
     end
    end
   end
  end) end
  -- Tableaux du Marche Noir : les deux meubles tableau_quetes poses dans
  -- la disposition editeur (emeraude au sud-est, lierre au sud-ouest des
  -- stands) recoivent un objet d'interaction Action invisible a leur pied.
  -- Les deux ouvrent le meme tableau capture/vol paye en Black Tickets.
  if k==2 then
   local creations={
    {'TableauMarcheNoir',RogueElements.Rect(544,184+40,64,13)},
    {'TableauMarcheNoirB',RogueElements.Rect(112,213+41,58,13)},
   }
   for _,c in ipairs(creations) do
    if not map:FindObject(c[1]) then
     local o=RogueEssence.Ground.GroundObject()
     o.EntName=c[1];o.Collider=c[2];o.Passable=false
     o:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Action)
     o:OnMapInit();map:AddObject(o)
    end
   end
  end
  -- Tableau officiel de Reverie Town (v1 : a la porte du defile, pres
  -- des gardes) : missions officielles (points + rang d'explorateur).
  if k==1 and not map:FindObject('TableauReverie') then
   local o=RogueEssence.Ground.GroundObject()
   o.EntName='TableauReverie';o.Collider=RogueElements.Rect(240,92,64,13);o.Passable=false
   o:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Action)
   o:OnMapInit();map:AddObject(o)
  end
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
  if k==2 and synchroniser_ambiance_marche(false) then return end
  if k==2 then restaurer_passage_ambiance(map) end
  if k==2 and cinematic_marche(map) then return end
  GAME:FadeIn(20)
  if k==2 then pcall(function()
   local dlg=require 'destiny.dialogues_pnj_data'
   local plan=dlg.DISPOSITION_NUIT[dlg.NuitActuelle()]
   -- Les échanges de la nuit sont déjà en place (Init) : aucun déplacement.
   if plan and plan.promeneur then SV.Destiny.PromIdx=1; SV.Destiny.PromAtt=tick end
  end) end
 end
 function m.GameLoad(map) m.Init(map);m.Enter(map) end
 function m.GameSave(map) end
 function m.Exit(map)
  leaving=true
  for name,s in pairs(actors) do stop(CH(name),s) end
  for _, nom in ipairs(visiteurs_nuit) do pcall(function() GROUND:RemoveCharacter(nom) end) end
  visiteurs_nuit={}
 end
 local function hook(d)
  m[d[1]..'_Action']=function(a,hero)
   if busy or leaving then return end
   busy=true;local s=actors[d[1]];stop(a,s)
   local marchand=(k==2 and (d[1]=='Ectoplasma' or d[1]=='Corboss' or d[1]=='Mimiqui'))
   if marchand then
    -- Comptoirs du Marche Noir : interaction devant le comptoir, paiement
    -- en Black Tickets (boutiques_marche_noir). Repli sur le dialogue
    -- d'origine si la boutique echoue, pour ne jamais bloquer le joueur.
    local ok,err=pcall(function()
     local cle=d[1]=='Mimiqui' and 'mimikyu' or string.lower(d[1])
     require('destiny.boutiques_marche_noir').Ouvrir(a,cle,carte)
    end)
    if not ok then
     print('[Destiny] boutique du Marche Noir : '..tostring(err))
     jouer_dialogue(a,d[1],nil,d[2])
    end
   else
    jouer_dialogue(a,d[1],nil,d[2])
   end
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
  if k==2 and SV~=nil and SV.Destiny~=nil and SV.Destiny.MomentScenario~=nil and synchroniser_ambiance_marche(true) then return end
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
  if k==2 and tick%15==0 then pcall(function()
   local hero=CH('PLAYER')
   if hero then
    local dlg=require 'destiny.dialogues_pnj_data'
    local jour=dlg.Journee()
    for _,sc in ipairs(dlg.SCENES or {}) do
     if not dlg.SceneDejaVue(sc.id,jour) then
      local dx=hero.Position.X-sc.x; local dy=hero.Position.Y-sc.y
      if dx*dx+dy*dy<=sc.rayon*sc.rayon then
       local a1=CH(sc.a); local a2=CH(sc.b)
       if a1 and a2 then
        dlg.MarquerScene(sc.id,jour)
        busy=true
        local s1=actors[sc.a]; local s2=actors[sc.b]
        if s1 then stop(a1,s1) end
        if s2 then stop(a2,s2) end
        -- Les deux PNJ remarquent le heros (et son partenaire) avant de
        -- discuter : regards vers les ptits, petit salut, puis echange face a face.
        tourner_vers_hero(a1)
        tourner_vers_hero(a2)
        pcall(function() local tp=CH('Teammate1'); if tp then GROUND:CharTurnToCharAnimated(tp,a1,8) end end)
        pcall(function() GROUND:CharTurnToCharAnimated(hero,a1,8) end)
        local ok=pcall(function()
         if sc.intro then
          for _,ln in ipairs(sc.intro) do
           local spk=ln[1]=='a' and a1 or a2
           pcall(function() GROUND:CharSetEmote(spk,ln[2],1) end)
           UI:SetSpeaker(spk); UI:WaitShowDialogue(ln[3]); UI:ResetSpeaker()
           GAME:WaitFrames(8)
          end
         end
         local version=sc.versions[(dlg.NuitActuelle()%2)+1]
         for _,ln in ipairs(version) do
          local spk=ln[1]=='a' and a1 or a2
          local autre=(ln[1]=='a') and a2 or a1
          pcall(function() GROUND:CharTurnToCharAnimated(spk,autre,4) end)
          pcall(function() GROUND:CharSetEmote(spk,ln[2],1) end)
          UI:SetSpeaker(spk); UI:WaitShowDialogue(ln[3]); UI:ResetSpeaker()
          GAME:WaitFrames(8)
         end
        end)
        if not ok then print('[Destiny] scene PNJ: '..sc.id) end
        if s1 then s1.next=tick+105 end
        if s2 then s2.next=tick+105 end
        spectateur_reagit(dlg,jour)
        busy=false
        break
       end
      end
     end
    end
    -- Discussions aux tableaux des quetes/primes : le joueur approche et
    -- ecoute la discussion des Pokemon sur place (une fois par nuit/tableau).
    for _,tb in ipairs(dlg.SCENES_TABLES or {}) do
     if not dlg.SceneDejaVue(tb.id,jour) then
      local dx=hero.Position.X-tb.x; local dy=hero.Position.Y-tb.y
      if dx*dx+dy*dy<=tb.rayon*tb.rayon then
       local presents={}
       for _,e in ipairs(tb.membres or {}) do local c=CH(e); if c then presents[#presents+1]={ent=e,char=c} end end
       if #presents>=2 then
        dlg.MarquerScene(tb.id,jour)
        busy=true
        for _,mm in ipairs(presents) do local s=actors[mm.ent]; if s then stop(mm.char,s) end end
        local proche=presents[1]
        for _,mm in ipairs(presents) do
         local ddx=mm.char.Position.X-hero.Position.X; local ddy=mm.char.Position.Y-hero.Position.Y
         local dex=proche.char.Position.X-hero.Position.X; local dey=proche.char.Position.Y-hero.Position.Y
         if ddx*ddx+ddy*ddy<dex*dex+dey*dey then proche=mm end
        end
        -- Les PNJ du tableau remarquent les ptits : tout le monde se retourne,
        -- le plus proche salue, puis la discussion se fait face aux visiteurs.
        for _,mm in ipairs(presents) do tourner_vers_hero(mm.char) end
        pcall(function() local tp=CH('Teammate1'); if tp then GROUND:CharTurnToCharAnimated(tp,proche.char,8) end end)
        pcall(function() GROUND:CharTurnToCharAnimated(hero,proche.char,8) end)
        local ok=pcall(function()
         if tb.intro then
          pcall(function() GROUND:CharSetEmote(proche.char,'exclaim',1) end)
          UI:SetSpeaker(proche.char); UI:WaitShowDialogue(tb.intro); UI:ResetSpeaker()
          GAME:WaitFrames(8)
         end
         local version=tb.versions[(dlg.NuitActuelle()%2)+1]
         for _,ln in ipairs(version) do
          local spk=CH(ln[1])
          if spk then
           pcall(function() GROUND:CharTurnToCharAnimated(spk,hero,4) end)
           pcall(function() GROUND:CharSetEmote(spk,ln[2],1) end)
           UI:SetSpeaker(spk); UI:WaitShowDialogue(ln[3]); UI:ResetSpeaker()
           GAME:WaitFrames(8)
          end
         end
        end)
        if not ok then print('[Destiny] table: '..tb.id) end
        for _,mm in ipairs(presents) do local s=actors[mm.ent]; if s then s.next=tick+105 end end
        spectateur_reagit(dlg,jour)
        busy=false
        break
       end
      end
     end
    end
    -- Promeneur de la nuit : boucle entre les points de la salle (vie continue).
    local PROM=SV.Destiny.Promeneur
    if PROM and PROM.ent then
     local pa=CH(PROM.ent)
     if pa and not pa.IsInteracting then
      local pts=PROM.points or {}
      if #pts>0 then
       local idx=SV.Destiny.PromIdx or 1
       if idx>#pts then idx=1 end
       local pt=pts[idx]
       local dx=pa.Position.X-pt[1]; local dy=pa.Position.Y-pt[2]
       if dx*dx+dy*dy<=49 then
        SV.Destiny.PromIdx=(idx%#pts)+1
        SV.Destiny.PromAtt=tick+180
       elseif tick>=(SV.Destiny.PromAtt or 0) then
        if ligne_libre(map,pa.Position.X,pa.Position.Y,pt[1],pt[2]) then
         pcall(function() GROUND:MoveToPosition(pa,pt[1],pt[2],false,1) end)
        else
         SV.Destiny.PromIdx=(idx%#pts)+1; SV.Destiny.PromAtt=tick+120
        end
       end
      end
     end
    end
    -- Le partenaire commente la nuit, une fois par jour (à la manière de la guilde de référence).
    if (SV.Destiny.PartenaireJour or -1)~=jour then
     local nb=0; pcall(function() nb=GAME:GetPlayerPartyCount() end)
     if nb and nb>1 then
      local txt=dlg.PartenaireTexte(dlg.NuitActuelle())
      local tp=CH('Teammate1')
      if txt and tp then
       SV.Destiny.PartenaireJour=jour
       busy=true
  pcall(function() local h=CH('PLAYER'); if h then GROUND:CharTurnToCharAnimated(tp,h,6) end end)
       local okp=pcall(function() UI:SetSpeaker(tp); UI:WaitShowDialogue(txt); UI:ResetSpeaker() end)
       if not okp then print('[Destiny] partenaire: commentaire de nuit') end
       busy=false
      end
     end
    end
   end
  end) end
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

 -- Grille du marche noir (defile) : objet anime Destiny_GrilleMarche.
 -- Fermee par defaut (frame 0, obstacles bloques). Une fois ouverte
 -- (MarcheNoirGrilleOuverteV2 dans la sauvegarde), la frame 15 transparente
 -- est l'animation par defaut, l'objet devient passant et les obstacles
 -- de la grille sont retires a chaque entree dans le defile.
 grille_est_ouverte = function()
  return SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MarcheNoirGrilleOuverteV2 == true
 end
 grille_appliquer = function(map, ouverte)
  if map == nil then return nil end
  local g = nil
  pcall(function() g = map:FindObject('GrilleMarche') end)
  if g == nil then return nil end
  -- Chaque étape en pcall séparé : un échec d'anim ne doit jamais
  -- empêcher le passage (Passable + obstacles) quand la SV dit « ouverte ».
  pcall(function()
   GROUND:ObjectSetDefaultAnim(g, 'Destiny_GrilleMarche', 60, ouverte and 15 or 0, ouverte and 15 or 0, Direction.Down)
  end)
  pcall(function() g.Passable = ouverte end)
  pcall(function()
   for gx = 19, 28 do for gy = 4, 10 do map:SetObstacle(gx, gy, ouverte and 0 or 1) end end
  end)
  return g
 end

 -- Premiere arrivee devant la grille : Crocorible laisse passer les
 -- visiteurs apres les trois regles, la grille se leve (tremblement,
 -- son de mecanisme lourd), puis le heros entre et le partenaire le suit.
 -- Le passage de la grille (Passage1) lance ensuite le transfert au marche.
 cinematic_defile = function(map)
  if busy or leaving or grille_est_ouverte() then return false end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  local croco = CH('Crocorible')
  local masc = CH('Mascaïman')
  local escro = CH('Escroco')
  if hero == nil or croco == nil or map == nil then return false end
  local grille = nil
  pcall(function() grille = map:FindObject('GrilleMarche') end)
  if grille == nil then return false end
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

  local function marcher(acteur, x, y, vitesse)
    if acteur == nil then return end
    pcall(function() GROUND:MoveToPosition(acteur, x, y, false, vitesse or 1) end)
  end

  GAME:CutsceneMode(true)
  if partenaire ~= nil then pcall(function() AI:DisableCharacterAI(partenaire) end) end

  local ok, err = pcall(function()
    GAME:MoveCamera(192, 120, 1, false)
    GAME:FadeIn(20)
    GAME:WaitFrames(10)

    -- Le heros et le partenaire se placent devant les gardes, sans
    -- jamais les traverser : marques libres dans la rangee sud.
    executer_en_parallele({
      function()
        marcher(hero, 184, 136, 1)
        cinematique.TournerGroupe({{hero, Direction.Up, 0, 4}})
      end,
      function()
        if partenaire ~= nil then marcher(partenaire, 160, 152, 1) end
        if partenaire ~= nil then cinematique.TournerGroupe({{partenaire, Direction.Up, 0, 4}}) end
      end,
    })
    cinematique.Respirer(24)
    cinematique.RegarderGroupe({
      {croco, hero, 0, 5},
      {masc, hero, 6, 5},
      {escro, hero, 12, 5},
    })
    cinematique.Respirer(12)

    -- Scene 1 : les trois regles de Crocorible.
    cinematique.Emote(partenaire, 'notice', 'EVT_Emote_Exclaim')
    cinematique.Respirer(10)
    dire_marche(partenaire, hero, 'Worried', "Attends... y’a trois crocodiles\ndevant la grille !")
    cinematique.Respirer(20)
    cinematique.Emote(croco, 'exclaim', 'EVT_Emote_Exclaim')
    cinematique.Respirer(14)
    dire_marche(croco, hero, 'Normal', "STOP ! ...Ah, c’est toi. Bon.\nLe couloir, c’est moi qui garde.\nCirculation, les ptits !")
    cinematique.Respirer(20)
    -- Échange croisé des gardes (données SCENES_COULOIR, version baskets) :
    -- Escroco menace de croquer les baskets, Crocorible rappelle la règle.
    pcall(function()
      local dlg = require('destiny.dialogues_pnj_data')
      local sc = nil
      for _, s in ipairs(dlg.SCENES_COULOIR or {}) do
        if s.id == 'couloir_crocorible_escroco' then sc = s break end
      end
      if sc ~= nil and sc.versions ~= nil and sc.versions[1] ~= nil then
        for _, ln in ipairs(sc.versions[1]) do
          local acteur = (ln[1] == 'a') and croco or escro
          if ln[2] ~= nil and ln[2] ~= '' then cinematique.Emote(acteur, ln[2], nil) end
          cinematique.Respirer(10)
          dire_marche(acteur, hero, 'Normal', ln[3])
          cinematique.Respirer(16)
        end
      end
    end)
    cinematique.RegarderGroupe({
      {hero, croco, 0, 4},
      {partenaire, croco, 6, 4},
    })
    cinematique.Respirer(12)
    cinematique.Emote(partenaire, 'sweatdrop', nil)
    cinematique.Respirer(10)
    dire_marche(partenaire, hero, 'Worried', "On vient de [color=#F8C060]Rêverie Town[color] !\nOn explore, c’est tout...")
    cinematique.Respirer(16)
    dire_marche(partenaire, hero, 'Normal', "Euh... les Cristaux Z,\nc’est bien en bas ?")
    cinematique.Respirer(20)
    cinematique.Emote(masc, 'question', nil)
    cinematique.Respirer(12)
    dire_marche(croco, hero, 'Sigh', "T’as l’œil, toi.\nIci, ça peut coûter cher, l’œil.")
    cinematique.Respirer(20)
    dire_marche(croco, hero, 'Normal', "Ici, on achète, on vend...\net on la ferme. Simple !")
    cinematique.Respirer(24)
    dire_marche(croco, hero, 'Normal', "Trois règles. UN : ce que tu vois en bas...\nça reste en bas !")
    cinematique.Respirer(16)
    dire_marche(croco, hero, 'Normal', "DEUX : pas de bagarre.\nTROIS : tu demandes rien à personne.")
    cinematique.Respirer(20)
    cinematique.Emote(escro, 'sweating', nil)
    cinematique.Respirer(10)
    dire_marche(escro, hero, 'Normal', "Si le chef dit oui, vous passez...\nMoi je dis rien. Je croque rien. ...Presque rien.")
    cinematique.Respirer(16)
    cinematique.TournerGroupe({{croco, Direction.Up, 0, 5}})
    cinematique.Respirer(14)
    dire_marche(croco, hero, 'Sigh', "Me faites pas regretter.\n...Ouvrez !")
    cinematique.Respirer(24)

    -- Scene 2 : tremblement, puis la grille se leve dans un bruit de
    -- mecanisme lourd (porte de guilde PMD du projet).
    cinematique.RegarderGroupe({
      {hero, croco, 0, 4},
      {partenaire, croco, 6, 4},
    })
    cinematique.Respirer(12)
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(1, 3, 18))
    cinematique.Respirer(18)
    SOUND:PlayBattleSE('EVT_CH02_Guild_Gate_Open')
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(0, 4, 75))
    GROUND:ObjectSetAnim(grille, 5, 0, 15, Direction.Down, 1)
    GAME:WaitFrames(88)
    SOUND:PlayBattleSE('_UNK_DUN_Clank')
    GROUND:MoveScreen(RogueEssence.Content.ScreenMover(0, 2, 20))
    cinematique.Respirer(16)
    SV.Destiny = SV.Destiny or {}
    SV.Destiny.MarcheNoirGrilleOuverteV2 = true
    grille_appliquer(map, true)
    cinematique.Respirer(20)

    -- Les gardes s'écartent : Crocorible vers l'ouest, Escroco vers l'est,
    -- Mascaïman reste au poste et laisse passer (§7.3).
    executer_en_parallele({
      function()
        marcher(croco, 144, 104, 1.5)
        cinematique.TournerGroupe({{croco, Direction.DownRight, 0, 4}})
      end,
      function()
        marcher(escro, 240, 120, 1.5)
        cinematique.TournerGroupe({{escro, Direction.DownLeft, 0, 4}})
      end,
      function()
        GAME:WaitFrames(6)
        cinematique.Emote(masc, 'happy', nil)
        cinematique.TournerGroupe({{masc, Direction.Down, 0, 4}})
      end,
    })
    cinematique.Respirer(20)
    cinematique.RegarderGroupe({
      {croco, masc, 0, 4},
      {escro, masc, 6, 4},
    })
    cinematique.Respirer(10)
    dire_marche(masc, hero, 'Normal', "La grille se lève !\nPasse... doucement.")
    cinematique.Respirer(16)
    dire_marche(croco, hero, 'Normal', "Et rappelle-toi :\nen bas, ça reste en bas !")
    cinematique.Respirer(20)

    -- Le heros passe sous la grille levee ; le partenaire hesite,
    -- puis le suit. busy est relache pour que Passage1_Touch
    -- (zone y24-48) lance le fondu vers le marche.
    SV.Destiny.MarcheNoirCineDefile = 'faite'
    busy = false
    executer_en_parallele({
      function() marcher(hero, 184, 40, 1.5) end,
      function()
        GAME:WaitFrames(24)
        if partenaire ~= nil then cinematique.Emote(partenaire, 'question', nil) end
        GAME:WaitFrames(20)
        if partenaire ~= nil then marcher(partenaire, 184, 88, 1.5) end
      end,
    })
  end)

  if not ok then
    print('[Destiny] cinematique defile : ' .. tostring(err))
    -- État restauré proprement : si la SV grille est déjà ouverte, on
    -- réapplique l'état (passage libre) ; sinon la grille reste baissée
    -- et ZoneGrille_Touch rejouera la cinématique à la prochaine entrée.
    if grille_est_ouverte() then grille_appliquer(map, true) end
    GAME:CutsceneMode(false)
    busy = false
  end
  return true
 end

 -- Premiere descente au marche noir (entree sud) : Crocorible,
 -- qui a ouvert la grille dans le defile, accueille les visiteurs a
 -- l'entree sud de la salle et les presente aux trois marchands :
 -- Mimiqui (objets de donjon uniques, cles vers les Cristaux Z),
 -- Ectoplasma (CT sur mesure), Corboss (Mega-Gemmes et tresors).
 -- File indienne desynchronisee (6/12 frames), panoramiques a vitesse
 -- constante, trajets entierement dans les couloirs libres de la salle
 -- (aucun personnage ne traverse etals ou PNJ). La musique de la carte
 -- (Shady Shop) demarre seule a l'entree.
 cinematic_marche = function(map)
  if busy or leaving then return false end
  if SV ~= nil and SV.Destiny ~= nil and SV.Destiny.MarcheNoirPremiereVisite == 'terminee' then return false end
  local hero = CH('PLAYER')
  local partenaire = CH('Teammate1')
  if hero == nil then return false end

  -- Crocorible temporaire pour la visite (retire en fin de scene).
  local croco = nil
  local ok_spawn, cree = pcall(function()
    local data = RogueEssence.Dungeon.CharData()
    data.BaseForm = RogueEssence.Dungeon.MonsterID('krookodile', 0, 'normal', Gender.Male)
    data.Nickname = 'Crocorible'
    data.Level = 5
    local a = GROUND:CreateCharacterFromCharData('CrocoribleGuide', RogueEssence.Dungeon.Character(data), 352, 360, Direction.Down)
    AI:DisableCharacterAI(a)
    a.CollisionDisabled = true
    return a
  end)
  if ok_spawn then croco = cree end
  if croco == nil then
    print('[Destiny] Crocorible guide introuvable : cinematique reportee a la prochaine entree.')
    return false
  end

  local mimikyu = CH('Mimiqui')
  local ecto = CH('Ectoplasma')
  local corboss = CH('Corboss')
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

  local function marcher(acteur, x, y, vitesse)
    if acteur == nil then return end
    pcall(function() GROUND:MoveToPosition(acteur, x, y, false, vitesse or 1) end)
  end

  local function suivre_route(acteur, route, vitesse)
    if acteur == nil then return end
    for _, pt in ipairs(route) do
      marcher(acteur, pt[1], pt[2], vitesse)
    end
  end

  local function panoramique(x, y, vitesse)
    local centre = {X = 336, Y = 240}
    pcall(function() centre = GAME:GetCameraCenter() end)
    if centre == nil or centre.X == nil or centre.Y == nil then centre = {X = 336, Y = 240} end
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
    pcall(function() GROUND:RemoveCharacter('CrocoribleGuide') end)
    pcall(function()
      if partenaire ~= nil then
        local team = require 'destiny.equipe_scene'
        team.Suivre(partenaire, hero)
      end
    end)
    GAME:MoveCamera(0, 0, 1, true)
    GAME:CutsceneMode(false)
    busy = false
  end

  local function visite(route_g, route_h, route_p, cam_x, cam_y)
    executer_en_parallele({
      function() panoramique(cam_x, cam_y, 1.5) end,
      function() suivre_route(croco, route_g, 1.5) end,
      function()
        GAME:WaitFrames(6)
        if partenaire ~= nil then suivre_route(partenaire, route_p, 1.5) end
      end,
      function()
        GAME:WaitFrames(12)
        suivre_route(hero, route_h, 1.5)
      end,
    })
    cinematique.Respirer(20)
  end

  GAME:CutsceneMode(true)
  if partenaire ~= nil then pcall(function() AI:DisableCharacterAI(partenaire) end) end

  local ok, err = pcall(function()
    GAME:MoveCamera(336, 328, 1, false)
    GAME:FadeIn(30)
    GAME:WaitFrames(60)

    -- Scene 3 : decouverte de la salle, depuis l'entree sud.
    executer_en_parallele({
      function()
        marcher(hero, 328, 384, 1)
        cinematique.TournerGroupe({{hero, Direction.Up, 0, 4}})
      end,
      function()
        if partenaire ~= nil then marcher(partenaire, 352, 384, 1) end
        if partenaire ~= nil then cinematique.TournerGroupe({{partenaire, Direction.UpLeft, 0, 4}}) end
      end,
      function() cinematique.TournerGroupe({{croco, Direction.DownLeft, 0, 5}}) end,
    })
    cinematique.Respirer(24)
    cinematique.Emote(partenaire, 'exclaim', 'EVT_Emote_Exclaim')
    cinematique.Respirer(10)
    dire_marche(partenaire, hero, 'Surprised', "Wouah... Tout ça,\njuste sous [color=#F8C060]Rêverie Town[color] ?!")
    cinematique.Respirer(20)
    dire_marche(croco, hero, 'Normal', "Suivez. Je vous présente tout...\nune seule fois. Écoutez bien, les ptits.")
    cinematique.Respirer(24)

    -- Scene 4 : Mimiqui, a l'est — objets uniques et cles speciales.
    -- Choregraphie refaite sur les murs refaits : plus aucune diagonale a
    -- travers les stands/brasiers/meubles du calque objets. Le guide ouvre
    -- la marche (couloir est x=480), le heros suit (x=488), le partenaire
    -- ferme (x=496) ; departs decales de 0/6/12 frames dans visite().
    visite(
      {{336,360},{336,312},{424,312},{424,360},{472,360},{424,360},{424,264},{432,264},{432,256},{440,256},{440,248},{448,248},{448,216},{480,216},{472,216}},
      {{328,384},{328,360},{328,312},{424,312},{424,360},{472,360},{424,360},{424,264},{432,264},{432,256},{440,256},{440,248},{448,248},{448,216},{488,216}},
      {{352,384},{352,360},{352,312},{424,312},{424,360},{472,360},{424,360},{424,264},{432,264},{432,256},{440,256},{440,248},{448,248},{448,216},{496,216},{504,216}},
      480, 210)
    cinematique.TournerGroupe({
      {croco, Direction.UpRight, 0, 4},
      {hero, Direction.UpRight, 6, 4},
      {partenaire, Direction.Up, 12, 4},
    })
    if mimikyu ~= nil then
      cinematique.TournerGroupe({{mimikyu, Direction.DownLeft, 0, 5}})
      cinematique.Emote(mimikyu, 'happy', nil)
    end
    cinematique.Respirer(16)
    dire_marche(mimikyu, hero, 'Normal', "Psst... approche, approche... doucement.")
    cinematique.Respirer(14)
    cinematique.Emote(partenaire, 'question', 'EVT_Emote_Confused')
    cinematique.Respirer(14)
    dire_marche(mimikyu, hero, 'Normal', "Toi... tu cherches des trucs bizarres, hein ?\nDes trucs d’en bas ?")
    cinematique.Respirer(16)
    dire_marche(partenaire, hero, 'Worried', "Des objets... de donjon ?")
    cinematique.Respirer(16)
    dire_marche(mimikyu, hero, 'Happy', "Des objets de donjon uniques !\nDes reliques ! Des trésors fermés à clé !")
    cinematique.Respirer(16)
    dire_marche(mimikyu, hero, 'Normal', "Et des clés spéciales ! Elles ouvrent\ndes portes même pas sur les cartes !")
    cinematique.Respirer(18)
    dire_marche(partenaire, hero, 'Surprised', "Des portes... avec des Cristaux Z ?")
    cinematique.Respirer(16)
    dire_marche(mimikyu, hero, 'Sigh', "Peut-être... Moi je vends les portes.\nDerrière... c’est votre problème. Héhé.")
    cinematique.Respirer(20)
    dire_marche(croco, hero, 'Normal', "On n’insiste pas, ici.")
    cinematique.Respirer(24)

    -- Scene 5 : Ectoplasma, a l'ouest — CT sur mesure.
    -- Traversee par la bande nord y=200 (seule lane continue de x=104 a
    -- x=576), descente par les couloirs ouest x=152/160/176 : un couloir
    -- par acteur, aucun croisement ni meuble traverse.
    visite(
      {{472,216},{480,216},{480,200},{152,200},{152,200},{144,200}},
      {{488,216},{488,200},{160,200},{168,200},{168,216}},
      {{504,216},{496,216},{496,200},{176,200},{176,216}},
      220, 210)
    cinematique.TournerGroupe({
      {croco, Direction.Up, 0, 4},
      {hero, Direction.Up, 6, 4},
      {partenaire, Direction.Up, 12, 4},
    })
    if ecto ~= nil then cinematique.Emote(ecto, 'happy', nil) end
    cinematique.Respirer(14)
    dire_marche(ecto, hero, 'Happy', "Bouh !")
    cinematique.Respirer(16)
    cinematique.Emote(partenaire, 'exclaim', 'EVT_Emote_Exclaim')
    cinematique.Emote(hero, 'sweatdrop', nil)
    cinematique.Respirer(14)
    dire_marche(ecto, hero, 'Happy', "Bienvenue, bienvenue ! Je vends des CT !\nPas des CT normales, hein !")
    cinematique.Respirer(16)
    dire_marche(ecto, hero, 'Normal', "Des techniques sur mesure ! Dessinées\npour ce monde-ci ! Nulle part ailleurs !")
    cinematique.Respirer(16)
    dire_marche(partenaire, hero, 'Worried', "Sur mesure... pour qui ?")
    cinematique.Respirer(16)
    dire_marche(ecto, hero, 'Sigh', "Pour celui qui les utilise !\nLa plupart du temps. Héhé.")
    cinematique.Respirer(20)
    dire_marche(croco, hero, 'Normal', "On passe.")
    cinematique.Respirer(24)

    -- Scene 6 : Corboss, au nord — Mega-Gemmes et tresors sans provenance.
    -- Retour par la meme bande nord, puis chaque acteur descend de 8 px
    -- vers sa place face au comptoir (x=336 guide, 320 heros, 304 partenaire).
    visite(
      {{144,200},{152,200},{152,200},{336,200},{336,208}},
      {{168,216},{168,200},{160,200},{320,200},{320,208}},
      {{176,216},{176,200},{304,200},{304,208}},
      328, 190)
    cinematique.TournerGroupe({
      {croco, Direction.Up, 0, 4},
      {hero, Direction.Up, 6, 4},
      {partenaire, Direction.Up, 12, 4},
    })
    if corboss ~= nil then
      cinematique.TournerGroupe({{corboss, Direction.Down, 0, 5}})
      cinematique.Emote(corboss, 'question', nil)
    end
    cinematique.Respirer(16)
    dire_marche(corboss, hero, 'Normal', "Crocorible. Tu m’amènes des ptits ?")
    cinematique.Respirer(16)
    cinematique.Emote(partenaire, 'sweatdrop', 'EVT_Emote_Sweatdrop')
    cinematique.Respirer(14)
    dire_marche(croco, hero, 'Normal', "Ils achètent. Peut-être.")
    cinematique.Respirer(16)
    dire_marche(corboss, hero, 'Happy', "Hm. Ici, je vends les bonnes Méga-Gemmes.\nPas toutes. Les bonnes.")
    cinematique.Respirer(16)
    dire_marche(corboss, hero, 'Normal', "Et des trésors rares.\nOn ne demande pas d’où ils viennent. Jamais.")
    cinematique.Respirer(16)
    dire_marche(partenaire, hero, 'Worried', "La provenance... ?")
    cinematique.Respirer(16)
    dire_marche(corboss, hero, 'Sigh', "Être curieux coûte cher, ici.\nPlus cher que mes gemmes.")
    cinematique.Respirer(16)
    dire_marche(corboss, hero, 'Happy', "Revenez avec des Black Tickets...\nou ne revenez pas du tout.")
    cinematique.Respirer(24)

    -- Scene 7 : bilan devant Corboss, rappel de la regle numero un,
    -- puis le controle est rendu (Crocorible retire par restaurer()).
    cinematique.TournerGroupe({{croco, Direction.Down, 0, 5}})
    cinematique.Respirer(14)
    dire_marche(croco, hero, 'Normal', "Voilà ! Les portes de Mimiqui,\nles CT d’Ectoplasma, les gemmes de Corboss !")
    cinematique.Respirer(18)
    dire_marche(croco, hero, 'Normal', "Et la règle numéro un :\nen bas, ça reste en bas !")
    cinematique.Respirer(18)
    dire_marche(partenaire, hero, 'Normal', "Compris ! On explore,\nc’est tout... promis !")
    cinematique.Respirer(24)
    executer_en_parallele({
      function() cinematique.Emote(partenaire, 'happy', nil) end,
      function()
        GAME:WaitFrames(6)
        cinematique.Emote(hero, 'exclaim', nil)
      end,
    })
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
  else local dest_id=ids[dest]; if dest==2 then dest_id=meteo_reverie.CarteMarcheNoir() end; GAME:EnterGroundMap('reverie',dest_id,delta==1 and 'entrance' or 'retour') end
 end
 function m.Passage0_Touch(obj,hero) go(hero,-1) end
 function m.Passage1_Touch(obj,hero) go(hero,1) end
 function m.ZoneGrille_Touch(obj,hero)
  if k~=1 or busy or leaving then return end
  if hero==nil or hero.EntName~='PLAYER' then return end
  if grille_est_ouverte and grille_est_ouverte() then return end
  if cinematic_defile then cinematic_defile(carte) end
 end
 function m.TableauMarcheNoir_Action(obj,hero)
  if busy or leaving then return end
  busy=true
  local ok,err=pcall(function() require('destiny.missions_marche_noir').OuvrirTableau() end)
  if not ok then print('[Destiny] Tableau du Marche Noir : '..tostring(err)) end
  busy=false
 end
 m.TableauMarcheNoirB_Action=m.TableauMarcheNoir_Action
 function m.TableauReverie_Action(obj,hero)
  if busy or leaving then return end
  busy=true
  local ok,err=pcall(function() require('destiny.missions_reverie').OuvrirTableau() end)
  if not ok then print('[Destiny] Tableau de Reverie : '..tostring(err)) end
  pcall(function()
   local core=require('destiny.missions_quotidiennes')
   if core.demande_remise=='reverie' then
    core.demande_remise=nil
    UI:WaitShowDialogue('La remise des missions officielles se fait au comptoir de la salle des missions de la guilde, devant les deux tableaux.')
   end
  end)
  busy=false
 end
 return m
end
return S
