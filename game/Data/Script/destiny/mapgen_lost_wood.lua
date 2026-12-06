-- Bois Perdus : pack SousBois/Sentiers approuve, base MystifyingForest.
-- Eau et animations canoniques ; lucioles conservees ; ni ruines ni galets.
-- Hautes herbes natives passables : terrain local, vision geree par OnRefresh.

function SINGLE_CHAR_SCRIPT.DestinyLostWoodGrassRefresh(owner, ownerChar, context, args)
  -- Hook de carte (et non du seul terrain) : indispensable aussi EN SORTIE.
  -- Ne pas affecter directement TileSight/CharSight : le moteur recalcule tous
  -- les passifs, y compris les statuts, objets, talents et la case actuelle.
  if context.User ~= nil then
    context.User:RefreshTraits()
    -- UpdateExploration ne se declenche pas automatiquement si SEULE la
    -- vision change. Synchroniser aussi la decouverte, sans effacer la carte.
    local team = context.User.MemberTeam
    if team ~= nil and team.ContainingMap ~= nil then
      team.ContainingMap:UpdateExploration(context.User)
    end
  end
end

local function est_eau(map, x, y)
  if x < 0 or x >= map.Width or y < 0 or y >= map.Height then return false end
  local tile = map:GetTile(RogueElements.Loc(x, y))
  return tile ~= nil and tile.ID == 'water'
end

