require 'origin.common'
-- Couloir de Rêverie : scène du portail (cinématique dialoguée) + PNJ
-- interactifs produits depuis la disposition de l'éditeur couloir.
-- Les définitions PNJ (positions, directions, textes) sont réproduites à
-- chaque cuisson par construire_couloir.py ; en leur absence, la scène
-- démarre sans PNJ (cinématique du portail seule). Voir le guide :
-- docs/GUIDE_CUTSCENE_COULOIR.md
local ok, defs = pcall(require, 'destiny.couloir_pnj_data')
if not ok then defs = {} end
return require('destiny.couloir_scene').make(defs)
