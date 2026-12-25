require 'origin.common'
local recrutement = require 'destiny.recrutement'


local creux_verdoyant = {}

function creux_verdoyant.Init(zone)
  DEBUG.EnableDbgCoro()
  recrutement.synchroniser()
end

function creux_verdoyant.Rescued(zone, name, mail)
  COMMON.Rescued(zone, name, mail)
end

function creux_verdoyant.EnterSegment(zone, rescuing, segmentID, mapID)
  if rescuing ~= true then
    COMMON.BeginDungeon(zone.ID, segmentID, mapID)
  end
end

function creux_verdoyant.ExitSegment(zone, result, rescue, segmentID, mapID)
  DEBUG.EnableDbgCoro()
  local exited = COMMON.ExitDungeonMissionCheck(result, rescue, zone.ID, segmentID)
  if exited == true then
    return
  end
  GAME:SetRescueAllowed(false)
  local R = RogueEssence.Data.GameProgress.ResultType
  if result == R.Cleared and segmentID == 0 then
    GAME:EnterZone('creux_verdoyant', -1, 1, 0)
    return
  end
  COMMON.EndDungeonDay(result,'creux_verdoyant',-1,0,0)
end
return creux_verdoyant
