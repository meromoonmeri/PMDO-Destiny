local root=assert(arg[1]); package.path=root..'/game/Data/Script/?.lua;'..root..'/game/Data/Script/?/init.lua;'..package.path
package.preload['origin.common']=function()return {}end
local money,unlocked,events=0,false,{}
SV={Destiny={RetourAccompli=true}}
GAME={DungeonUnlocked=function()return unlocked end,UnlockDungeon=function()unlocked=true end,AddToPlayerMoneyBank=function(_,n)money=money+n end,AddToPlayerMoney=function(_,n)money=money+n end,GivePlayerItem=function()return true end,GetPlayerBagCount=function()return 0 end,GetPlayerBagItem=function()return nil end,GroundSave=function()events[#events+1]='save' end,FadeIn=function()end,FadeOut=function()end,EnterGroundMap=function(_,zone,map,marker)events[#events+1]={zone,map,marker}end,GetPlayerPartyCount=function()return 1 end}
RogueElements={Loc=function(x,y)return {X=x,Y=y}end}
_DATA={Save={ActiveTeam={Players={Count=1,[0]={CurrentForm={Species='pikachu'},Level=5,Exp=0}},Assembly={Count=0}}}}
local stack={}
_MENU={AddMenu=function(_,m)stack[#stack+1]=m end,RemoveMenu=function()assert(#stack>0);table.remove(stack)end}
_GAME={SE=function()end}
local function scriptmenu(x,y,w,h,cb)
 local elements={list={}};function elements:Add(v)self.list[#self.list+1]=v end;function elements:Clear()self.list={}end
 return {Elements=elements,Bounds={Width=w,Height=h},callback=cb}
end
RogueEssence={Menu={ScriptableMenu=scriptmenu,MenuText=function(text,loc)return{text=text,loc=loc}end,MenuDivider=function(loc,width)return{loc=loc,width=width}end},FrameInput={InputType={Confirm=1,Cancel=2,Menu=3}}}
STRINGS={Format=function(_,s)return s end}
UI={SetCustomMenu=function(_,m)_MENU:AddMenu(m)end,WaitForChoice=function()end,ResetSpeaker=function()end,SetSpeaker=function()end,ChoiceMenuYesNo=function()end,ChoiceResult=function()return true end,WaitShowDialogue=function()end}
local function press(n)local top=assert(stack[#stack]);top.callback({JustPressed=function(_,key)return key==n end})end
local missions=require('destiny.missions_reverie')
local core=require('destiny.missions_quotidiennes')
missions.EtudierTableau();assert(#stack==1);press(1);assert(#stack==2);press(1);assert(#stack==1 and missions.Actuelle().Etat=='en_cours');assert(not missions.Accepter());assert(not missions.Completer('lost_wood',false));assert(not missions.Completer('autre',true))
local mm=missions.Actuelle();local poke=mm.Poke or 0
mm.Type='capture';mm.Cible='ekans';mm.Donjon='lost_wood';mm.DepartEquipe={}
_DATA.Save.ActiveTeam.Players[0]={CurrentForm={Species='ekans'},Level=5,Exp=0}
assert(missions.Completer('lost_wood',true));assert(not missions.Completer('lost_wood',true))
press(1);assert(#stack==2);press(1);assert(#stack==0 and money==0 and core.demande_remise=='reverie')
assert(missions.Reclamer() and money==poke and missions.Actuelle()==nil and not missions.Reclamer())
SV.Destiny.JourneeVille=1;missions.EtudierTableau();assert(#stack==1);press(1);assert(#stack==2);press(1);assert(missions.Actuelle().Jour==1);press(2);assert(#stack==0)
print('PASS tableau : offres, acceptation unique, échec, réussite par preuve, remise au comptoir, paiement unique, jour suivant')
local ally={Partenaire=function()error('équipe solo')end,Suivre=function()end};package.loaded['destiny.equipe_scene']=ally
function CH()return nil end;Direction={Up=0};local maison=require('destiny.ground.maison_equipe_falaise.init');maison.Init({});maison.LitEquipe_Action({}, {EntName='PLAYER'});assert(events[#events]=='save');local before=#events;UI.ChoiceResult=function()return false end;maison.LitPartenaire_Action({}, {EntName='PLAYER'});assert(#events==before);maison.SortieMaison_Touch({}, {EntName='Teammate1'});assert(#events==before);maison.SortieMaison_Touch({}, {EntName='PLAYER'});assert(SV.Destiny.RetourMaisonEquipe and events[#events][1]=='destiny_cliff_tests' and events[#events][2]=='cliffdaytest' and events[#events][3]=='Pichu_Home_Door');maison.SortieMaison_Touch({}, {EntName='PLAYER'});assert(#events==before+1)
print('PASS maison : refus sauvegarde, sauvegarde confirmée, sortie unique et marqueur retour')
