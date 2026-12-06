"""Contrats du pack actif et execution Lua simulee. PAS un playtest PMDO."""
from pathlib import Path
import json, sys, hashlib, struct
from lupa import LuaRuntime
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from lib_tiles import read_tilesheet
from exporter_bois_perdus_fleurs import M

def load(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def main():
    sources=ROOT/'art/source/bois_perdus_sous_bois'
    total=0
    for variant,bank,kinds in [('SousBois','BoisPerdusSousBois',('wall','secondary','floor')),('Sentiers','BoisPerdusSentiers',('floor',))]:
        ts,cells=read_tilesheet(ROOT/f'game/Content/Tile/{bank}.tile');assert ts==24
        for part,kind in enumerate(('wall','secondary','floor')):
            if kind not in kinds:continue
            name='lost_wood_sentiers' if variant=='Sentiers' else f'lost_wood_{kind}'
            obj=load(f'game/Data/AutoTile/{name}.json')['Object'];tiles=obj['Tiles'];assert len(tiles)==48
            for j,mask in enumerate(M):
                if mask<0:continue
                row=tiles[f'Tilex{mask:02X}'];assert 1<=len(row)<=3
                for layers in row:
                    vi=layers[0]['Frames'][0]['TexLoc']['X']//18
                    ref=Image.open(sources/f'DTEF/MystifyingForest_{variant}/tileset_{vi}.png').convert('RGBA')
                    x,y=part*6+j%6,j//6
                    expected=np.array(ref.crop((x*24,y*24,(x+1)*24,(y+1)*24)),dtype=np.uint16)
                    expected[:,:,:3]=(expected[:,:,:3]*expected[:,:,3:4]+127)//255
                    assert np.array_equal(np.array(cells[(x+vi*18,y)]),expected.astype('uint8'));total+=1
                    for layer in layers:
                        for f in layer['Frames']:
                            assert f['Sheet']==bank and (f['TexLoc']['X'],f['TexLoc']['Y']) in cells
                    if kind=='secondary' and len(layers)>1:
                        assert [(x['FrameLength'],len(x['Frames'])) for x in layers[1:]]==([(25,16)] if mask==255 else [(25,16),(15,16)])
        # Les parois et l'eau du DTEF installe sont celles du reference canonique.
        for vi in range(3):
            a=np.array(Image.open(sources/f'DTEF/MystifyingForest_{variant}/tileset_{vi}.png'))
            b=np.array(Image.open(sources/f'References/MystifyingForest/tileset_{vi}.png'))
            assert np.array_equal(a[:,:288],b[:,:288])
    terrain=load('game/Data/Terrain/lost_wood_grass.json')['Object']
    assert terrain['BlockType']==0 and terrain['BlockLight'] is True
    assert terrain['OnRefresh']==[{'Key':{'str':[0]},'Value':{'$type':'PMDC.Dungeon.SetSightEvent, PMDC','CharSight':v,'Sight':2}} for v in (False,True)]
    assert any('FoliageTerrainState' in x['$type'] for x in terrain['TerrainStates'])
    assert 'lost_wood_grass' in load('game/Data/Terrain/index.idx')['Object']
    for seg in load('game/Data/Zone/lost_wood.json')['Object']['Segments']:
        assert len(seg['Floors'])==4
        for floor in seg['Floors']:
            steps=floor['GenSteps']
            for s in steps:
                v=s['Value']
                if 'MapDataStep' in v['$type']:assert v['TileSight']==0 and v['CharSight']==1
                if 'MapDictTextureStep' in v['$type']:assert v['TextureMap']['lost_wood_grass']=='tall_grass_dark'
                if 'MapEffectStep' in v['$type']:
                    for hook in ('OnMapStarts','OnWalks','OnTurnStarts','OnTurnEnds'):
                        ev=[e for e in v['Effect'][hook] if e['Value'].get('Script')=='DestinyLostWoodGrassRefresh']
                        assert len(ev)==1 and 'SingleCharScriptEvent' in ev[0]['Value']['$type']
    lua=LuaRuntime(unpack_returned_tuples=True)
    lua.execute(MOCK)
    lua.execute((ROOT/'game/Data/Script/destiny/mapgen_lost_wood.lua').read_text())
    results=lua.eval('run_tests')()
    print(f'PASS : {total} cellules de base actives pixel-identiques au pack approuve ; eau/parois canoniques, animations, 8 etages et hooks de vision conformes.')
    print(results)
    print('Limite : donnees + Lua execute avec doublures. Rendu, champ de vision partage et interactions natives restent a jouer dans PMDO.')

MOCK=r'''
FLOOR_GEN_SCRIPT={};SINGLE_CHAR_SCRIPT={}
RogueElements={Loc=function(x,y)return {X=x,Y=y}end}
local function list()local a={Count=0};function a:Add(v)self[self.Count]=v;self.Count=self.Count+1 end;return a end
local function empty()return {IsEmpty=function()return true end}end
local function tile(id)
 local t={ID=id,Effect={ID=''},Data={StableTex=false}}
 function t:TileEquivalent(other)return self.ID==other.ID end
 return t
end
RogueEssence={Dungeon={Tile=tile,AutoTile=function(id)return {ID=id,IsEmpty=function()return false end}end},
 Content={DrawLayer={Bottom=1,Front=2},ObjAnimData=function(...)return {}end},
 Ground={AnimLayer=function()return {Anims=list()}end,GroundAnim=function(...)return {}end}}
function make_map(seed,w,h)
 local m={Width=w,Height=h,WallTerrain=tile('wall'),RoomTerrain=tile('floor'),Rand={},Map={Layers=list(),Decorations=list()},GenEntrances=list(),GenExits=list()}
 local rand=seed
 function m.Rand:Next(a,b)
  if b==nil then b=a;a=0 end
  rand=(rand*48271)%2147483647;return a+rand%(b-a)
 end
 m.tiles={};local hallY=math.floor(h/2)
 for x=0,w-1 do
  m.tiles[x]={}
  for y=0,h-1 do
   local wall=x==0 or y==0 or x==w-1 or y==h-1 or (x==math.floor(w/2) and math.abs(y-hallY)>1)
   m.tiles[x][y]=tile(wall and 'wall' or 'floor')
  end
 end
 m.tiles[3][3].Effect.ID='tile_wonder';m.tiles[4][3].Data.StableTex=true
 m.GenEntrances:Add({Loc={X=2,Y=hallY}});m.GenExits:Add({Loc={X=w-3,Y=hallY}})
 m.RoomPlan={HallCount=1,GetHall=function()return {Draw={Start={X=1,Y=hallY-1},Size={X=w-2,Y=3}}}end}
 function m.Map:AddLayer(name)
  local layer={Name=name,Tiles={}}
  for x=0,w-1 do layer.Tiles[x]={};for y=0,h-1 do layer.Tiles[x][y]=empty()end end
  self.Layers:Add(layer)
 end
 m.Map:AddLayer('Decor existant');m.Map.Layers[0].Tiles[5][3]={IsEmpty=function()return false end}
 function m:GetTile(loc)if self.tiles[loc.X]then return self.tiles[loc.X][loc.Y]end end
 function m:HasTileEffect(loc)
  if self:GetTile(loc).Effect.ID~=''then return true end
  for _,li in ipairs({self.GenEntrances,self.GenExits})do for i=0,li.Count-1 do local p=li[i].Loc;if p.X==loc.X and p.Y==loc.Y then return true end end end
  return false
 end
 function m:TrySetTile(loc,t)assert(not self:HasTileEffect(loc));self.tiles[loc.X][loc.Y]=t;return true end
 function m:TileBlocked(loc)local t=self:GetTile(loc);return t.ID=='wall'or t.ID=='water'end
 return m,hallY
end
function snapshot(m)
 local s={};for y=0,m.Height-1 do for x=0,m.Width-1 do s[#s+1]=m.tiles[x][y].ID end end;return table.concat(s,',')
end
function run_tests()
 local grassTotal=0
 for seed=1,200 do
  local w=24+seed%5*8;local h=24+seed%4*8
  local m,hy=make_map(seed,w,h)
  FLOOR_GEN_SCRIPT.DestinyLostWoodRiviereEtLucioles(m,{})
  local grass=0
  for x=0,w-1 do for y=0,h-1 do
   local t=m.tiles[x][y]
   if t.ID=='lost_wood_grass'then
    grass=grass+1;assert(y<hy-1 or y>hy+1,'sentier envahi')
    assert(not m:HasTileEffect({X=x,Y=y}),'effet remplace')
    for _,li in ipairs({m.GenEntrances,m.GenExits})do for i=0,li.Count-1 do local p=li[i].Loc;assert(math.abs(x-p.X)>2 or math.abs(y-p.Y)>2,'depart/escalier masque')end end
   end
   if math.abs(y-hy)<=1 and x>0 and x<w-1 then assert(not m:TileBlocked({X=x,Y=y}),'passage coupe')end
  end end
  assert(grass>0,'aucune herbe sur ce cas de test');grassTotal=grassTotal+grass
  assert(m.tiles[3][3].Effect.ID=='tile_wonder' and m.tiles[4][3].Data.StableTex and m.tiles[5][3].ID=='floor','case protegee ecrasee')
  assert(m.Map.Decorations.Count==1,'lucioles perdues')
  local other=make_map(seed,w,h);FLOOR_GEN_SCRIPT.DestinyLostWoodRiviereEtLucioles(other,{})
  assert(snapshot(m)==snapshot(other),'generation non deterministe')
 end
 -- Doublure de RefreshTraits : teste que le hook reclame un recalcul natif
 -- en entree COMME en sortie, sans imposer Clear ni effacer les statuts.
 local actor={terrain='floor',TileSight=-1,CharSight=-1,calls=0,explored=0}
 actor.MemberTeam={ContainingMap={UpdateExploration=function(_,ch)ch.explored=ch.explored+1 end}}
 function actor:RefreshTraits()
  self.calls=self.calls+1;self.TileSight=-1;self.CharSight=-1
  if self.terrain=='lost_wood_grass'then self.TileSight=2;self.CharSight=2 end
  if self.blind then self.TileSight=3;self.CharSight=3 end
 end
 for i=1,100 do
  actor.terrain='lost_wood_grass';SINGLE_CHAR_SCRIPT.DestinyLostWoodGrassRefresh(nil,nil,{User=actor},{})
  assert(actor.TileSight==2 and actor.CharSight==2)
  actor.terrain='floor';SINGLE_CHAR_SCRIPT.DestinyLostWoodGrassRefresh(nil,nil,{User=actor},{})
  assert(actor.TileSight==-1 and actor.CharSight==-1)
 end
 actor.blind=true;SINGLE_CHAR_SCRIPT.DestinyLostWoodGrassRefresh(nil,nil,{User=actor},{});assert(actor.TileSight==3)
 assert(actor.calls==201 and actor.explored==201,'decouverte non synchronisee')
 SINGLE_CHAR_SCRIPT.DestinyLostWoodGrassRefresh(nil,nil,{},{})
 return 'PASS Lua simule : 200 graines x2 reproductibles, '..grassTotal..' cases herbe, chemins/escaliers/eau/decors/lucioles preserves ; 100 entrees/sorties + statut vision.'
end
'''
if __name__=='__main__':main()
