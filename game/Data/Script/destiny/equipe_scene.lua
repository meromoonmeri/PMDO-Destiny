-- Outils légers pour matérialiser et remettre en suivi le partenaire PMDO.
-- Les scènes qui ont besoin d'une mise en scène précise peuvent le déplacer
-- après l'avoir créé ; sinon l'IA standard reprend son comportement de groupe.
local M = {}

function M.Partenaire(x, y, direction)
  local existant = CH('Teammate1') or CH('Partner')
  if existant ~= nil then return existant end
  if GAME:GetPlayerPartyCount() < 2 then return nil end
  local membre = GAME:GetPlayerPartyMember(1)
  if membre == nil then return nil end
  local partenaire
  local ok = pcall(function()
    GROUND:SpawnerSetSpawn('Teammate1', membre)
    partenaire = GROUND:SpawnerDoSpawn('Teammate1')
  end)
  if not ok or partenaire == nil then return nil end
  if x ~= nil and y ~= nil then
    pcall(function() GROUND:TeleportTo(partenaire, x, y, direction or Direction.Down) end)
  end
  if direction ~= nil then pcall(function() GROUND:EntTurn(partenaire, direction) end) end
  return partenaire
end

function M.Suivre(partenaire, heros)
  if partenaire == nil then return end
  -- Les spawns Teammate1 sont rattachés à l'IA de suivi du groupe.
  pcall(function() AI:EnableCharacterAI(partenaire) end)
  if heros ~= nil then
    pcall(function() GROUND:CharTurnToChar(partenaire, heros) end)
  end
end

function M.Membre(nom)
  if nom == 'Hero' or nom == 'PLAYER' then return GAME:GetPlayerPartyMember(0) end
  if nom == 'Partner' or nom == 'Teammate1' then
    if GAME:GetPlayerPartyCount() > 1 then return GAME:GetPlayerPartyMember(1) end
  end
  return nil
end

return M
