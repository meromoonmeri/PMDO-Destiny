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
local hero={Position={X=56,Y=216},Direction=0,CollisionDisabled=true}
CH=function(n) if n=='PLAYER' then return hero end end
GAME={GetPlayerPartyCount=function() return 2 end}
RogueEssence={Dungeon={BaseMap={ScrollEdge={Clamp=1}}}}
local map={GetObstacle=function(self,x,y) return 0 end}
local scene=require('destiny.souterrain_scene').make(2,{})
scene.Init(map)
assert(hero.CollisionDisabled==false,'le héros doit récupérer ses collisions en entrant')
assert(partenaire.CollisionDisabled==false,'le compagnon doit récupérer ses collisions après Suivre')
assert(suivi,'le compagnon doit être créé et rattaché au héros')
assert(partenaire.spawn.x==72 and partenaire.spawn.y==216,'le compagnon doit apparaître dans la case libre voisine')
