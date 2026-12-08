# Réverie — phases canoniques et raccords d'eau

## Diagnostic

Deux systèmes de reflets se superposaient : des fragments plus anciens tournaient sur trois images à 60 frames, tandis que des motifs ajoutés tournaient sur quatre images à 10 frames, avec des décalages. Par ailleurs, deux aplats d'eau très proches (`131,218,230` et `128,216,224`) se rencontraient selon la grille de tuiles : leurs limites créaient notamment des bandes et des rectangles visibles au raccord du grand lac et dans la rivière centrale.

## Corrections

- Les 270 fragments de reflets anciens utilisent les quatre phases du motif Métano à 10 frames. Les 330 fragments ajoutés conservés sont synchronisés sur le même cycle. Trente-neuf motifs ajoutés, trop proches de motifs déjà présents, ont été retirés ; 55 motifs ajoutés restent. Les deux petites sources conservent leur reflet.
- 82 pistes d'une rivière correspondaient exactement, après normalisation de l'aplat bleu, aux quatre phases de `Metano_Town_River_Animation_1..4`, mais contenaient une cinquième image identique à la quatrième et une cadence de 60. Elles utilisent désormais les quatre images dans l'ordre natif, à cadence 10. Les autres pistes n'ont pas été converties sans correspondance sûre : il ne faut pas interpréter cette passe comme une certification de toutes les animations de la ville.
- Des masques sur le calque de sol remplacent uniquement 42 206 pixels d'aplat `131,218,230` par le bleu voisin `128,216,224`, sans cacher d'ondulations variables ni de décors. Cela supprime les rectangles de teinte tout en gardant les profils des rives et les animations sous-jacentes.
- La terminaison coupée à angle droit près de la maison rose (environ 1136–1184 × 1092–1112 pixels) a été arrondie avec un extrait de la rive du bassin résidentiel de la même carte, translaté sans redimensionnement. Ses quatre phases sont conservées, deux lisières de premier plan sont découpées localement, et le nouveau bord est dessiné sous les personnages. Les cases concernées étaient déjà bloquées ; aucune collision n'a changé.

Les extraits et références sont dans `art/source/reverie_eau_canonique/` et `art/source/reverie_rive_arrondie/`. La source des phases Métano est le dépôt de référence, commit `da6c2130d641507447e6386a5e47a296e8cb4c71` ; ses droits n'ont pas été vérifiés. Les cellules originales et empreintes des dix cartes sont conservées dans le manifeste.

`tools/tests/test_reverie_eau_canonique.py` vérifie les correspondances aux phases Métano, l'absence de recouvrement de décor et les couleurs possibles pour toutes les phases sur les pixels corrigés, la source et la pose de la rive, les collisions, et la restauration exacte des dix cartes. Les tests historiques rejouent l'état antérieur lorsqu'ils comparent des empreintes. Les rendus et tests ne remplacent pas une visite en jeu ; la cadence et les autres angles de rive restent à apprécier en situation.

Après récupération, régénérer l'index des tuiles avec `python tools/build_tile_index.py`, puis reconstruire les cartes avec `python tools/unpack_payload.py` si nécessaire. Une ancienne instance chargée par une sauvegarde peut nécessiter de sortir du secteur et d'y revenir.
