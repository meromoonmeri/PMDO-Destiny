local M={}
function M.jouer()
 local d=RogueEssence.Dungeon;local hero=d.DungeonScene.Instance.FocusedCharacter;local z=require('destiny.z_regles_080')
 assert(#z.regles==35);local generiques,signatures=0,0
 for _,r in ipairs(z.regles) do
  if r.genre=='generic' then
   generiques=generiques+1
   assert(z.compatible(r,r.cristal,'pikachu',0,'volt_tackle',r.element,1),'générique physique '..r.id)
   assert(z.compatible(r,r.cristal,'pikachu',0,'thunderbolt',r.element,2),'générique spécial '..r.id)
   assert(not z.compatible(r,r.cristal,'pikachu',0,'growl',r.element,3),'statut autorisé '..r.id)
   assert(not z.compatible(r,r.cristal,'pikachu',0,'thunderbolt','not_an_element',2),'type incorrect autorisé')
   assert(not z.compatible(r,'wrong','pikachu',0,'thunderbolt',r.element,2),'cristal incorrect autorisé')
  else
   signatures=signatures+1
   for sp,forms in pairs(r.formes) do for _,form in ipairs(forms) do
    assert(z.compatible(r,r.cristal,sp,form,r.base,r.element,1),'signature refusée '..r.id..' '..sp)
    assert(not z.compatible(r,r.cristal,sp,form,'growl',r.element,1),'base incorrecte '..r.id)
    assert(not z.compatible(r,r.cristal,'not_a_species',form,r.base,r.element,1),'espèce incorrecte '..r.id)
    assert(not z.compatible(r,'wrong',sp,form,r.base,r.element,1),'cristal incorrect '..r.id)
   end end
   if r.blocage then assert(not z.compatible(r,r.cristal,'pikachu',0,r.base,r.element,2),'cap absent accepté') end
  end
 end
 assert(generiques==18 and signatures==17);PrintInfo('[REGLES Z] 35 règles et refus vérifiés')
 hero:ReplaceSkill('thunderbolt',0,true);hero.EquippedItem=d.InvItem('held_z_electric')
 local options=z.options(hero,0);assert(#options==1 and options[1]=='gigavolt_havoc','option électrique réelle incorrecte')
 hero.Skills[0].Element.Charges=0;assert(#z.options(hero,0)==0,'PP zéro accepté')
 hero.Skills[0].Element.Charges=1;hero.Skills[0].Element.Sealed=true;assert(#z.options(hero,0)==0,'capacité scellée acceptée')
 hero.Skills[0].Element.Sealed=false;hero.EquippedItem=d.InvItem('held_z_water');assert(#z.options(hero,0)==0,'mauvais cristal accepté')
 hero.EquippedItem=d.InvItem()
 local pikachu=_DATA.Save.ActiveTeam:CreatePlayer(_DATA.Save.Rand,d.MonsterID('pikachu',0,'normal',Gender.Genderless),50,'',0)
 pikachu:ReplaceSkill('volt_tackle',0,true);pikachu.EquippedItem=d.InvItem('held_z_catastropika');options=z.options(pikachu,0)
 assert(#options==1 and options[1]=='catastropika','signature Pikachu réelle incorrecte')
 pikachu.EquippedItem=d.InvItem();PrintInfo('[REGLES Z] slots réels, PP, scellement, cristal, signature OK')
 PrintInfo('[REGLES Z] FIN OK')
end
return M
