local M={}
function M.jouer()
 local hero=_DUNGEON.FocusedCharacter
 PrintInfo('[REPRISE 081] ENTREE ETAGE Z='..tostring(require('destiny.z_joueur_081').utilisee())..' PP='..tostring(hero.Skills[0].Element.Charges)..' cristal='..hero.EquippedItem.ID)
end
return M
