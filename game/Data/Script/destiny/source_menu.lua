-- Menu partagé entre les deux Sources Destiny ; aucune géométrie n'est remplacée.
require 'origin.menu.team.AssemblySelectMenu'
local qi = require 'destiny.qi'
local mega = require 'destiny.mega'
local animation = require 'destiny.mega_animation_080'
local M = {}

local function selectionner()
  UI:WaitShowDialogue('Quel Pokémon souhaite approcher de la Source ?')
  return AssemblySelectMenu.run(nil, false)
end

local function confirmer(texte)
  UI:ChoiceMenuYesNo(texte, true)
  UI:WaitForChoice()
  return UI:ChoiceResult()
end

local function afficher_resultat(pokemon, ok, raison, texte_succes)
  if ok then
    GROUND:RefreshPlayer()
    UI:WaitShowDialogue(texte_succes)
  else
    UI:WaitShowDialogue(raison)
  end
end

local types_tera = {
 {'Normal','normal'},{'Feu','fire'},{'Eau','water'},{'Plante','grass'},{'Électrik','electric'},
 {'Glace','ice'},{'Combat','fighting'},{'Poison','poison'},{'Sol','ground'},{'Vol','flying'},
 {'Psy','psychic'},{'Insecte','bug'},{'Roche','rock'},{'Spectre','ghost'},{'Dragon','dragon'},
 {'Ténèbres','dark'},{'Acier','steel'},{'Fée','fairy'}
}
local function tera_source()
 UI:BeginChoiceMenu('La Source Téra scintille...', {'Recevoir un talisman','Apprendre Téra Explosion','Retour'},1,3)
 UI:WaitForChoice();local choix=UI:ChoiceResult()
 if choix==1 then
  UI:BeginChoiceMenu('Quel groupe de types ?',{'Normal à Fée 1','Normal à Fée 2','Normal à Fée 3','Annuler'},1,4)
  UI:WaitForChoice();local page=UI:ChoiceResult();local t=nil
  if page and page>=1 and page<=3 then
   local options={};for i=(page-1)*6+1,page*6 do options[#options+1]=types_tera[i][1] end;options[#options+1]='Annuler'
   UI:BeginChoiceMenu('Quel type Téra ?',options,1,#options);UI:WaitForChoice();local i=UI:ChoiceResult()
   if i and i>=1 and i<=6 then t=types_tera[(page-1)*6+i] end
  end
  if t then
   local team=_DATA.Save.ActiveTeam
   if team:GetInvCount()>=team.MaxInv then UI:WaitShowDialogue('Ton sac est plein.')
   else team:AddToInv(RogueEssence.Dungeon.InvItem('held_tera_'..t[2]));UI:WaitShowDialogue('Talisman Téra '..t[1]..' reçu ! Équipe-le, puis utilise-le en donjon.') end
  end
 elseif choix==2 then
  local pokemon=selectionner()
  if pokemon then
   if pokemon:HasBaseSkill('tera_blast') then UI:WaitShowDialogue('Ce Pokémon connaît déjà Téra Explosion.')
   elseif COMMON.LearnMoveFlow(pokemon,'tera_blast','Quelle capacité oublier pour apprendre Téra Explosion ?') then UI:WaitShowDialogue(pokemon:GetDisplayName(true)..' a appris Téra Explosion !') end
  end
 end
end

local function cristaux_z_source()
 local regles=require('destiny.z_regles_080').regles
 local pages={};for i=1,math.ceil(#regles/6) do pages[i]='Cristaux Z '..i end;pages[#pages+1]='Annuler'
 UI:BeginChoiceMenu('Quelle série de cristaux ?',pages,1,#pages);UI:WaitForChoice();local page=UI:ChoiceResult()
 if not page or page<1 or page>math.ceil(#regles/6) then return end
 local choices={};local start=(page-1)*6+1;local last=math.min(start+5,#regles)
 for i=start,last do choices[#choices+1]=_DATA:GetItem(regles[i].cristal).Name:ToLocal() end;choices[#choices+1]='Annuler'
 UI:BeginChoiceMenu('Quel Cristal Z ?',choices,1,#choices);UI:WaitForChoice();local pick=UI:ChoiceResult()
 if not pick or pick<1 or pick>last-start+1 then return end
 local entry=regles[start+pick-1];local team=_DATA.Save.ActiveTeam
 if team:GetInvCount()>=team.MaxInv then UI:WaitShowDialogue('Ton sac est plein.');return end
 team:AddToInv(RogueEssence.Dungeon.InvItem(entry.cristal))
 UI:WaitShowDialogue('Cristal Z reçu ! Équipe-le, puis choisis une capacité compatible en donjon.')
end

function M.action(visite)
  GAME:CutsceneMode(true)
  UI:ResetSpeaker()
  local continuer = true
  local visiter = false
  while continuer do
    local menus = { 'Mégaévoluer', 'Retrouver sa forme', 'Consulter le QI', 'Téracristallisation', 'Cristaux Z' }
    if visite then table.insert(menus, 'Rejoindre la Source irisée') end
    table.insert(menus, 'Partir')
    UI:BeginChoiceMenu('La Source lumineuse scintille...', menus, 1, #menus)
    UI:WaitForChoice()
    local choix = UI:ChoiceResult()
    if choix == 1 then
      local pokemon = selectionner()
      if pokemon then
        local options = mega.choix(pokemon)
        if #options == 0 then
          UI:WaitShowDialogue("Ce Pokémon ne dispose pas d'une forme Méga reconnue ici.")
        elseif qi.lire(pokemon) < qi.SEUIL_MEGA then
          UI:WaitShowDialogue(pokemon:GetDisplayName(true) .. ' a ' .. qi.lire(pokemon) .. ' points de QI. Il en faut 410.')
        else
          local option = options[1]
          if #options > 1 then
            local labels = {}
            for _, e in ipairs(options) do table.insert(labels, e.nom) end
            table.insert(labels, 'Annuler')
            UI:BeginChoiceMenu('Quelle Mégaévolution ?', labels, 1, #labels)
            UI:WaitForChoice()
            local idx = UI:ChoiceResult()
            option = idx and options[idx] or nil
          end
          if option and confirmer('Faire Mégaévoluer ' .. pokemon:GetDisplayName(true) .. ' en ' .. option.nom .. ' ?') then
            local nom = pokemon:GetDisplayName(true)
            local ok, raison = animation.evoluer(pokemon, option.forme)
            afficher_resultat(pokemon, ok, raison, nom .. ' a Mégaévolué en ' .. option.nom .. ' !')
          end
        end
      end
    elseif choix == 2 then
      local pokemon = selectionner()
      if pokemon and confirmer('Rendre à ' .. pokemon:GetDisplayName(true) .. ' sa forme précédente ?') then
        local nom = pokemon:GetDisplayName(true)
        local ok, raison = mega.revenir(pokemon)
        afficher_resultat(pokemon, ok, raison, nom .. ' a retrouvé sa forme précédente.')
      end
    elseif choix == 3 then
      local pokemon = selectionner()
      if pokemon then
        UI:WaitShowDialogue(pokemon:GetDisplayName(true) .. ' possède ' .. qi.lire(pokemon) .. ' points de QI. La Source demande 410 points pour Mégaévoluer.')
      end
    elseif choix == 4 then
      tera_source()
    elseif choix == 5 then
      cristaux_z_source()
    elseif choix == 6 and visite then
      visiter = true
      continuer = false
    else
      continuer = false
    end
  end
  GAME:CutsceneMode(false)
  if visiter then visite() end
end

return M
