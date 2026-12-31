-- Interface generique des tableaux de missions (Reverie officiel et
-- Marche Noir) : panneau listant les 3 offres du jour + fiche detaillee.
-- Structure reprise de l'ancien interface_tableau_marche_noir.lua
-- (panneau + fiche, Confirmer accepte / reclame, Annuler retourne).
local interface = {}
local core = require 'destiny.missions_quotidiennes'

local IT = nil
pcall(function() IT = RogueEssence.FrameInput.InputType end)

local function presse(input, nom)
  if IT == nil then return false end
  local t = IT[nom]
  if t == nil then return false end
  local ok, r = pcall(function() return input:JustPressed(t) end)
  return ok and r == true
end

local function son(nom)
  pcall(function() _GAME:SE(nom) end)
end

function interface.Ouvrir(board_id)
  local tab = core.TABLEAUX[board_id]
  local curseur = 0
  local board, fiche = nil, nil

  local function texte(menu, valeur, x, y)
    menu.Elements:Add(RogueEssence.Menu.MenuText(valeur, RogueElements.Loc(x, y)))
  end
  local function separer(menu, y)
    menu.Elements:Add(RogueEssence.Menu.MenuDivider(RogueElements.Loc(8, y), 240))
  end

  local function actives()
    core.Verifier(board_id)
    return core.Active(board_id)
  end

  local function dessiner()
    board.Elements:Clear()
    texte(board, tab.titre, 16, 8)
    separer(board, 20)
    if tab.points then
      local rang = core.Rang()
      local suivant = core.ProchainRang()
      texte(board, 'Badge : ' .. rang.nom .. '  Points : ' .. tostring(core.Points()), 16, 26)
      if suivant then
        texte(board, 'Prochain rang : ' .. suivant.nom .. ' (' ..
          tostring(suivant.seuil) .. ' pts)', 16, 40)
      else
        texte(board, 'Rang maximum atteint.', 16, 40)
      end
      separer(board, 54)
    end
    local offres = core.Offres(board_id)
    local active = actives()
    local y = tab.points and 62 or 30
    for slot = 0, 2 do
      local o = offres[slot + 1]
      local ligne
      local marqueur = (curseur == slot) and '>' or ' '
      if active ~= nil and active.Slot == slot then
        ligne = active.Titre .. ' [' .. active.Difficulte .. '] — ' ..
          (active.Etat == 'reussie' and 'reussie !' or 'en cours')
      elseif active ~= nil then
        ligne = o.Titre .. ' [' .. o.Difficulte .. '] (mission en cours)'
      else
        ligne = o.Titre .. ' [' .. o.Difficulte .. ']'
      end
      texte(board, marqueur .. ' ' .. ligne, 16, y)
      y = y + 14
    end
    texte(board, 'Jour ' .. tostring(core.Jour() + 1) ..
      ' — nouvelles offres demain. Haut/Bas : choisir.', 16, y + 4)
    separer(board, 148)
    texte(board, 'Missions acceptees : ' .. (active ~= nil and '1/1' or '0/1'), 16, 156)
  end

  local function fermer_fiche()
    _MENU:RemoveMenu()
    fiche = nil
    dessiner()
  end

  local function ouvrir_fiche()
    local slot = curseur
    local active = actives()
    local info, e
    if active ~= nil and active.Slot == slot then
      info = active
      e = active.Etat == 'reussie' and 'reussie' or 'en_cours'
    else
      info = core.Offres(board_id)[slot + 1]
      e = active ~= nil and 'occupee' or 'disponible'
    end
    local titre, objectif, preuve = core.Lignes(info)
    fiche = RogueEssence.Menu.ScriptableMenu('DESTINY_TABLEAU_' .. board_id:upper() .. '_FICHE',
      32, 32, 256, 176, function(input)
      pcall(function()
        if presse(input, 'Cancel') or presse(input, 'Menu') then
          son('Menu/Cancel'); fermer_fiche()
        elseif presse(input, 'Confirm') then
          son('Menu/Confirm')
          if e == 'disponible' then
            core.Accepter(board_id, slot)
            fermer_fiche()
          elseif e == 'reussie' then
            local ok = core.Reclamer(board_id)
            fermer_fiche()
            if ok then _MENU:RemoveMenu() end -- ferme le panneau : le module joue les dialogues
          else
            fermer_fiche()
          end
        end
      end)
    end)
    texte(fiche, titre, 16, 8)
    separer(fiche, 20)
    texte(fiche, objectif, 16, 34)
    texte(fiche, preuve, 16, 52)
    local y = 70
    if info.NomDonjon and info.Type ~= 'capture' and info.Type ~= 'vol' then
      texte(fiche, 'Donjon : ' .. info.NomDonjon, 16, y); y = y + 16
    end
    if info.Client then
      texte(fiche, 'Client : ' .. info.Client, 16, y); y = y + 16
    end
    local diff = 'Difficulte : ' .. (info.Difficulte or 'E')
    if tab.points and (info.Points or 0) > 0 then
      diff = diff .. ' (+' .. tostring(info.Points) .. ' pts)'
    end
    texte(fiche, diff, 16, y); y = y + 16
    if tab.monnaie == 'bt' then
      local annonce = info.Type == 'contrat' and 'Recompense annoncee : ' or 'Recompense : '
      texte(fiche, annonce .. tostring(info.BT or 0) .. ' Black Tickets', 16, y)
    else
      texte(fiche, 'Recompense : ' .. tostring(info.Poke or 0) .. ' PokeDollars', 16, y)
      y = y + 16
      if info.ItemBonus then
        texte(fiche, 'Bonus : ' .. tostring(info.ItemBonus.nom), 16, y)
      end
    end
    y = y + 24
    texte(fiche, 'Statut : ' .. e, 16, y)
    separer(fiche, 130)
    local aide = 'Confirmer : retour'
    if e == 'disponible' then aide = 'Confirmer : accepter'
    elseif e == 'reussie' then aide = 'Confirmer : recompense' end
    texte(fiche, aide, 16, 140)
    texte(fiche, 'Annuler : retour', 16, 156)
    _MENU:AddMenu(fiche, false)
  end

  board = RogueEssence.Menu.ScriptableMenu('DESTINY_TABLEAU_' .. board_id:upper(),
    32, 32, 256, 176, function(input)
    pcall(function()
      if presse(input, 'Confirm') then
        son('Menu/Confirm'); ouvrir_fiche()
      elseif presse(input, 'Cancel') or presse(input, 'Menu') then
        son('Menu/Cancel'); _MENU:RemoveMenu()
      elseif presse(input, 'Up') then
        son('Menu/Cursor')
        curseur = (curseur + 2) % 3; dessiner()
      elseif presse(input, 'Down') then
        son('Menu/Cursor')
        curseur = (curseur + 1) % 3; dessiner()
      end
    end)
  end)
  dessiner()
  UI:SetCustomMenu(board)
  UI:WaitForChoice()
end

return interface