function FLOOR_GEN_SCRIPT.DestinyLostWoodRiviereEtLucioles(map, args)
  local center = math.ceil(map.Width / 2)
  local shift = map.Rand:Next(-2, 3)
  -- Le cours d'eau reste lisible sans occuper toute la forêt.
  local left = center - 3 + shift
  local right = center + 3 + shift
  local leftOffset, rightOffset = map.Rand:Next(-1, 2), map.Rand:Next(-1, 2)
  local leftCount, rightCount = map.Rand:Next(1, 5), map.Rand:Next(1, 5)

  for y = 0, map.Height - 1 do
    if leftCount <= 0 then
      if leftOffset < 0 then leftOffset = map.Rand:Next(-1, 1)
      elseif leftOffset > 0 then leftOffset = map.Rand:Next(0, 2)
      else leftOffset = map.Rand:Next(-1, 2) end
      leftCount = map.Rand:Next(1, 5)
    end
    if rightCount <= 0 then
      if rightOffset < 0 then rightOffset = map.Rand:Next(-1, 1)
      elseif rightOffset > 0 then rightOffset = map.Rand:Next(0, 2)
      else rightOffset = map.Rand:Next(-1, 2) end
      rightCount = map.Rand:Next(1, 5)
    end
    for x = math.max(1, left + leftOffset), math.min(map.Width - 2, right + rightOffset) do
      local loc = RogueElements.Loc(x, y)
      local tile = map:GetTile(loc)
      -- Les murs seuls deviennent de l'eau : salles,
      -- escaliers, herbes et couloirs restent à leur place.
      if tile ~= nil and tile:TileEquivalent(map.WallTerrain) and tile.Effect.ID == '' then
        map:TrySetTile(loc, RogueEssence.Dungeon.Tile('water'))
      end
    end
    leftCount, rightCount = leftCount - 1, rightCount - 1
  end

  -- Aucun galet decoratif ajoute sur les berges.

  -- Sentiers de terre discrets dans les couloirs du plan natif. Les raccords
  -- sont purement visuels, dessinés sous les personnages et les objets. Les
  -- gues gardent leur aspect et leurs collisions.
  local sentiers = {}
  local function cle(x, y) return y * map.Width + x end
  for hall = 0, map.RoomPlan.HallCount - 1 do
    local rect = map.RoomPlan:GetHall(hall).Draw
    for x = math.max(1, rect.Start.X), math.min(map.Width - 2, rect.Start.X + rect.Size.X - 1) do
      for y = math.max(1, rect.Start.Y), math.min(map.Height - 2, rect.Start.Y + rect.Size.Y - 1) do
        local tile = map:GetTile(RogueElements.Loc(x, y))
        local decor = false
        for i = 0, map.Map.Layers.Count - 1 do
          if not map.Map.Layers[i].Tiles[x][y]:IsEmpty() then decor = true break end
        end
        if tile ~= nil and tile:TileEquivalent(map.RoomTerrain) and tile.Effect.ID == '' and not tile.Data.StableTex and not decor then
          sentiers[cle(x, y)] = true
        end
      end
    end
  end
  map.Map:AddLayer('Sentiers des Bois Perdus')
  local coucheSentier = map.Map.Layers[map.Map.Layers.Count - 1]
  coucheSentier.Layer = RogueEssence.Content.DrawLayer.Bottom
  for y = 1, map.Height - 2 do
    for x = 1, map.Width - 2 do
      if sentiers[cle(x, y)] then
        -- Autotile natif : 47 raccords, diagonales et trois variantes du pack.
        coucheSentier.Tiles[x][y] = RogueEssence.Dungeon.AutoTile('lost_wood_sentiers')
      end
    end
  end

  -- Massifs de hautes herbes hors sentiers. La graine du donjon commande
  -- chaque tirage ; pas d'alea global ni de changement des rencontres.
  local proteges = {}
  for _, liste in ipairs({map.GenEntrances, map.GenExits}) do
    for i = 0, liste.Count - 1 do
      local pos = liste[i].Loc
      for dy = -2, 2 do
        for dx = -2, 2 do
          local x, y = pos.X + dx, pos.Y + dy
          if x >= 0 and x < map.Width and y >= 0 and y < map.Height then
            proteges[cle(x, y)] = true
          end
        end
      end
    end
  end
  local function libre(x, y)
    if x < 1 or x >= map.Width - 1 or y < 1 or y >= map.Height - 1 then return false end
    local loc = RogueElements.Loc(x, y)
    local tile = map:GetTile(loc)
    if proteges[cle(x, y)] or sentiers[cle(x, y)] or map:HasTileEffect(loc) then return false end
    if tile == nil or not tile:TileEquivalent(map.RoomTerrain) or tile.Data.StableTex then return false end
    for i = 0, map.Map.Layers.Count - 1 do
      if not map.Map.Layers[i].Tiles[x][y]:IsEmpty() then return false end
    end
    return true
  end
  -- Grille de graines espacees : ellipses irregulieres, pas un damier.
  for cy = 3, map.Height - 4, 6 do
    for cx = 3, map.Width - 4, 6 do
      if map.Rand:Next(100) < 65 then
        local px, py = cx + map.Rand:Next(-1, 2), cy + map.Rand:Next(-1, 2)
        local rx, ry = map.Rand:Next(2, 4), map.Rand:Next(2, 4)
        for y = py - ry, py + ry do
          for x = px - rx, px + rx do
            local dx, dy = (x - px) / rx, (y - py) / ry
            if dx * dx + dy * dy <= 1 and libre(x, y) then
              if map.Rand:Next(100) < 90 then
                map:TrySetTile(RogueElements.Loc(x, y), RogueEssence.Dungeon.Tile('lost_wood_grass'))
              end
            end
          end
        end
      end
    end
  end

  -- Six poses de l'atelier Treehouse assemblées en une boucle ; leur dessin
  -- est purement décoratif, indépendant du terrain et de la météo.
  local lights = RogueEssence.Ground.AnimLayer('Lucioles')
  lights.Layer = RogueEssence.Content.DrawLayer.Front
  for y = 1, map.Height - 2 do
    for x = 1, map.Width - 2 do
      local loc = RogueElements.Loc(x, y)
      if not map:TileBlocked(loc) and map.Rand:Next(100) < 10 then
        local anim = RogueEssence.Content.ObjAnimData('LostWoodLucioles', map.Rand:Next(7, 13))
        local pos = RogueElements.Loc(x * 24 + map.Rand:Next(-4, 5), y * 24 + map.Rand:Next(-8, 1))
        lights.Anims:Add(RogueEssence.Ground.GroundAnim(anim, pos))
      end
    end
  end
  map.Map.Decorations:Add(lights)
end
