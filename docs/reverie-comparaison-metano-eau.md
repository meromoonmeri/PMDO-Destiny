# Réverie — comparaison des animations d'eau avec Métano Town

## Ce qui donnait un mouvement brouillon

La comparaison porte sur les quatre fichiers natifs `Metano_Town_River_Animation_1..4` et sur les pistes effectivement dessinées à Réverie, phase par phase. Dans Métano, les quatre images correspondantes avancent ensemble à 10 frames par image ; beaucoup de pixels d'eau profonde restent volontairement fixes, et l'animation est portée par les vagues de rive et les reflets.

À Réverie, la première image de certaines pistes était identique à celle de Métano, mais les images suivantes provenaient d'autres références ou répétaient une image. À côté d'elles, d'autres morceaux restaient sur la première image. Les vagues ne suivaient donc pas nécessairement les mêmes phases d'une tuile à l'autre. Les masques de raccord de teinte ajoutés précédemment cachaient aussi certains pixels de vagues ; ils étaient sûrs avec les anciennes pistes, mais masquaient une partie des phases natives une fois ces pistes restaurées. Cela s'ajoutait aux anciens reflets désynchronisés et aux rectangles de teinte corrigés lors de la passe précédente.

## Corrections

- 245 pistes visibles ou potentiellement visibles dont la première tuile correspondait exactement à la source ont reçu les quatre images natives complètes, à cadence 10. Cela comprend 213 pistes déjà animées et 32 pistes restées statiques. Les 206 références source sont archivées dans `art/source/reverie_phases_continues/`.
- 169 masques de teinte ont été rognés sur 927 pixels de vagues natives qu'ils auraient masquées ; le reste de chaque masque est inchangé. Les tuiles d'animation elles-mêmes ne sont pas recolorées.
- Seules des différences de pixels d'eau ou d'écume blanche à alpha inchangé ont été retenues. Les pistes candidates dont le remplacement toucherait aussi la transparence ou des pixels non reconnus comme de l'eau n'ont pas été remplacées automatiquement. Les pistes durablement cachées et les autres animations sans correspondance sûre ont également été laissées en place.

L'extrait natif provient du dépôt de référence, commit `da6c2130d641507447e6386a5e47a296e8cb4c71` ; les droits de cette source ne sont pas vérifiés. Les cellules d'origine et les empreintes avant modification sont conservées au manifeste.

`tools/tests/test_reverie_comparaison_metano.py` vérifie l'identité des quatre phases, l'absence de modification hors eau/écume pour les pixels remplacés, les pixels libérés des masques et la restauration exacte des dix cartes. Ces contrôles et les aperçus sont des rendus hors moteur : ils ne remplacent pas un parcours en jeu. L'angle en T près du pont ouest reste anguleux et n'a pas été refait dans cette passe.

Après récupération, reconstruire l'index avec `python tools/build_tile_index.py` puis les cartes avec `python tools/unpack_payload.py`. Pour une sauvegarde avec ancienne instance, sortir du secteur et y revenir.
