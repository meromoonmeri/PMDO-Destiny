-- Compatibilite : l'interface generique des tableaux vit desormais dans
-- interface_tableau.lua (parametree par tableau). Ce fichier reste pour
-- tout ancien require ; l'argument missions est ignore.
local interface = require 'destiny.interface_tableau'
local shim = {}

function shim.Ouvrir(missions)
  interface.Ouvrir('marche_noir')
end

return shim
