# Réverie — raccords d'herbe locaux au bord de l'eau

Une partie des carrés vert clair provient de fonds d'herbe incorporés aux tuiles de rivière : leur texture et leur teinte tranchent avec le sol déjà présent dessous. Sur les zones examinées près du pont ouest, de la maison rose, du lac et des rivières résidentielles, une correction remet localement le sol natif aux endroits sûrs.

67 cellules reçoivent des masques correspondant à 1 860 pixels au total. La sélection vérifie que chaque pixel reste de l'herbe à travers le cycle complet des pistes concernées (240 frames), que le fond est de l'herbe statique et que le calque intermédiaire ne contient rien à cet endroit. Les corrections restent sous les autres décors et ne changent ni les pistes d'eau, ni les collisions. Les pixels masqués par des éléments supérieurs peuvent ne pas être visibles.

La correction est limitée à ces fragments d'herbe : elle ne résout pas tous les angles des rivières ni les fragments bleus coupés ou statiques. Une tentative pour révéler l'animation sous des aplats d'eau a fait apparaître des traits de berge déconnectés dans le bassin sud et a été écartée. De même, un essai de rive arrondie au pont ouest supprimait trop de mouvement et n'a pas été intégré. Ces raccords exigent encore un travail spécifique et une vérification en jeu.

Le manifeste conserve les cellules avant modification et les empreintes des dix cartes ; `tools/tests/test_reverie_herbe_berges_locales.py` contrôle les pixels, les phases et la reconstruction exacte des cartes antérieures. Ces tests ne remplacent pas une partie réelle. Après récupération, régénérer l'index (`python tools/build_tile_index.py`) puis les cartes (`python tools/unpack_payload.py`).
