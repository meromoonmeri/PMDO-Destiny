local M={}
function M.jouer()
 local h=_DUNGEON.FocusedCharacter
 PrintInfo('[REPRISE TERA 081] ETAGE actif='..tostring(LTBL(h).Tera080Actif)..' type='..tostring(h.Element1)..' objet='..h.EquippedItem.ID)
end
return M
