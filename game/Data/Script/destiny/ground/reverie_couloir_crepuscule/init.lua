require 'origin.common'
-- Couloir de Rêverie — variante crépuscule : scène du portail
-- (cinématique dialoguée) + PNJ interactifs produits depuis la
-- disposition de l'éditeur couloir (construire_couloir.py). La carte
-- d'ambiance est passée à la scène pour la resynchronisation
-- jour/aube/crépuscule/nuit.
local ok, defs = pcall(require, 'destiny.couloir_pnj_data')
if not ok then defs = {} end
return require('destiny.couloir_scene').make(defs, 'reverie_couloir_crepuscule')
