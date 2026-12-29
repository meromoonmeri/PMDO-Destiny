-- Repli de compatibilité (Mission 2) : les anciennes sauvegardes arrivant sur
-- le ground historique reverie_marche_noir (4 calques) sont redirigées vers
-- la variante d'ambiance du moment, position du héros conservée. En accès
-- Dev direct, cette carte reste autonome avec ses 4 calques.
return require('destiny.marche_noir_scene').make('legacy')
