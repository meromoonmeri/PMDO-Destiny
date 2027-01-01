-- Interface des tableaux de missions, sur le modele de l'affichage
-- la guilde de référence (la référence externe, Data/Script/mission_gen.lua) : BoardMenu
-- (liste) et JobMenu ("Resume de la mission"), menus natifs PMDO
-- ScriptableMenu + MenuCursor, textes MenuText avec balises couleur
-- [color=...], glyphes STRINGS (\uE10E lettre fermee = disponible, \uE10F lettre ouverte = prise,
-- \uE10A coche, \uE024 piece PokeDollars), noms colores du moteur
-- (GetColoredName), positions identiques a la guilde de référence.
-- Aucune modification de l'UI du moteur : tout passe par son API menu.
local interface = {}
local core = require 'destiny.missions_quotidiennes'

local DIFF_COL = {
  E = '[color=#F8F8F8]', D = '[color=#F8C8C8]', C = '[color=#40F840]',
  B = '[color=#F8C060]', A = '[color=#00F8F8]', S = '[color=#F80000]',
}
local STAIR = {lost_wood = 'B', grotte_cascade = 'B'}
local TITRE_FENETRE = {
  reverie = 'Tableau de la guilde', marche_noir = 'Tableau des primes',
  primes_guilde = 'Tableau des primes',
}

local function els(menu)
  return menu.MenuElements or menu.Elements
end
local function texte(menu, valeur, x, y)
  els(menu):Add(RogueEssence.Menu.MenuText(valeur, RogueElements.Loc(x, y)))
end
local function separer(menu, y)
  els(menu):Add(RogueEssence.Menu.MenuDivider(
    RogueElements.Loc(8, y), menu.Bounds.Width - 16))
end

local function nom_espece(id, repli)
  local ok, v = pcall(function() return _DATA:GetMonster(id):GetColoredName() end)
  if ok and v ~= nil then return tostring(v) end
  return repli or tostring(id)
end
local function nom_objet(id, repli)
  local ok, v = pcall(function() return _DATA:GetItem(id):GetDisplayName() end)
  if ok and v ~= nil then return tostring(v) end
  return repli or tostring(id)
end
local function nom_zone(m)
  local ok, v = pcall(function()
    return _DATA.DataIndices[RogueEssence.Data.DataManager.DataType.Zone]
      :Get(m.Donjon):GetColoredName()
  end)
  if ok and v ~= nil then return tostring(v) end
  return m.NomDonjon or 'Donjon'
end
local function cyan(txt)
  return '[color=#00FFFF]' .. txt .. '[color]'
end

local function objectif_de(m)
  local t = m.Type
  if t == 'sauvetage' then
    return 'Secourir ' .. nom_espece(m.Cible, m.NomCible) .. '.'
  elseif t == 'capture' then
    return 'Capturer ' .. nom_espece(m.Cible, m.NomCible) .. '.'
  elseif t == 'arrestation' then
    return 'Arrêter ' .. nom_espece(m.Cible, m.NomCible) .. '.'
  elseif t == 'prime' or t == 'prime_noire' then
    return 'Arrêter ' .. nom_espece(m.Cible, m.NomCible) .. '.'
  elseif t == 'exploration' then
    return 'Explorer avec ' .. cyan(m.Client or '?') .. '.'
  elseif t == 'livraison' then
    return 'Livrer ' .. nom_objet(m.Cible, m.NomCible) ..
      ' à ' .. cyan(m.Client or '?') .. '.'
  elseif t == 'vol' then
    return 'Rapporter ' .. nom_objet(m.Cible, m.NomCible) .. '.'
  elseif t == 'speciale' then
    return 'Secourir ' .. nom_espece(m.Cible, m.NomCible) ..
      ' + ' .. nom_objet(m.Cible2, m.NomCible2) .. '.'
  elseif t == 'contrat' then
    return nom_espece(m.Cible, m.NomCible) ..
      ' + ' .. nom_objet(m.Cible2, m.NomCible2) .. '.'
  end
  return m.Titre or 'Mission'
end

