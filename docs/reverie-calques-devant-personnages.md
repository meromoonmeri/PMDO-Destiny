# Calques de Réverie : rien devant les personnages, comme Réverie Town

Dans le moteur, seul le calque `Fringe` est dessiné après les personnages. Dans Réverie Town (PMU), ce calque ne contient que 135 tuiles entièrement transparentes. Réverie y portait 7 959 pistes opaques : masques d'herbe de lisière (7 282), berges du grand lac (675) et deux rives arrondies. Sur les cases praticables, elles se dessinaient par-dessus les Pokémon.

Ces 7 959 pistes sont déplacées dans les dix cartes vers des calques ordinaires, à la suite des pistes déjà présentes sur la case :

* 7 952 vers `Objects Over` (calque 8) ;
* 7 vers `Objects Over Anim` (calque 9), seulement quand la case y portait déjà une piste, afin de conserver l'ordre de dessin ;
* `Fringe` est vide dans les dix cartes. Le squelette reste celui de Réverie : onze calques, mêmes noms, seul `Fringe` a `Layer = 4`.

Le rendu hors personnages est identique pixel pour pixel avant et après. Collisions, métadonnées, entités et animations ne changent pas.

`tools/reverie_fringe_calques.json.gz` conserve chaque case d'origine. `tools/reverie_fringe_calques.py` fournit `annuler(layers)` pour rétablir exactement l'état précédent (empreintes d'origine dans `tools/reverie_polish_manifest.json`, clé `calques_devant_personnages`). Le test `tools/tests/test_reverie_fringe_calques.py` contrôle les dix cartes.

Limite : un rendu hors moteur ne remplace pas une visite en jeu. Il faut vérifier en jeu qu'un Pokémon passe bien devant l'herbe des lisières et des berges.
