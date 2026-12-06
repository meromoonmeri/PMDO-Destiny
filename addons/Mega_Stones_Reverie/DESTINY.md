# Mega Stones — variante Réverie

Addon facultatif à **Mega Stones 1.2.0** de [Deeshura](https://github.com/Deeshura/Mega_Stones/releases/tag/1.2.0). Il reprend le mod et ses règles telles quelles, avec l’animation de charge et d’éclosion retouchée pour Réverie. Le code et les données repris conservent la licence [MIT](LICENSE) et les [crédits de l’amont](README.md) ; les visuels et sons restent soumis aux droits de leurs auteurs. Icônes : Ryveriel.

- Installer `Mega_Stones_Reverie` dans `MODS` d’une installation PMDO compatible et l’activer. Ne pas activer l’original en même temps : les deux addons ont le même espace de noms et le même UUID.
- Copier **l’addon comme un dossier autonome** ; ne jamais superposer ses index objet, statut ou zone à `game/Data`.
- 47 Méga-Gemmes et la Météorite Delta. Chacun des 48 objets a [son émoticône et son sprite au sol](../../docs/ICONES_OBJETS_REVERIE.md), y compris les quatre pierres X/Y. Éligibilité, forme cible, coût de 15 points de satiété et retour à la forme de base au changement d’étage inchangés. Pas de transformation automatique du boss lors d’une apparition Kingambit.
- Les 48 descriptions s’affichent en français lorsque la langue du jeu est **Français**. Les quatre pierres X/Y indiquent la forme exacte dans leur description. Les textes par défaut d’origine et les effets restent inchangés.
- Les deux banques de texte 0.8.12 étendues sont incluses dans l’addon afin d’afficher ces émoticônes. Elles préservent aussi les dessins de baies de Destiny ; avec un autre mod de police, une fusion d’atlas peut être nécessaire.
- Le lot fournit l’animation d’addon à anneau, orbe et onde basse, sans colonne `Lightning`. Il n’installe pas la fusion **[Éclipse X — Prisme fendu](../../art/previews/mega_eclipse_x_prisme/)**, qui est un aperçu à part.

Les banques visuelles de charge et d’éclosion sont des adaptations d’éléments [PMDCollab/RawAsset](https://github.com/PMDCollab/RawAsset/tree/0b88bbd7dec6f3373d5ec2b0f40bbdc3f44ce90c/Particle) (`Circle_Small_Purple_In`, `Light_Ball_Purple`, `Mega_Background_*`, `Fog_2`). Le son et la mise en scène d’origine sont issus de Mega Stones. Les sprites déjà présents dans PMDO/Destiny relèvent de leurs propres crédits, notamment SpriteCollab. La banque de Méga-Tyranocif intégrée au dojo vient de [DumpAsset `6333a8aa`](https://github.com/audinowho/DumpAsset/tree/6333a8aacfb255d94b085ecf22edb15fcaef56f3) ; sprite de [JFain](https://github.com/PMDCollab/SpriteCollab/blob/28ed420fb8a56144b9ef39ea1b2f8dd995093e4d/sprite/0248/0001/credits.txt), CC BY-NC 4.0. Projet de fans non commercial.

Le banc PMDO Linux 0.8.12 d’origine a contrôlé le chargement des 48 objets, les 18 maîtres de Kingambit et quatre activations réelles via le sac (Altaria, Dracaufeu X, Tortank et Braségali). Le test du retour d’étage s’appliquait à Tortank. Ce n’est pas un contrôle de toutes les évolutions dans le build complet de Destiny.

## Révision des objets Méga et Z

Les 35 Cristaux Z pris en charge par Destiny possèdent maintenant un sprite dédié 14×14 et un glyphe 11×11. Leurs fiches et leurs icônes sont incluses ici pour rester cohérentes lorsque la police de cet add-on est prioritaire. La commande Z exige toujours le système de Destiny ; l’add-on ne crée pas cette commande dans PMDO seul. Les données, effets et dessins des 47 Méga-Gemmes et de la Météorite Delta sont conservés. Aucune Gemme Sésame ajoutée.

Les dessins Z sont de nouvelles créations procédurales en pixels, assistées par l’IA, pas des extractions officielles et pas des œuvres attribuées à Ryveriel ou Deeshura. Voir `docs/OBJETS_MEGA_ET_Z.md` et `art/source/objets_mega_z/Registre.json` dans les sources Destiny pour les contrôles et la provenance. Les limites de validation des formes Méga ci-dessus restent applicables.
