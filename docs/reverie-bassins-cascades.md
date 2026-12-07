# Réverie : raccord des cascades à des bassins

Les cascades près de la poste et du bâtiment nord-est aboutissent chacune dans un petit bassin. Les formes sont dérivées du lac du doyen, rendu depuis les calques existants de `WaterfallVillageCapital` (région de référence : pixels 880..1239, 1920..2223). L'eau a été réduite au plus proche voisin et son contour rétabli avec la palette de rive du lac. La banque native est `Destiny_Reverie_Bassins_Cascades.tile` ; son atlas est dans `art/reverie/tilesheets/`.

Les bassins sont superposés au sol, sous les couches animées préexistantes : les sept images de l'écume et leur cadence n'ont pas été remplacées. L'arbre intérieur situé sous l'écume de la poste a été replanté en `(139,63)` cases ; les groupes de rochers ont été replacés en `(32,15)` et `(160,39)`. Les arbres de bordure n'ont pas été modifiés.

Les dix cartes partagent le même décor. Les collisions de l'eau et des nouveaux emplacements sont bloquées, avec retrait de 31 anciennes cases bloquées devenues nues après déplacement. Les variantes centre, nord et ville globale gagnent chacune 103 cases bloquées et en libèrent 31 ; les variantes résidentiel et étang étaient déjà bloquées à ces emplacements. Les tests comparent les composantes accessibles avant et après pour des empreintes de 8, 16 et 24 pixels, vérifient les entités de carte et rejouent les déplacements de pistes. Les coordonnées et valeurs antérieures figurent dans `tools/reverie_polish_manifest.json`.

- `python3 tools/reproduire_bassins_reverie.py` contrôle que les 145 tuiles et l'atlas sont reproductibles pixel par pixel ; `--write` les régénère sans modifier de carte.
- `python3 tools/tests/test_reverie_bassins.py` contrôle les pistes, les sept phases de l'écume, les obstacles et la connexité des dix variantes.
- Reconstruire les cartes natives et l'index avec `python3 tools/unpack_payload.py`, puis utiliser la validation complète habituelle.

Ces contrôles ne remplacent pas une visite interactive en jeu. Une sauvegarde conservant une instance ancienne de la carte peut nécessiter de sortir du secteur et d'y revenir pour recharger les données livrées.
