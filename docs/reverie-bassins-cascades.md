# Réverie : raccord des cascades à des bassins

Les deux bassins près de la poste et du bâtiment nord-est ont été refaits avec des **tuiles natives**, à leur taille d'origine, en reprenant le petit bassin de cascade au sud de la ville. Les 140 pistes ajoutées proviennent des cases `x=32..47, y=255..259` du calque `River` de `WaterfallVillageCapital` : elles conservent leurs images et leur cadence. Il n'y a plus de banque de bassin redessinée ou réduite. Les pistes préexistantes des cascades et de l'écume sont conservées.

L'arbre intérieur anciennement sous l'écume de la poste reste replanté en `(139,63)` cases ; les groupes de rochers restent en `(32,15)` et `(160,39)`. Les arbres de bordure n'ont pas été modifiés.

Les dix cartes partagent le décor. Les cases de la nouvelle eau et des nouveaux emplacements sont bloquées ; 31 anciennes cases devenues nues sont libérées sur la ville globale et les variantes centre et nord. Leurs collisions ajoutent 95 cases bloquées. Les variantes résidentiel et étang étaient déjà bloquées aux emplacements modifiés. Les tests comparent les composantes accessibles avant et après avec des empreintes de 8, 16 et 24 pixels, vérifient les entités de carte et rejouent les déplacements. Les coordonnées et valeurs antérieures figurent dans `tools/reverie_polish_manifest.json`.

`python3 tools/tests/test_reverie_bassins.py` contrôle les copies de pistes, les sept phases de l'écume, les quatre phases de la rive, les obstacles et la connexité des dix variantes. Reconstruire les cartes natives et l'index avec `python3 tools/unpack_payload.py`, puis utiliser la validation complète habituelle.

Ces contrôles ne remplacent pas une visite interactive en jeu. Une sauvegarde conservant une instance ancienne de la carte peut nécessiter de sortir du secteur et d'y revenir pour recharger les données livrées.
