-- Séquence de la Source : l'acteur temporaire représente le Pokémon choisi,
-- même lorsqu'il vient de la réserve. Il ne change pas le chef de l'équipe.
local mega = require 'destiny.mega'
local qi = require 'destiny.qi'
local M = {}
local NOM_ACTEUR = 'Destiny080MegaActeur'

function M.evoluer(pokemon, forme)
  -- Ne pas jouer l'effet si le contrôle normal de la Source va refuser.
  if not pokemon or qi.lire(pokemon) < qi.SEUIL_MEGA or pokemon.BaseForm.Skin ~= 'normal' then
    return mega.evoluer(pokemon, forme)
  end
  local disponible = false
  for _, option in ipairs(mega.choix(pokemon)) do
    if option.forme == forme then disponible = true; break end
  end
  if not disponible then return mega.evoluer(pokemon, forme) end
  local joueur = CH('PLAYER')
  if not joueur then return mega.evoluer(pokemon, forme) end
  local carte = _ZONE.CurrentGround
  local position = joueur.MapLoc
  local direction = joueur.CharDir
  local visible = joueur.EntEnabled
  local acteur, tente, ok, raison = nil, false, false, nil
  local succes, erreur = xpcall(function()
    acteur = GROUND:CreateCharacterFromCharData(NOM_ACTEUR, pokemon, position.X, position.Y, direction)
    assert(acteur, 'Acteur Méga temporaire indisponible')
    acteur.CollisionDisabled = true
    AI:DisableCharacterAI(acteur)
    joueur.EntEnabled = false
    local c = RogueEssence.Content
    local effet = c.SingleEmitter()
    effet.Layer = c.DrawLayer.Front
    effet.Anim = c.StaticAnim(c.AnimData('Destiny080_Mega_Eclipse', 2, 0, 143), 1, 288)
    GROUND:PlayVFX(effet, position.X, position.Y - 8, direction)
    SOUND:PlayBattleSE('Destiny080_Mega_Evolution')
    GAME:WaitFrames(124)
    tente = true
    ok, raison = mega.evoluer(pokemon, forme)
    if ok then GAME:WaitFrames(164) end
  end, function(e) return tostring(e) end)
  -- Même en cas d'erreur Lua, ne laisser ni chef invisible ni acteur en double.
  if acteur then
    local object = luanet.import_type('System.Object')
    if object.ReferenceEquals(carte, _ZONE.CurrentGround) then GROUND:RemoveCharacter(NOM_ACTEUR) end
  end
  joueur.EntEnabled = visible
  if not succes then
    PrintInfo('[MEGA 080] Séquence interrompue : '..tostring(erreur))
    -- N'appeler Promote qu'une seule fois : une erreur après promotion ne doit
    -- jamais déclencher une seconde transformation.
    if not tente then return mega.evoluer(pokemon, forme) end
    if not ok then return false, 'La Mégaévolution a été interrompue.' end
  end
  return ok, raison
end
return M
