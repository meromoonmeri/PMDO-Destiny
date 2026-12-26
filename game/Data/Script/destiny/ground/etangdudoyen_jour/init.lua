require 'origin.common'
local scene = require 'destiny.etangdudoyen_scene'

local CARTE = 'etangdudoyen_jour'
local AMBIANCE = 'jour'
local etangdudoyen_jour = {}
local state = {sortie_en_cours = false}

local function installer_sortie(map, nom, x, y, largeur, hauteur)
  if map == nil or map:FindObject(nom) then return end
  local sortie = RogueEssence.Ground.GroundObject()
  sortie.EntName = nom
  sortie.Collider = RogueElements.Rect(x, y, largeur, hauteur)
  sortie.Passable = true
  sortie:SetTriggerType(RogueEssence.Ground.GroundEntity.EEntityTriggerTypes.Touch)
  sortie:OnMapInit()
  map:AddObject(sortie)
end

function etangdudoyen_jour.Init(map)
  if map and map.FindObject and map.AddObject and RogueEssence and RogueEssence.Ground and RogueEssence.Ground.GroundObject then installer_sortie(map,'PassageReseau',336, 560, 96, 8) end
  scene.InitCarte(map, AMBIANCE, state)
end

function etangdudoyen_jour.Enter(map)
  scene.EnterCarte(map, CARTE, state)
end

function etangdudoyen_jour.GameLoad(map)
  if map and map.FindObject and map.AddObject and RogueEssence and RogueEssence.Ground and RogueEssence.Ground.GroundObject then installer_sortie(map,'PassageReseau',336, 560, 96, 8) end
  scene.GameLoadCarte(map, AMBIANCE, CARTE, state)
end

function etangdudoyen_jour.Update(map, time)
  scene.UpdateCarte(CARTE, state)
end

function etangdudoyen_jour.PreparerNage(map, personnage, x, y, dir)
  return scene.PreparerNage(map, personnage, x, y, dir)
end

function etangdudoyen_jour.Doyen_Draco_Action(personnage, activator) return scene.DialogueDoyen(personnage, activator) end
function etangdudoyen_jour.Doyen_Melotic_Action(personnage, activator) return scene.DialogueDoyen(personnage, activator) end
function etangdudoyen_jour.Doyen_Lougarok_Action(personnage, activator) return scene.DialogueDoyen(personnage, activator) end
function etangdudoyen_jour.Doyen_Mentali_Action(personnage, activator) return scene.DialogueDoyen(personnage, activator) end

function etangdudoyen_jour.Exit(map) end
function etangdudoyen_jour.GameSave(map) end

function etangdudoyen_jour.PassageReseau_Touch(obj,activator)
 if not scene.SortieAutorisee(state) then return end
 if state.sortie_en_cours or (activator and activator.EntName~='PLAYER') then return end
 state.sortie_en_cours=true
 GAME:FadeOut(false,20)
 GAME:EnterGroundMap('reverie','sentier_boise_reverie','etang')
end
return etangdudoyen_jour
