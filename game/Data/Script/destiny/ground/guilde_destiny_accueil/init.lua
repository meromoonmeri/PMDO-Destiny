require 'origin.common'

-- Salle d'accueil de la Grande Guilde Destiny (guilde_destiny_accueil,
-- 64x48 cases) : la grille portcoulissante de l'entree sud
-- (objet GrilleEntree, sprite Guilde_GrilleEntree, frames adaptees de
-- Destiny_GrilleMarche : 64x80, 16 frames de levee).
--
-- Comportement (meme patron que la grille du marche noir dans
-- souterrain_scene) :
--   * grille fermee par defaut a chaque entree dans la salle : frame 0,
--     objet non passant, cases gx29-34 / gy39-40 bloquees ;
--   * le heros touche la zone sud (sur le tapis, cote porte) ou la zone
--     nord (cote salle) : la grille se leve (animation 0 -> 15, son de
--     mecanisme lourd EVT_CH02_Guild_Gate_Open), devient passante et
--     libere les cases ;
--   * le heros s'enfonce dans la salle jusqu'a la zone lointaine :
--     la grille redescend derriere lui (animation 15 -> 0, claquement),
--     rebloque les cases. Revenir vers la porte la releve a nouveau.
--
-- Constantes a ajuster apres un premier passage PMDO Dev si l'ancrage
-- du sprite ne colle pas a l'écran :
--   * GrilleEntree.DrawOffset (-8,-72) dans le .rsground place le bas
--     des pointes a y=320 pour un collider a (232,312) ;
--   * le sens de l'animation de descente (ObjectSetAnim 15 -> 0,
--     AnimDir -1) est best-effort : l'etat final (frame + obstacles)
--     est de toute facon applique par appliquer().

local m = {}
local carte = nil
local busy, leaving = false, false
local ouverte = false

local ANIM = 'Guilde_GrilleEntree'
local GX0, GX1 = 29, 34
local GY0, GY1 = 39, 40

local function appliquer(map, ouv)
  if map == nil then return nil end
  local g = nil
  pcall(function() g = map:FindObject('GrilleEntree') end)
  if g == nil then return nil end
  pcall(function()
    if ouv then
      GROUND:ObjectSetDefaultAnim(g, ANIM, 60, 15, 15, Direction.Down)
      g.Passable = true
      for gx = GX0, GX1 do for gy = GY0, GY1 do map:SetObstacle(gx, gy, 0) end end
    else
      GROUND:ObjectSetDefaultAnim(g, ANIM, 60, 0, 0, Direction.Down)
      g.Passable = false
      for gx = GX0, GX1 do for gy = GY0, GY1 do map:SetObstacle(gx, gy, 1) end end
    end
  end)
  ouverte = ouv
  return g
end

local function animer(map, ouv)
  if map == nil then return end
  local g = nil
  pcall(function() g = map:FindObject('GrilleEntree') end)
  if g == nil then appliquer(map, ouv) return end
  busy = true
  pcall(function()
    if ouv then
      SOUND:PlayBattleSE('EVT_CH02_Guild_Gate_Open')
      GROUND:ObjectSetAnim(g, 5, 0, 15, Direction.Down, 1)
    else
      GROUND:ObjectSetAnim(g, 5, 15, 0, Direction.Down, -1)
    end
    GAME:WaitFrames(88)
  end)
  pcall(function() SOUND:PlayBattleSE('_UNK_DUN_Clank') end)
  appliquer(map, ouv)
  busy = false
end

local function lever()
  if busy or leaving or ouverte or carte == nil then return end
  animer(carte, true)
end

local function baisser()
  if busy or leaving or not ouverte or carte == nil then return end
  animer(carte, false)
end

local function touche_levee(obj, hero)
  if busy or leaving then return end
  if hero == nil or hero.EntName ~= 'PLAYER' then return end
  lever()
end

function m.Init(map)
  carte = map
  appliquer(map, false)
end

function m.Enter(map)
  if map ~= nil then carte = map end
  if not busy and carte ~= nil then appliquer(carte, false) end
end

function m.GameLoad(map)
  m.Init(map)
  m.Enter(map)
end

function m.GameSave(map) end

function m.Exit(map)
  leaving = true
end

m.ZoneGrilleSud_Touch = touche_levee
m.ZoneGrilleNord_Touch = touche_levee

function m.ZoneGrilleLoin_Touch(obj, hero)
  if busy or leaving then return end
  if hero == nil or hero.EntName ~= 'PLAYER' then return end
  baisser()
end

return m
