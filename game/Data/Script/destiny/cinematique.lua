-- Utilitaires communs de dialogue et de respiration pour les scènes Destiny.
-- Les appels restent sur l'API PMDO afin que le texte conserve ses portraits,
-- émotions et contrôles habituels.
local M = {}

function M.Dire(acteur, emotion, texte, placement)
  if acteur == nil or texte == nil then return end
  UI:ResetSpeaker()
  UI:SetSpeaker(acteur)
  if emotion ~= nil and emotion ~= '' then UI:SetSpeakerEmotion(emotion) end
  UI:WaitShowDialogue(texte)
  UI:ResetSpeaker()
end

function M.Emote(acteur, emote, son)
  if acteur == nil then return end
  if son ~= nil and son ~= '' then pcall(function() SOUND:PlayBattleSE(son) end) end
  GROUND:CharSetEmote(acteur, emote, 1)
end

function M.Respirer(frames)
  GAME:WaitFrames(math.max(0, tonumber(frames) or 0))
end

function M.RegarderGroupe(regards)
  for _, paire in ipairs(regards or {}) do
    local acteur, cible = paire[1], paire[2]
    if acteur ~= nil and cible ~= nil then
      pcall(function() GROUND:CharTurnToCharAnimated(acteur, cible, 4) end)
    end
  end
end

function M.TournerGroupe(tours)
  for _, paire in ipairs(tours or {}) do
    local acteur, direction = paire[1], paire[2]
    if acteur ~= nil and direction ~= nil then
      pcall(function() GROUND:CharAnimateTurnTo(acteur, direction, 4) end)
    end
  end
end

return M
