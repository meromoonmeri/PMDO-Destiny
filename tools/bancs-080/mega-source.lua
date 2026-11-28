local m={}
function m.Init(map) end
function m.Exit(map) end
function m.Update(map) end
function m.GameSave(map) end
function m.GameLoad(map) end
function m.Enter(map)
 local team=_DATA.Save.ActiveTeam;team.Players:Clear()
 local function creer(id)
  return team:CreatePlayer(_DATA.Save.Rand,RogueEssence.Dungeon.MonsterID(id,0,'normal',Gender.Genderless),50,'',0)
 end
 local leader=creer('pikachu');local ch=creer('charizard');team.Players:Add(leader);team.Players:Add(ch)
 leader.IsFounder=true;_DATA.Save:UpdateTeamProfile(true);GROUND:RefreshPlayer()
 GAME:FadeIn(15);GAME:CutsceneMode(true);LTBL(ch).DestinyQI=410
 local joueur=CH('PLAYER');local pos=joueur.MapLoc
 local anim=require('destiny.mega_animation_080');local mega=require('destiny.mega')
 local ok,raison=anim.evoluer(ch,1);assert(ok,tostring(raison));assert(ch.BaseForm.Form==1,'forme Méga absente')
 assert(CH('PLAYER').EntEnabled,'chef masqué');assert(not CH('Destiny080MegaActeur'),'acteur non retiré')
 assert(team.Leader.BaseForm.Species=='pikachu','chef modifié');assert(CH('PLAYER').MapLoc==pos,'chef déplacé')
 PrintInfo('[MEGA SOURCE 080] membre non leader transformé, chef et acteur OK')
 local retour,err=mega.revenir(ch);assert(retour,tostring(err));assert(ch.BaseForm.Form==0,'retour impossible')
 PrintInfo('[MEGA SOURCE 080] retour forme initiale OK')
 GAME:SetTeamLeaderIndex(1);GROUND:RefreshPlayer();assert(CH('PLAYER').Data.BaseForm.Species=='charizard')
 ok,raison=anim.evoluer(ch,1);assert(ok,tostring(raison));assert(ch.BaseForm.Form==1);GROUND:RefreshPlayer()
 assert(CH('PLAYER').EntEnabled and CH('PLAYER').Data.BaseForm.Form==1,'chef non mis à jour')
 assert(not CH('Destiny080MegaActeur'),'acteur non retiré')
 PrintInfo('[MEGA SOURCE 080] leader transformé et affichage actualisé OK')
 ok,raison=mega.revenir(ch);assert(ok,tostring(raison));LTBL(ch).DestinyQI=0
 ok,raison=anim.evoluer(ch,1);assert(not ok and ch.BaseForm.Form==0,'échec QI non respecté')
 assert(CH('PLAYER').EntEnabled and not CH('Destiny080MegaActeur'),'nettoyage après refus incorrect')
 PrintInfo('[MEGA SOURCE 080] refus QI et nettoyage OK')
 PrintInfo('[MEGA SOURCE 080] FIN OK');GAME:CutsceneMode(false)
end
return m
