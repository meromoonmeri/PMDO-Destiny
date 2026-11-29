-- Passage d'une action native à une capacité Z sans remplacer la capacité apprise.
local regles=require 'destiny.z_regles_080'
local M={}
function M.utilisee()
 return SV and SV.Destiny and SV.Destiny.Z081Utilisee==true
end
function M.reinitialiser()
 if SV and SV.Destiny then SV.Destiny.Z081Utilisee=nil end
end
function BATTLE_SCRIPT.Z081_Preparer(owner,ownerChar,context,args)
 if not context.DestinyZRequest then return end
 if M.utilisee() then context.CancelState.Cancel=true;_DUNGEON:LogMsg('Une capacité Z a déjà été utilisée dans ce donjon.');return end
 local options=regles.options(context.User,context.UsageSlot)
 if #options~=1 then context.CancelState.Cancel=true;_DUNGEON:LogMsg('Aucune capacité Z compatible avec ce cristal et cette capacité.');return end
 local baseCategory=context.Data.Category
 local entry=_DATA:GetSkill(options[1]);local copy=RogueEssence.Data.BattleData(entry.Data)
 copy.ID=options[1];copy.DataType=RogueEssence.Data.DataManager.DataType.Skill
 -- Les Z génériques héritent de la catégorie physique/spéciale de la capacité de base.
 for _,r in ipairs(regles.regles) do if r.id==options[1] and r.genre=='generic' then copy.Category=baseCategory;break end end
 context.Data=copy;context.Explosion=RogueEssence.Dungeon.ExplosionData(entry.Explosion)
 context.HitboxAction=entry.HitboxAction:Clone();context.Strikes=entry.Strikes
 context:SetActionMsg(context.User:GetDisplayName(false)..' utilise '..entry:GetIconName()..' !')
end
-- OnActions n'arrive qu'après l'acceptation de BeforeTryAction et BeforeAction.
function BATTLE_SCRIPT.Z081_Engager(owner,ownerChar,context,args)
 if not context.DestinyZRequest then return end
 SV.Destiny=SV.Destiny or {};SV.Destiny.Z081Utilisee=true
end
return M
