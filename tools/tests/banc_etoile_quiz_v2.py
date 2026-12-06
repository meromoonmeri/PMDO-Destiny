"""Exécute la véritable fonction locale du quiz avec des doubles PMDO.
Le callback, les trajectoires, les poses et les déclenchements audio sont ceux
livrés au jeu. Ce banc n'est pas un moteur graphique PMDO.
"""
from pathlib import Path
from lupa.lua54 import LuaRuntime

SETUP=r'''
for _,name in ipairs({'origin.common','destiny.ground.personality_test.quiz_data',
 'destiny.starter_pool','destiny.talents_depart','destiny.recrutement'})do
 package.preload[name]=function()return {}end
end
frame=0;closed=false;down={};logs={};sound_events={}
print=function(s)logs[#logs+1]=s end
local function collection()
 return {list={},Add=function(self,v)self.list[#self.list+1]=v end,
 Insert=function(self,i,v)table.insert(self.list,i+1,v)end}
end
local function loc(x,y)return {X=x,Y=y}end
RogueElements={Loc=loc,Rect={FromPoints=function()return {}end},DirH={None=0}}
RogueEssence={Content={GraphicsManager={WindowZoom=1},AnimData=function(name,time)
 return {AnimIndex=name,FrameTime=time,StartFrame=0,EndFrame=0}end},Menu={}}
RogueEssence.Menu.MenuDirTex=setmetatable({TexType={Object='Object',OBJ='Object',Particle='Particle'}},
 {__call=function(_,name,p,kind,anim)return {Label=name,Loc=p,Type=kind,Anim=anim}end})
RogueEssence.Menu.ScriptableMenu=function(label,x,y,w,h,cb)
 if fail_construction then error('construction injectée')end
 return {Label=label,callback=cb,LowerSummaryMenus=collection()}
end
RogueEssence.Menu.SummaryMenu=function(label,rect)return {Elements=collection()}end
RogueEssence.Menu.MenuText=function(label,text,p,dir)return {Label=label,text=text,SetText=function(self,s)self.text=s end}end
_GAME={MetaInputManager={MouseLoc=loc(160,102)}}
GAME={IsInputDown=function(_,key)return down[key]==true end,WaitFrames=function()error('attente interdite dans le callback')end}
SOUND={PlayBattleSE=function(_,name)
 if fail_sound then error('son injecté absent')end
 sound_events[#sound_events+1]={name=name,frame=frame}
end,PlaySE=function()error('ancien son de menu interdit')end}
_MENU={RemoveMenu=function()closed=true end}
UI={SetCustomMenu=function(_,menu)
 if fail_menu then error('ouverture injectée')end
 current=menu
end,
WaitForChoice=function()
 for i=1,4000 do
  frame=frame+1;driver(frame)
  if fail_update then error('driver failure')end
  current.callback({})
  if capture~=nil then capture(frame,current)end
  if closed then return end
 end
 error('menu non terminé après 4000 frames')
end}
function find_upvalue(f,name)
 for i=1,100 do
  local n,v=debug.getupvalue(f,i)
  if n==nil then break end
  if n==name then return v end
 end
 error('Fonction locale introuvable : '..name)
end
'''

class QuizHarness:
    def __init__(self,root):
        self.root=Path(root);self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(SETUP)
        self.lua.globals().quiz=self.lua.execute((self.root/'game/Data/Script/destiny/ground/personality_test/init.lua').read_text())
        self.lua.execute("former=find_upvalue(find_upvalue(quiz.Quiz,'reveler_starter'),'former_etoile_fluide')")
        self.offset=0;self.events=[]

    def run(self,slug='Eau',incolore=False,auto=False,input_fn=None,capture=None,anchor=None):
        g=self.lua.globals();g.frame=0;g.closed=False
        if input_fn is None:input_fn=lambda f:[]
        def drive(f):
            g.down=self.lua.table_from({int(key):True for key in input_fn(f)})
        g.driver=drive;g.capture=capture
        options={'incolore':incolore,'auto':auto}
        if anchor is not None:options.update(ancre_x=anchor[0],ancre_y=anchor[1])
        before=len(g.sound_events)
        result=g.former(self.lua.table_from({'etoile_type':slug}),self.lua.table_from(options))
        frames=int(g.frame)
        for i in range(before+1,len(g.sound_events)+1):
            e=g.sound_events[i];self.events.append({'name':e.name,'frame':self.offset+int(e.frame)})
        self.offset+=frames
        return result,frames

    @property
    def logs(self):return list(self.lua.globals().logs.values())
