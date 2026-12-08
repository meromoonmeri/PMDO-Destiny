# Réverie — reflets animés sur l'eau calme

> Note historique : cette passe a été reprise et supersédée en partie. Voir `reverie-eau-canonique.md` pour la synchronisation des phases et les 55 motifs ajoutés conservés.

Les grands lacs, bras de rivière, bassins et deux petites sources reçoivent 94 motifs de scintillement espacés, en complément des animations de l'eau et des cascades déjà présentes. L'eau calme reste volontairement calme entre les reflets : animer chaque pixel rendrait le résultat artificiel. Les cascades et leur écume existantes ne sont pas remplacées.

Chaque motif utilise quatre phases à 10 frames par phase, avec des décalages entre motifs. La planche `Destiny_Reverie_Reflets_Eau.tile` découpe un motif de `Metano_Town_River_Sparkles.tile` (le dépôt de référence, commit `da6c2130d641507447e6386a5e47a296e8cb4c71`) ; seul son fond bleu opaque est rendu transparent, pour conserver les couleurs de Réverie. Référence et transformation sont décrites dans `art/source/reverie_reflets_metano/source.json`. Les droits de la source n'ont pas été vérifiés.

Les 564 pistes sont réparties sur les calques de sol 3 et 7. Dans le moteur, les calques ordinaires sont dessinés avant les personnages ; seul le calque `Fringe` est au-dessus. Les pixels des quatre phases sont limités à de l'eau plate dont les pistes sous-jacentes ne varient pas, sans pixel de décor ou de rive au-dessus. Les deux petites sources ont leur propre bleu. Aucun obstacle, personnage, point d'entrée, objet ou script n'a été modifié.

`tools/tests/test_reverie_reflets_eau.py` vérifie les quatre phases, le sol et l'absence de recouvrement sur les pixels concernés, les références de la planche, et la restitution octet pour octet de chacune des dix cartes d'avant cette passe. Les cellules originales sont conservées dans `tools/reverie_polish_manifest.json`. Les tests historiques reconstituent l'état de leur époque avant comparaison.

Après récupération du dépôt, exécuter `python tools/build_tile_index.py` si l'index généré existe déjà et n'est plus à jour, puis `python tools/unpack_payload.py`. L'index n'est pas versionné parce qu'il dépasse 100 Mio. Les images de prévisualisation sont des rendus calculés à partir des pistes, pas un essai en jeu ; vérifier aussi en jeu, après avoir quitté puis rechargé le secteur si une sauvegarde contient une ancienne instance.