local function lieu_de(m)
  local lieu = nom_zone(m)
  if m.Etage then
    lieu = lieu .. ' ' .. (STAIR[m.Donjon] or '') ..
      '[color=#00FFFF]' .. tostring(m.Etage) .. '[color]F'
  end
  return lieu
end

local function sans_couleurs(txt)
  return (string.gsub(tostring(txt), '%b[]', ''))
end

function interface.Ouvrir(board_id)
  local tab = core.TABLEAUX[board_id]
  local board, fiche, curseur = nil, nil, nil
  local current = 0
  local board_ouvert = true

  local function entrees()
    core.Verifier(board_id)
    local active = core.Active(board_id)
    local jour = core.Jour()
    local liste = {}
    if active ~= nil and active.Jour ~= jour then
      liste[#liste + 1] = {info = active, pris = true, slot = active.Slot or 0}
    end
    local offres = core.Offres(board_id)
    for slot = 0, 2 do
      local pris = active ~= nil and active.Jour == jour and active.Slot == slot
      liste[#liste + 1] = {
        info = pris and active or offres[slot + 1],
        pris = pris == true, slot = slot,
      }
    end
    return liste, active
  end

  local function cyan_rouge(txt)
    return '[color=#FF0000]' .. sans_couleurs(txt) .. '[color]'
  end

  local function dessiner()
    if not board_ouvert then return end
    els(board):Clear()
    separer(board, 20)
    texte(board, TITRE_FENETRE[board_id] or tab.titre, 16, 8)
    local liste, active = entrees()
    texte(board, '(1/1)', 221, 8)
    separer(board, 152)
    texte(board, 'Acceptées : ' .. (active ~= nil and '1' or '0') .. '/1', 96, 156)
    if current > #liste - 1 then current = math.max(0, #liste - 1) end
    if curseur ~= nil then
      curseur.Loc = RogueElements.Loc(9, 27 + 28 * current)
      els(board):Add(curseur)
    end
    for i, e in ipairs(liste) do
      local k = i - 1
      local m = e.info
      local icon
      if e.pris then
        -- Mission prise : lettre ouverte ; terminee : coche.
        icon = m.Etat == 'reussie' and STRINGS:Format("\\uE10A")
          or STRINGS:Format("\\uE10F")
      else
        -- Disponible : lettre fermee. Le papier \uE110 est reserve aux
        -- news/gazettes/tracts, jamais aux missions.
        icon = STRINGS:Format("\\uE10E")
      end
      local titre = core.TitreCourt(m)
      local lieu = lieu_de(m)
      local diff = (DIFF_COL[m.Difficulte] or '') .. (m.Difficulte or 'E') .. '[color]'
      if e.pris then
        titre = cyan_rouge(titre)
        lieu = cyan_rouge(lieu)
        diff = cyan_rouge(sans_couleurs(diff))
      end
      texte(board, icon, 21, 26 + 28 * k)
      texte(board, titre, 33, 26 + 28 * k)
      texte(board, lieu, 33, 38 + 28 * k)
      texte(board, diff, 223, 38 + 28 * k)
    end
  end


  local ouvrir_fiche
  local function fermer_fiche()
    _MENU:RemoveMenu()
    fiche = nil
    dessiner()
  end

  ouvrir_fiche = function(entree)
    local m = entree.info
    local points = tab.points and (m.Points or 0) or 0
    local recompense
    if tab.monnaie == 'bt' then
      recompense = cyan(tostring(m.BT or 0)) .. ' Black Tickets'
      if m.Type == 'contrat' then recompense = recompense .. ' (annoncés)' end
    else
      recompense = cyan(tostring(m.Poke or 0)) ..
        STRINGS:Format("\\uE024")
      if m.ItemBonus then recompense = recompense .. ' + ?' end
    end
    local flavor = table.concat(core.Resume(m), '\n')
    fiche = RogueEssence.Menu.ScriptableMenu(32, 32, 256, 176, function(input)
      local ok, err = pcall(function()
        if input:JustPressed(RogueEssence.FrameInput.InputType.Cancel)
          or input:JustPressed(RogueEssence.FrameInput.InputType.Menu) then
          _GAME:SE('Menu/Cancel'); fermer_fiche()
        elseif input:JustPressed(RogueEssence.FrameInput.InputType.Confirm) then
          _GAME:SE('Menu/Confirm')
          if not entree.pris then
            core.Accepter(board_id, entree.slot)
            fermer_fiche()
          elseif m.Etat == 'reussie' then
            if tab.remise == 'guilde' then
              -- Remise officielle : au comptoir de la guilde (cinematique
              -- client + sauve), jamais payee ici en un clic.
              core.demande_remise = board_id
              _MENU:RemoveMenu() -- fiche
              fiche = nil
              board_ouvert = false
              _MENU:RemoveMenu() -- panneau
              return
            end
            local reclame = core.Reclamer(board_id)
            _MENU:RemoveMenu() -- ferme la fiche
            fiche = nil
            if reclame then
              board_ouvert = false
              _MENU:RemoveMenu() -- ferme le panneau : la facade joue les dialogues
            else
              dessiner()
            end
          else
            _GAME:SE('Menu/Cancel'); fermer_fiche()
          end
        end
      end)
      if not ok then print('[Destiny] fiche tableau : ' .. tostring(err)) end
    end)
    separer(fiche, 20)
    texte(fiche, 'Résumé de la mission', 16, 8)
    separer(fiche, 152)
    local _, active = entrees()
    texte(fiche, 'Acceptées : ' .. (active ~= nil and '1' or '0') .. '/1', 96, 156)
    texte(fiche, flavor, 16, 24)
    texte(fiche, 'Client :', 16, 54)
    texte(fiche, 'Objectif :', 16, 68)
    texte(fiche, 'Lieu :', 16, 82)
    texte(fiche, 'Difficulté :', 16, 96)
    texte(fiche, 'Récompense :', 16, 110)
    texte(fiche, cyan(m.Client or '?'), 88, 54)
    texte(fiche, objectif_de(m), 88, 68)
    texte(fiche, lieu_de(m), 88, 82)
    texte(fiche, (DIFF_COL[m.Difficulte] or '') .. (m.Difficulte or 'E') ..
      '[color]   (' .. tostring(points) .. ')', 88, 96)
    texte(fiche, recompense, 88, 110)
    _MENU:AddMenu(fiche, false)
  end

  local function dir_appuye(input, dirs)
    local ok, r = pcall(function()
      return RogueEssence.Menu.InteractableMenu.IsInputting(
        input, LUA_ENGINE:MakeLuaArray(Dir8, dirs))
    end)
    return ok and r == true
  end

  board = RogueEssence.Menu.ScriptableMenu(32, 32, 256, 176, function(input)
    local ok, err = pcall(function()
      if input:JustPressed(RogueEssence.FrameInput.InputType.Confirm) then
        _GAME:SE('Menu/Confirm')
        local liste = entrees()
        local e = liste[current + 1]
        if e ~= nil then ouvrir_fiche(e) end
      elseif input:JustPressed(RogueEssence.FrameInput.InputType.Cancel)
        or input:JustPressed(RogueEssence.FrameInput.InputType.Menu) then
        _GAME:SE('Menu/Cancel')
        board_ouvert = false
        _MENU:RemoveMenu()
      else
        local liste = entrees()
        local bouge = false
        if dir_appuye(input, {Dir8.Down, Dir8.DownLeft, Dir8.DownRight}) then
          local suivant = (current + 1) % 4
          if suivant < #liste then current = suivant; bouge = true end
        elseif dir_appuye(input, {Dir8.Up, Dir8.UpLeft, Dir8.UpRight}) then
          local precedent = (current - 1) % 4
          if precedent < #liste then current = precedent; bouge = true end
        end
        if bouge then
          _GAME:SE('Menu/Select')
          pcall(function() curseur:ResetTimeOffset() end)
          curseur.Loc = RogueElements.Loc(9, 27 + 28 * current)
        end
      end
    end)
    if not ok then print('[Destiny] tableau : ' .. tostring(err)) end
  end)
  pcall(function() curseur = RogueEssence.Menu.MenuCursor(board) end)
  dessiner()
  UI:SetCustomMenu(board)
  UI:WaitForChoice()
end

return interface
