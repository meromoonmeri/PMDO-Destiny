local S={x=320,y=288}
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
 local tick,busy,leaving=0,false,false
 local function stop(a,s)
  if s and s.walk then TASK:StopEntityTask(a);s.walk=false;GROUND:CharEndAnim(a) end
 end
 function m.Init(map)
  actors={};tick=0;busy=false;leaving=false
  map.EdgeView=RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  for i,d in ipairs(defs) do actors[d[1]]={next=45*i,walk=false,target=5} end
  local hero=CH('PLAYER')
  -- Une cinématique interrompue sur une autre carte peut avoir laissé
  -- le héros sans collision : restaurer l'état normal à chaque entrée
  -- dans ces cartes, y compris après un chargement de sauvegarde.
  if hero then hero.CollisionDisabled=false end
  if hero and GAME:GetPlayerPartyCount()>1 then
   local team=require 'destiny.equipe_scene'
   local x,y=hero.Position.X,hero.Position.Y
   for _,v in ipairs({{16,0},{-16,0},{0,16},{0,-16}}) do
    local u,w=x+v[1],y+v[2]
    local ok=true
    for i=math.floor(u/8),math.floor((u+15)/8) do for j=math.floor(w/8),math.floor((w+15)/8) do if map:GetObstacle(i,j)~=0 then ok=false end end end
    if ok then team.Suivre(team.Partenaire(u,w,hero.Direction),hero);break end
   end
  end
 end
 function m.Enter(map) GAME:FadeIn(20) end
 function m.GameLoad(map) m.Init(map);m.Enter(map) end
 function m.GameSave(map) end
 function m.SetBusy(value) busy=value==true end
 function m.IsBusy() return busy or leaving end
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
 local reactions={'question','exclaim','happy','happy','question','exclaim','happy','exclaim','sweating','question','exclaim','happy','question','happy'}
 local function advance(a,s,d)
  if d.route then
   local route=d.route
   s.i=s.i or 2;s.dir=s.dir or 1
   local goal=route[s.i];s.walk=true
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
  local t=s.target;s.walk=true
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
     else advance(a,s,d) end
    end
   end
  end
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
  else
   local point = delta==1 and 'entrance' or 'retour'
   local cible=ids[dest]
   if dest==2 then
    SV.Destiny=SV.Destiny or {}
    if not SV.Destiny.MarcheNoirVisite then
     SV.Destiny.MarcheNoirIntroEnCours=true
     point='arrivee_sud'
    end
    -- Mission 2 : le marché est joué sur sa variante d'ambiance du moment
    -- (repli sur crépuscule pendant la première arrivée, cf. meteo).
    local ok_m,meteo=pcall(require,'destiny.meteo_reverie')
    if ok_m and meteo and meteo.CarteMarcheNoir then
     cible=meteo.CarteMarcheNoir()
    elseif SV.Destiny.MarcheNoirIntroEnCours==true then
     cible='reverie_marche_noir_crepuscule'
    end
   end
   GAME:EnterGroundMap('reverie',cible,point)
  end
 end
 function m.Passage0_Touch(obj,hero) go(hero,-1) end
 function m.Passage1_Touch(obj,hero) go(hero,1) end
 return m
end
return S
