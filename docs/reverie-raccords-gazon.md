# Raccords d'herbe dans Réverie

Cette passe harmonise les transitions d'herbe aux abords des rives et des chemins, dans l'esprit des contours naturels de Métano tout en conservant les tracés de Réverie. Elle ne prétend pas reproduire automatiquement tous les pixels de Métano.

Les cartes comprennent 4 908 masques transparents sur le calque `Layer 4` : 487 cases de rive et 4 421 cases de chemin. Les masques réutilisent les pixels de sol natifs sous les fonds d'herbe claire rapportés. Pour les chemins, la bande proche du sable est conservée ; pour les rives, seuls les pixels verts sur fond de gazon et invariants dans toutes les phases sont masqués. Aucune piste d'eau, de falaise, de sable ou d'objet n'a été supprimée ni modifiée. Les cellules des bordures extérieures ont été exclues, et aucun pixel opaque de décor ou d'arbre n'est recouvert, quelle que soit sa phase.

La banque `Destiny_Reverie_Raccords_Verts.tile` contient 2 550 masques dédupliqués. Les coordonnées et les pixels modifiés sont consignés dans `tools/reverie_polish_manifest.json`. Les dix variantes ont les mêmes calques graphiques ; obstacles, entités et autres métadonnées sont inchangés.

- `tools/tests/test_reverie_raccords_verts.py` vérifie chaque pixel de masque, son sol d'origine, toutes les phases des pistes de rive et les décors au-dessus. Il vérifie aussi les empreintes des autres calques et de l'ancien calque 4.
- `tools/tests/test_reverie_metano.py` vérifie les dix variantes et l'absence de modifications hors des zones déclarées.
- Reconstruire les cartes et l'index par `python3 tools/unpack_payload.py`, puis lancer `tools/run_full_validation.py` avec les dépendances du projet.

Un rendu statique et les tests ne remplacent pas une visite interactive dans le jeu, et les ressources d'inspiration Métano/Halcyon utilisées antérieurement doivent être vérifiées avant redistribution.
