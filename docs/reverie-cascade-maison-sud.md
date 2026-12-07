# Réverie : raccord de la cascade derrière la maison isolée

Une bande de falaise séparait visuellement l'écume animée du bassin situé au sud, derrière la maison isolée. Le bord animé du bassin a été recopié une case plus haut, derrière l'écume. L'ancien rebord a été recouvert avec la piste d'eau native déjà placée sous lui : ni la source, ni le décor de la maison, ni les pistes de cascade ou d'écume ne sont modifiés. La banque existante et les cadences sont réutilisées.

Les 32 cases de calque ajoutées et les six minuscules masques de gazon retirés (9 pixels), qui se seraient retrouvés sur la nouvelle eau, sont détaillés dans `tools/reverie_polish_manifest.json`. Seize cases désormais occupées par l'eau ont été bloquées dans la ville globale et le résidentiel, ainsi que leurs variantes Dev ; elles étaient déjà bloquées dans les six autres cartes. Les entités et autres obstacles sont conservés.

Le test `tools/tests/test_reverie_cascade_maison_sud.py` vérifie le contact entre l'eau et l'écume sur les 12 instants du cycle commun, les colliders d'entités et la non-scission des composantes praticables avec empreintes de 8, 16 et 24 pixels dans les dix variantes. Les tests de bassins et de quartiers contrôlent les données antérieures et les passages. Une revue visuelle a été effectuée sur les six bandes couvrant la carte complète, ainsi qu'un contrôle des références de tuiles. Ces contrôles ne remplacent pas une visite interactive en jeu et ne permettent pas d'affirmer qu'il ne reste aucun défaut.

## Écume abaissée

L'écume visible a ensuite été descendue de 8 pixels : ses 71 pistes animées conservent leurs six images et leur cadence. Huit pistes natives de cascade prolongent la chute d'une case pour ne pas découvrir de falaise derrière elle. Les trois anciennes pistes cachées sur le calque inférieur restent invisibles aux douze instants vérifiés. Les dix variantes partagent les mêmes calques ; les obstacles et les entités n'ont pas été changés dans cette passe. `test_reverie_ecume_abaissee.py` contrôle les positions, le prolongement et le masquage ; le contrôle visuel ne remplace pas une visite en jeu.
