-- Black Ticket : monnaie du Marche Noir (fiche d'objet 'black_ticket').
-- Le solde est le comptage des piles 'black_ticket' du sac.
-- L'API du moteur ne retire que des piles entieres
-- (TakePlayerBagItem(slot, true)) : Payer retire les piles necessaires
-- puis rend la monnaie en Black Tickets, comme un change en billets.
local black_ticket = {}
local ID = 'black_ticket'

function black_ticket.Solde()
  local total = 0
  for i = 0, GAME:GetPlayerBagCount() - 1 do
    local item = GAME:GetPlayerBagItem(i)
    if item ~= nil and item.ID == ID and not item.Cursed then
      total = total + (item.Amount or 0)
    end
  end
  return total
end

function black_ticket.PeutPayer(montant)
  if montant == nil or montant <= 0 then return true end
  return black_ticket.Solde() >= montant
end

local function piles()
  local liste = {}
  for i = 0, GAME:GetPlayerBagCount() - 1 do
    local item = GAME:GetPlayerBagItem(i)
    if item ~= nil and item.ID == ID and not item.Cursed and (item.Amount or 0) > 0 then
      liste[#liste + 1] = {Slot = i, Amount = item.Amount}
    end
  end
  return liste
end

-- Retire exactement 'montant' Black Tickets (piles entieres + monnaie rendue).
function black_ticket.Payer(montant)
  if montant == nil or montant <= 0 then return true end
  if black_ticket.Solde() < montant then return false end
  local prises, cumul = {}, 0
  for _, pile in ipairs(piles()) do
    prises[#prises + 1] = pile
    cumul = cumul + pile.Amount
    if cumul >= montant then break end
  end
  table.sort(prises, function(a, b) return a.Slot > b.Slot end)
  for _, pile in ipairs(prises) do
    GAME:TakePlayerBagItem(pile.Slot, true)
  end
  local rendu = cumul - montant
  if rendu > 0 then
    -- Une pile vient d'etre retiree : il y a au moins une place libre,
    -- ou une pile 'black_ticket' restante que le moteur va remplir.
    GAME:GivePlayerItem(ID, rendu, false)
  end
  return true
end

function black_ticket.PeutRecevoir(quantite)
  if quantite == nil or quantite <= 0 then return true end
  -- Une pile existante grandit (MaxStack 0 = empilement ordinaire du moteur).
  if black_ticket.Solde() > 0 then return true end
  local ok, maximum = pcall(function()
    return _DATA.Save.ActiveTeam:GetMaxInvSlots(_ZONE.CurrentZone)
  end)
  if not ok or maximum == nil then return true end
  return GAME:GetPlayerBagCount() < maximum
end

function black_ticket.Recevoir(quantite)
  if quantite == nil or quantite <= 0 then return true end
  if not black_ticket.PeutRecevoir(quantite) then return false end
  GAME:GivePlayerItem(ID, quantite, false)
  return true
end

return black_ticket
