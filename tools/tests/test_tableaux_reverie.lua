-- Scénarios autonomes sur doubles d'API : cœur actuel des missions
-- (missions_quotidiennes + façade Rêverie), preuves, réussite héritée en
-- sortie de donjon, annonce de retour et récompense unique au tableau.
local root=(arg[1] or '.')..'/game/Data/Script/destiny/'
package.preload['origin.common']=function() return {} end
package.preload['destiny.recrutement']=function() return {synchroniser=function() end} end
local bank, calls, annonces = 0, {}, {}
SV={Destiny={}}
GAME={DungeonUnlocked=function(_,zone) return true end,UnlockDungeon=function(_,zone) end,
 AddToPlayerMoney=function(_,n) bank=bank+n end,AddToPlayerMoneyBank=function(_,n) bank=bank+n end,
 GivePlayerItem=function(_,id,n) return true end,
 GetPlayerBagCount=function() return 0 end,GetPlayerBagItem=function() return nil end,
 SetRescueAllowed=function() end,EndDungeonRun=function() end,
 EnterZone=function(_,...) calls.zone={...} end}
UI={WaitShowDialogue=function(_,s) calls.last=s;annonces[#annonces+1]=s end,ResetSpeaker=function() end,
 SetSpeaker=function() end,BeginChoiceMenu=function() end,WaitForChoice=function() end,
 ChoiceResult=function() return 1 end}
RogueEssence={Data={GameProgress={ResultType={Cleared='Cleared',Downed='Downed',Failed='Failed'}}}}
_DATA={Save={ActiveTeam={Players={Count=1,[0]={CurrentForm={Species='pikachu'},Level=5,Exp=0}},Assembly={Count=0}}}}
local missions=assert(loadfile(root..'missions_reverie.lua'))()
package.preload['destiny.missions_reverie']=function() return missions end

-- Jour, trois offres, acceptation unique.
assert(missions.Jour()==0)
local offres=missions.OffresDuJour(); assert(#offres==3)
assert(missions.Actuelle()==nil)
assert(missions.Accepter()); assert(not missions.Accepter())
local m=missions.Actuelle(); assert(m~=nil and m.Etat=='en_cours')
local poke=m.Poke or 0
-- Sans preuve nouvelle : vérification et réclamation refusées, aucun paiement.
assert(not missions.Verifier())
assert(not missions.Reclamer() and bank==0)
-- Completer hérité : mauvais donjon ou sortie ratée ne valident rien.
assert(not missions.Completer('ailleurs',true))
assert(not missions.Completer(m.Donjon or 'lost_wood',false))
assert(missions.Actuelle().Etat=='en_cours')
-- Preuve : un nouvel allié ekans rejoint l'équipe après l'acceptation.
m.Type='capture'; m.Cible='ekans'; m.Donjon='lost_wood'; m.DepartEquipe={}
_DATA.Save.ActiveTeam.Players[0]={CurrentForm={Species='ekans'},Level=5,Exp=0}
assert(missions.Completer(m.Donjon or 'lost_wood',true))
assert(missions.Actuelle().Etat=='reussie' and missions.Actuelle().AvisRetour and bank==0)
-- Retour en ville : annonces héritées une seule fois, sans paiement.
SV.Destiny.AvisOuvertureFosse=true
missions.NotifierRetour()
assert(#annonces==2 and annonces[1]:find('exploration libre',1,true) and annonces[2]:find('tableau des missions',1,true))
assert(not SV.Destiny.AvisOuvertureFosse and not missions.Actuelle().AvisRetour and bank==0)
missions.NotifierRetour(); assert(#annonces==2)
-- Réclamation unique au tableau : paiement de l'offre, mission close.
assert(missions.Reclamer()); assert(bank==poke and missions.Actuelle()==nil and not missions.Reclamer() and bank==poke)
-- Jour suivant : offres renouvelées, règles affichables.
SV.Destiny.JourneeVille=1
assert(#missions.OffresDuJour()==3)
local avant=#annonces; missions.LireRegles(); assert(annonces[avant+1] and string.find(annonces[avant+1],'Tableau officiel',1,true))
-- Sortie de donjon réelle (Bois Perdus) : échec sans validation, réussite
-- validée par le Completer hérité appelé par le script de zone.
assert(missions.Accepter())
local m2=missions.Actuelle()
m2.Type='capture'; m2.Cible='ekans'; m2.Donjon='lost_wood'; m2.DepartEquipe={}; m2.Etat='en_cours'; m2.AvisRetour=nil
local lost=assert(loadfile(root..'zone/lost_wood/init.lua'))()
SV.Destiny.LostWoodTrip='termine'; SV.Destiny.ExplorationReverie=true
lost.ExitSegment(nil,'Downed',false,0,0)
assert(missions.Actuelle().Etat=='en_cours' and SV.Destiny.LostWoodTrip=='termine')
SV.Destiny.ExplorationReverie=true
lost.ExitSegment(nil,'Cleared',false,0,0)
assert(missions.Actuelle().Etat=='reussie' and missions.Actuelle().AvisRetour and SV.Destiny.LostWoodTrip=='termine' and calls.zone[1]=='town02_waterfallvillage')
print('PASS : offres, acceptation, échec, preuve, réussite héritée en sortie de donjon, annonce de retour et récompense unique (doubles).')
