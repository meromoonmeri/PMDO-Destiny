-- Contrat d'initialisation du souterrain sans dépendre du binaire PMDO.
local partenaire={CollisionDisabled=true}
local suivi=false
package.preload['origin.common']=function() return {} end
package.preload['destiny.equipe_scene']=function()
  return {
    Partenaire=function(x,y,dir) partenaire.spawn={x=x,y=y,dir=dir};return partenaire end,
    Suivre=function(p,h) suivi=(p==partenaire and h~=nil) end
  }
end
local hero={Position={X=328,Y=384},Direction=4,CollisionDisabled=true}
CH=function(n) if n=='PLAYER' then return hero end end
GAME={GetPlayerPartyCount=function() return 2 end}
RogueEssence={Dungeon={BaseMap={ScrollEdge={Clamp=1}}},Ground={GroundObject=function()return{SetTriggerType=function()end,OnMapInit=function()end}end,GroundEntity={EEntityTriggerTypes={Action=2,Touch=1}}}}
RogueElements={Rect=function(x,y,w,h)return{X=x,Y=y,Width=w,Height=h}end}
local map={GetObstacle=function(self,x,y) return 0 end,FindObject=function(self,n) return self._o and self._o[n] end,AddObject=function(self,o) self._o=self._o or {};self._o[o.EntName]=o end}
local scene=require('destiny.souterrain_scene').make(2,{})
scene.Init(map)
assert(hero.CollisionDisabled==false,'le héros doit récupérer ses collisions en entrant')
assert(partenaire.CollisionDisabled==true,'le compagnon doit rester non bloquant après Suivre')
assert(suivi,'le compagnon doit être créé et rattaché au héros')
assert(partenaire.spawn.x==344 and partenaire.spawn.y==384,'le compagnon doit apparaître dans la case libre voisine')

-- Chemin defile (k=1) : Init doit appliquer l'etat de la grille sans
-- erreur meme si l'objet grille est absent de la carte de test.
local scene1=require('destiny.souterrain_scene').make(1,{})
local map1={GetObstacle=function(self,x,y) return 0 end,FindObject=function(self,n) return self._o and self._o[n] end,AddObject=function(self,o) self._o=self._o or {};self._o[o.EntName]=o end}
scene1.Init(map1)
assert(scene1.ZoneGrille_Touch~=nil,'le déclencheur de la cinématique de grille doit exister')
assert(scene1.Passage1_Touch~=nil,'Passage1 doit rester branché')
