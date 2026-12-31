-- Presentation du tableau du Marche Noir ; donnees et etat propres a
-- missions_marche_noir. Meme structure que l'interface des
-- tableaux de Reverie (interface_tableau_reverie.lua) : panneau + fiche,
-- Confirmer accepte / reclame, Annuler retourne au panneau.
local interface = {}

function interface.Ouvrir(missions)
  local board, fiche = nil, nil
  local function infos()
    local m = missions.Actuelle()
    if m ~= nil then return m end
    return missions.OffreDuJour()
  end
  local function etat()
    local m = missions.Actuelle()
    if m ~= nil then return m.Etat end
    if missions.OffreDisponible() then return 'disponible' end
    return 'vide'
  end
  local function lignes(info)
    if info.Type == 'capture' then
      return 'Mission : capture', 'Objectif : capturer un ' .. info.NomCible,
        'Preuve : un nouvel allie dans l’equipe'
    end
    return 'Mission : vol', 'Objectif : rapporter un ' .. info.NomCible,
      'Preuve : l’objet, derobe en donjon, dans le sac'
  end
  local function texte(menu, valeur, x, y)
    menu.Elements:Add(RogueEssence.Menu.MenuText(valeur, RogueElements.Loc(x, y)))
  end
  local function separer(menu, y)
    menu.Elements:Add(RogueEssence.Menu.MenuDivider(RogueElements.Loc(8, y), 240))
  end
  local function dessiner()
    board.Elements:Clear()
    texte(board, 'Tableau du Marche Noir', 16, 8)
    separer(board, 20)
    local e = etat()
    if e == 'vide' then
      texte(board, 'Aucune mission disponible.', 16, 32)
      texte(board, 'Revenez demain, a la nuit tombante.', 16, 48)
    else
      local info = infos()
      local titre, objectif = lignes(info)
      texte(board, STRINGS:Format('\\uE110'), 12, 33)
      texte(board, titre, 28, 28)
      texte(board, objectif, 28, 44)
      separer(board, 60)
    end
    separer(board, 148)
    local nb = (e == 'en_cours' or e == 'reussie') and 1 or 0
    texte(board, 'Missions acceptees : ' .. tostring(nb) .. '/1', 16, 156)
  end
  local function fermer_fiche()
    _MENU:RemoveMenu()
    fiche = nil
    dessiner()
  end
  local function ouvrir_fiche()
    local e = etat()
    if e == 'vide' then _GAME:SE('Menu/Cancel'); return end
    local info = infos()
    local titre, objectif, preuve = lignes(info)
    fiche = RogueEssence.Menu.ScriptableMenu('DESTINY_TABLEAU_MARCHE_NOIR_FICHE', 32, 32, 256, 176, function(input)
      if input:JustPressed(RogueEssence.FrameInput.InputType.Cancel) or input:JustPressed(RogueEssence.FrameInput.InputType.Menu) then
        _GAME:SE('Menu/Cancel'); fermer_fiche()
      elseif input:JustPressed(RogueEssence.FrameInput.InputType.Confirm) then
        if e == 'disponible' then missions.Accepter()
        elseif e == 'reussie' then missions.Reclamer() end
        _GAME:SE('Menu/Confirm'); fermer_fiche()
      end
    end)
    texte(fiche, titre, 16, 8)
    separer(fiche, 20)
    texte(fiche, objectif, 16, 34)
    texte(fiche, preuve, 16, 52)
    texte(fiche, 'Recompense : ' .. tostring(info.Recompense) .. ' Black Tickets', 16, 70)
    texte(fiche, e == 'disponible' and 'Statut : disponible' or (e == 'reussie' and 'Statut : reussie' or 'Statut : acceptee'), 16, 88)
    separer(fiche, 130)
    texte(fiche, e == 'disponible' and 'Confirmer : accepter' or (e == 'reussie' and 'Confirmer : recompense' or 'Confirmer : retour'), 16, 140)
    texte(fiche, 'Annuler : retour', 16, 156)
    _MENU:AddMenu(fiche, false)
  end
  board = RogueEssence.Menu.ScriptableMenu('DESTINY_TABLEAU_MARCHE_NOIR', 32, 32, 256, 176, function(input)
    if input:JustPressed(RogueEssence.FrameInput.InputType.Confirm) then
      _GAME:SE('Menu/Confirm'); ouvrir_fiche()
    elseif input:JustPressed(RogueEssence.FrameInput.InputType.Cancel) or input:JustPressed(RogueEssence.FrameInput.InputType.Menu) then
      _GAME:SE('Menu/Cancel'); _MENU:RemoveMenu()
    end
  end)
  dessiner()
  UI:SetCustomMenu(board)
  UI:WaitForChoice()
end
return interface
