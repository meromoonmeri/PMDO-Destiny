# Finitions du quartier résidentiel sud

Cette passe corrige deux défauts visibles sans refaire le tracé du quartier :

- À l'arrière de la maison orange, le sommet artificiellement plat d'une tache rose a été retiré. Son masque couvre 315 pixels et recopie exactement le gazon local existant, 40 pixels plus haut et à gauche. Les autres touffes et la maison restent visibles ; aucun dessin synthétique ni aplat ne remplace l'herbe.
- Au bord de la rivière sud-est, quatre pistes de falaise isolées ont été enlevées. Elles formaient un fragment coupé à côté d'un arbre. Les pistes de l'arbre, la rive et la rivière animée sont conservées.

Les dix variantes partagent les mêmes corrections ; aucune collision, aucun personnage, objet, escalier ou arbre de bordure n'a été modifié. Les données du manifeste permettent de reconstituer les cartes d'avant cette passe, et le test `test_reverie_habitat_sud.py` contrôle les pixels d'origine, les décors, les quatre suppressions et les empreintes des dix cartes. Le rendu statique et les tests ne remplacent pas une partie dans le moteur.
