local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local h=_DUNGEON.FocusedCharacter;local t=require('destiny.tera_080');GAME:CutsceneMode(true)
 TASK:WaitTask(h:EquipItem(d.InvItem('held_tera_water')))
 local ok=t.activer(h);assert(ok and h.Element1=='water' and h.DestinyTeraVisual=='water')
 PrintInfo('[TERA KO] AVANT dead='..tostring(h.Dead)..' type='..h.Element1..' actif='..tostring(LTBL(h).Tera080Actif)..' visuel='..tostring(h.DestinyTeraVisual))
 TASK:WaitTask(h:DieSilent())
 PrintInfo('[TERA KO] KO dead='..tostring(h.Dead)..' type='..h.Element1..' actif='..tostring(LTBL(h).Tera080Actif)..' visuel='..tostring(h.DestinyTeraVisual))
 h:FullRestore()
 PrintInfo('[TERA KO] REANIME dead='..tostring(h.Dead)..' type='..h.Element1..' actif='..tostring(LTBL(h).Tera080Actif)..' visuel='..tostring(h.DestinyTeraVisual))
 assert(not LTBL(h).Tera080Actif and h.DestinyTeraVisual==nil,'incohérence état Téra après KO')
 local ok2=t.activer(h);assert(ok2 and h.Element1=='water' and h.DestinyTeraVisual=='water','nouvelle Téra refusée après KO')
 PrintInfo('[TERA KO] REACTIVATION OK')
 t.desactiver(h);TASK:WaitTask(h:DequipItem());PrintInfo('[TERA KO] FIN OK');GAME:CutsceneMode(false)
end
return M
