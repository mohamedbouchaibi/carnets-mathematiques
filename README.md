# Carnets mathématiques

*Structures, obstructions et exemples*

**À lire ici : https://mohamedbouchaibi.github.io/carnets-mathematiques/**

Mes carnets. Cinq livres de résultats, de contre-exemples et de questions ouvertes, autour d'une question : quelles données déterminent une structure, et sous quelles contraintes peut-on la réaliser ?

1. L'infini et la construction
2. La forme de l'obstruction
3. L'unique et le naturel
4. La géométrie de l'information
5. L'énergie, le temps et l'oubli

Le site reprend tout le texte, chapitre par chapitre, avec les renvois cliquables et la liste des 275 énoncés. Le PDF est sur le site et dans `carnets/`.

Les démonstrations sont à lire sous leurs hypothèses, et les arguments de rigidité du chapitre 4 attendent encore une vérification indépendante. Si tu trouves une erreur, ouvre une issue avec le numéro de l'énoncé.

## Dans le dépôt

- `carnets/` : la source LaTeX et le PDF
- `certificats/` : les scripts de vérification cités dans le texte et leurs données. Ils tournent à chaque modification et doivent retrouver exactement les mêmes `.json`.
- `notes/` : des résultats sortis du carnet, en anglais. Pour l'instant `notes/rogers`, le chapitre 10 (réponse à une question de Rogers sur MathOverflow)
- `tools/` : ce qui fabrique le site à partir du `.tex`

Pour compiler : `pdflatex carnets_mathematiques_edition_augmentee.tex` (deux fois), avec les fichiers de `certificats/` dans le même dossier pour qu'ils soient joints au PDF.
