-- Trajets à pied qui contournent le décor et les personnages immobiles.
-- Nécessaire en cinématique : CutsceneMode coupe les collisions du moteur.
local chemin = {}
local PAS, T = 8, 16

local function libre(map, blocs, x, y)
  if x < 0 or y < 0 or x + T > map.Width * PAS or y + T > map.Height * PAS then return false end
  for gx = math.floor(x / PAS), math.floor((x + T - 1) / PAS) do
    for gy = math.floor(y / PAS), math.floor((y + T - 1) / PAS) do
      if map:GetObstacle(gx, gy) ~= 0 then return false end
    end
  end
  for _, b in ipairs(blocs) do
    if x < b[1] + T and x + T > b[1] and y < b[2] + T and y + T > b[2] then return false end
  end
  return true
end

local function visible(map, blocs, a, b)
  -- Un pas par pixel, arrondi des deux côtés : aucun coin n'est rogné.
  local n = math.max(1, math.ceil(math.max(math.abs(b[1] - a[1]), math.abs(b[2] - a[2]))))
  for i = 0, n do
    local x = a[1] + (b[1] - a[1]) * i / n
    local y = a[2] + (b[2] - a[2]) * i / n
    if not (libre(map, blocs, math.floor(x), math.floor(y))
      and libre(map, blocs, math.ceil(x), math.ceil(y))
      and libre(map, blocs, math.floor(x), math.ceil(y))
      and libre(map, blocs, math.ceil(x), math.floor(y))) then return false end
  end
  return true
end

local VOISINS = {{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}}

-- Renvoie une liste de points {x, y} (départ exclu), ou nil si aucun trajet.
function chemin.Trouver(map, blocs, depart, but)
  local function cle(x, y) return x * 10000 + y end
  local sx, sy = math.floor(depart[1] / PAS + 0.5) * PAS, math.floor(depart[2] / PAS + 0.5) * PAS
  local bx, by = math.floor(but[1] / PAS + 0.5) * PAS, math.floor(but[2] / PAS + 0.5) * PAS
  local ouverts = {{sx, sy, 0, 0}}
  local cout, parent, fait = {[cle(sx, sy)] = 0}, {}, {}
  while #ouverts > 0 do
    local m = 1
    for i = 2, #ouverts do if ouverts[i][4] < ouverts[m][4] then m = i end end
    local c = table.remove(ouverts, m)
    local x, y, k = c[1], c[2], cle(c[1], c[2])
    if x == bx and y == by then
      local brut = {{x, y}}
      while parent[k] do
        local p = parent[k]
        table.insert(brut, 1, p)
        k = cle(p[1], p[2])
      end
      brut[1] = {depart[1], depart[2]}
      local points, i = {}, 1
      while i < #brut do
        local j = #brut
        while j > i + 1 and not visible(map, blocs, brut[i], brut[j]) do j = j - 1 end
        points[#points + 1] = brut[j]
        i = j
      end
      return points
    end
    if not fait[k] then
      fait[k] = true
      for _, v in ipairs(VOISINS) do
        local nx, ny = x + v[1] * PAS, y + v[2] * PAS
        local diag = v[1] ~= 0 and v[2] ~= 0
        if libre(map, blocs, nx, ny)
          and (not diag or (libre(map, blocs, nx, y) and libre(map, blocs, x, ny))) then
          local nk = cle(nx, ny)
          local g = cout[k] + (diag and 1.414 or 1)
          if not cout[nk] or g < cout[nk] then
            cout[nk] = g
            parent[nk] = {x, y}
            local dx, dy = math.abs(nx - bx) / PAS, math.abs(ny - by) / PAS
            ouverts[#ouverts + 1] = {nx, ny, g, g + math.max(dx, dy) + 0.414 * math.min(dx, dy)}
          end
        end
      end
    end
  end
  return nil
end

function chemin.Marcher(acteur, but, blocs, vitesse)
  if acteur == nil then return end
  local points = chemin.Trouver(_ZONE.CurrentGround, blocs,
    {acteur.Position.X, acteur.Position.Y}, but)
  if points == nil then
    print('[Destiny] aucun trajet libre vers ' .. but[1] .. ',' .. but[2])
    return
  end
  for _, p in ipairs(points) do
    GROUND:MoveToPosition(acteur, p[1], p[2], false, vitesse or 1)
  end
end

return chemin
