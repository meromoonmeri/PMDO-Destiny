# Réverie Town — finitions ponctuelles

Corrections signalées en jeu, appliquées aux dix cartes Réverie (`payload/`), après la passe des décors dans l'herbe nue.

| Zone | Problème | Correction |
|---|---|---|
| Café (cases 129..138 × 166..173) | moitié intérieure des socles de piliers rognée ; interstice de 4 pixels d'herbe entre l'entrée et le tapis | banque `Destiny_Reverie_Cafe_Pieds` (8 tuiles, calque 6) : socles complétés par symétrie, tapis prolongé |
| Lisière du lac nord-ouest (colonne 49, lignes 38..46) | tronçon de liane et franges de sable sans suite | retirés |
| Monticule (92..95 × 344..347) | décor rogné, caillou flottant | retiré, collisions rendues à l'herbe, raccords de sable orphelins retirés |
| Rocher (122..124 × 360..361) | décor posé par la passe des décors, rogné | retiré, et taches sombres de la berge sud du lac (123..125, 356) remplacées par la rive voisine |

- Code : `tools/reverie_finitions_ponctuelles.py` (`charger`, `annuler`, `annuler_obstacles`, `sans`), données `tools/reverie_finitions_ponctuelles.json.gz`, manifeste `retouches_metano.finitions_ponctuelles`.
- 51 cases de calque et 29 cases de collision par carte ; pistes par calque `[-10,0,0,-5,0,0,-16,0,-2,0,0]`.
- `tools/reverie_decors_vides.py` défait d'abord cette passe quand on remonte l'historique (`sans`, `annuler`), pour que les anciens tests restent valables.
- Test : `tools/tests/test_reverie_finitions_ponctuelles.py`.
- Non vérifié en jeu : rendu animé et circulation autour du café.
