require 'origin.common'
local equipe_scene=require 'destiny.equipe_scene'
local creux_verdoyant_entree={}
local sortie_en_cours=false
local function position_partenaire(map, hx, hy)
  local candidats = {{0, 24}, {-24, 0}, {24, 0}, {0, -24}}
  for _, d in ipairs(candidats) do
    local px, py = hx + d[1], hy + d[2]
    local libre = true
    if map ~= nil and map.GetObstacle ~= nil then
      for cx = math.floor(px / 8), math.floor((px + 15) / 8) do
        for cy = math.floor(py / 8), math.floor((py + 15) / 8) do
          if map:GetObstacle(cx, cy) ~= 0 then libre = false end
        end
      end
    end
    if libre then return px, py end
  end
  return hx, hy
end

function creux_verdoyant_entree.Init(map)
  sortie_en_cours = false
  if map ~= nil then
    map.EdgeView = RogueEssence.Dungeon.BaseMap.ScrollEdge.Clamp
  end
  local hero = CH('PLAYER')
  if hero ~= nil and GAME ~= nil and GAME.GetPlayerPartyCount ~= nil and GAME:GetPlayerPartyCount() > 1 then
    local px, py = position_partenaire(map, hero.Position.X, hero.Position.Y)
    local partner = equipe_scene.Partenaire(px, py, hero.Direction)
    equipe_scene.Suivre(partner, hero)
  end
end

function creux_verdoyant_entree.Enter(map)
  sortie_en_cours = false
  
  GAME:FadeIn(20)
  SOUND:PlayBGM('Treeshroud Forest.ogg', true)
end

function creux_verdoyant_entree.GameLoad(map)
  creux_verdoyant_entree.Init(map)
  
  GAME:FadeIn(20)
  SOUND:PlayBGM('Treeshroud Forest.ogg', true)
end

function creux_verdoyant_entree.Exit(map)
  
end

function creux_verdoyant_entree.GameSave(map) end
function creux_verdoyant_entree.Update(map, time) end

function creux_verdoyant_entree.Depart_Touch(obj,activator)
 if sortie_en_cours or (activator and activator.EntName~='PLAYER') then return end
 sortie_en_cours=true
 UI:ResetSpeaker()
 UI:ChoiceMenuYesNo("Explorer le Creux Verdoyant ?",true)
 UI:WaitForChoice()
 if not UI:ChoiceResult() then sortie_en_cours=false return end
 SOUND:FadeOutBGM(20)
 GAME:FadeOut(false,20)
 GAME:EnterDungeon('creux_verdoyant',0,0,0,RogueEssence.Data.GameProgress.DungeonStakes.Risk,true,false)
end
function creux_verdoyant_entree.Retour_Touch(obj,activator)
 if sortie_en_cours or (activator and activator.EntName~='PLAYER') then return end
 sortie_en_cours=true
 UI:ResetSpeaker()
 UI:ChoiceMenuYesNo("Retourner en ville ?",true)
 UI:WaitForChoice()
 if not UI:ChoiceResult() then sortie_en_cours=false return end
 SOUND:FadeOutBGM(20)
 GAME:FadeOut(false,20)
 GAME:EnterZone('town02_waterfallvillage',-1,0,0)
end
return creux_verdoyant_entree
