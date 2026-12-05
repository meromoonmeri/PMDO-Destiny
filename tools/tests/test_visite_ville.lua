-- Point d'entrée de compatibilité pour les contrôles de visite et de services.
-- L'ancien scénario fixait deux cadrages et un catalogue qui ne correspondent
-- plus à la ville actuelle. Les contrats actuels sont exercés par les deux
-- fixtures spécialisées, sans modifier le code ni les dialogues du jeu.
local racine = arg[1] or '.'
local paquet = package
local paires, afficher, charger = pairs, print, dofile
local function copie(t)
  local r = {}
  for k, v in paires(t) do r[k] = v end
  return r
end
local function restaurer(t, source)
  for k in paires(t) do t[k] = nil end
  for k, v in paires(source) do t[k] = v end
end
local globaux = copie(_G)
local modules = copie(paquet.loaded)
local preparations = copie(paquet.preload)
for _, fichier in ipairs({'test_visite_marchands.lua', 'test_boutiques_kecleon.lua'}) do
  restaurer(_G, globaux)
  restaurer(paquet.loaded, modules)
  restaurer(paquet.preload, preparations)
  charger(racine .. '/tools/tests/' .. fichier)
end
restaurer(_G, globaux)
restaurer(paquet.loaded, modules)
restaurer(paquet.preload, preparations)
afficher('PASS compatibilité visite : mise en scène et reprise actuelles, deux comptoirs, achats et ventes, argent et capacité du sac.')
