require 'origin.common'
-- Couloir de Rêverie : scène du portail (cinématique dialoguée) + PNJ
-- interactifs produits depuis la disposition de l'éditeur couloir.
-- Les définitions PNJ (positions, directions, textes) sont réproduites à
-- chaque cuisson par construire_couloir.py ; en leur absence, la scène
-- démarre sans PNJ (cinématique du portail seule). Voir le guide :
-- docs/GUIDE_CUTSCENE_COULOIR.md
local ok, defs = pcall(require, 'destiny.couloir_pnj_data')
if not ok then defs = {} end
-- Variante par défaut (jour) ; chaque ground d'ambiance a son init.lua
-- qui passe son propre stem pour la resynchronisation météo.
return require('destiny.couloir_scene').make(defs, 'reverie_couloir_jour')
