-- Service Destiny : journalise l'etage le plus profond atteint dans
-- chaque donjon (preuve des missions d'exploration des tableaux).
-- Best-effort entierement protege : si les API de service ou de donjon
-- ne sont pas presentes, le service reste muet et les missions
-- d'exploration retombent sur leur preuve secondaire (compteur de combat).
pcall(function()
  local ok_base, BaseService = pcall(require, 'services.baseservice')
  if not ok_base or BaseService == nil then
    ok_base, BaseService = pcall(require, 'origin.services.baseservice')
  end
  if not ok_base or BaseService == nil then return end

  local MissionsService = Class('DestinyMissionsService', BaseService)

  function MissionsService:initialize()
    BaseService.initialize(self)
  end

  function MissionsService:OnInit()
    SV.Destiny = SV.Destiny or {}
    if type(SV.Destiny.EtagesMax) ~= 'table' then SV.Destiny.EtagesMax = {} end
  end

  function MissionsService:OnDeinit()
  end

  local function noter_etage()
    pcall(function()
      local zone, etage = nil, nil
      pcall(function() zone = DUNGEON:DungeonAssetName() end)
      pcall(function() etage = DUNGEON:DungeonCurrentFloor() end)
      if zone == nil or etage == nil then return end
      SV.Destiny = SV.Destiny or {}
      if type(SV.Destiny.EtagesMax) ~= 'table' then SV.Destiny.EtagesMax = {} end
      local actuel = tonumber(SV.Destiny.EtagesMax[zone]) or 0
      if etage > actuel then SV.Destiny.EtagesMax[zone] = etage end
    end)
  end

  function MissionsService:Subscribe(med)
    med:Subscribe('DestinyMissionsService', EngineServiceEvents.Init,
      function() self.OnInit(self) end)
    med:Subscribe('DestinyMissionsService', EngineServiceEvents.Deinit,
      function() self.OnDeinit(self) end)
    med:Subscribe('DestinyMissionsService', EngineServiceEvents.DungeonMapInit,
      function() noter_etage() end)
  end

  function MissionsService:UnSubscribe(med)
  end

  SCRIPT:AddService('DestinyMissionsService', MissionsService:new())
end)

return true
