# Carnets mathématiques — Structures, obstructions et exemples

*Mohamed Rayan Bouchaibi — édition augmentée (décembre 2026)*

> Une question relie les cinq livres : quelles données déterminent une structure, et sous quelles contraintes peut-on la réaliser ?
> — *Note au lecteur*

Ce dépôt rassemble mes carnets de recherche : des résultats, des **contre-exemples** et des questions encore ouvertes, en théorie des catégories, théorie des ensembles (ordinaux et cardinaux), anneaux de fusion, rang non commutatif, polynômes orthogonaux, information quantique et thermodynamique. Le fil conducteur est l’obstruction : une condition nécessaire qui ne suffit pas, une unicité qui ne force pas la structure attendue, une réalisation qui exige une dimension, une phase ou une énergie de plus.

*In English:* a research notebook (in French, 247 pages) of results, counterexamples and open questions organised around one question: which data determine a structure, and under which constraints can it be realised? The PDF and its LaTeX source are the reference text; the Markdown files index it.

## Contenu

| Fichier | Rôle |
|---|---|
| [`carnets/Carnets_mathematiques_edition_augmentee.pdf`](carnets/Carnets_mathematiques_edition_augmentee.pdf) | Le texte de référence (pdfLaTeX, 247 pages) |
| [`carnets/carnets_mathematiques_edition_augmentee.tex`](carnets/carnets_mathematiques_edition_augmentee.tex) | La source LaTeX (un seul fichier, bibliographie incluse) |
| [`SOMMAIRE.md`](SOMMAIRE.md) | Table des matières complète, avec liens vers les pages du PDF |
| [`CONTRE-EXEMPLES.md`](CONTRE-EXEMPLES.md) | Les contre-exemples, séparations et obstructions, puis les questions ouvertes |
| [`ENONCES.md`](ENONCES.md) | Tous les énoncés numérotés (théorèmes, propositions, lemmes, …) par chapitre |
| [`tools/build_index.py`](tools/build_index.py) | Régénère les trois index à partir du PDF |

## Les cinq livres

| Livre | Titre | Épigraphe | Chapitres |
|---|---|---|---|
| I | L’infini et la construction | « La taille ne se réduit pas à un nombre : elle règle les opérations dont une construction peut être faite. » | 1 |
| II | La forme de l’obstruction | « Des marginales aux phases, des identités aux rangs, de la rigidité à la positivité : les conditions nécessaires deviennent des instruments de séparation. » | 2–5 |
| III | L’unique et le naturel | « Il ne suffit pas de connaître les objets ; il faut déterminer les passages, les cohérences et les invariants qui permettent de les reconnaître. » | 6–12 |
| IV | La géométrie de l’information | « Une loi observable admet plusieurs réalisations. Les dimensions, les supports, les phases et les retours distinguent leurs possibilités. » | 13–20 |
| V | L’énergie, le temps et l’oubli | « Sous une loi de conservation, le coût d’une réalisation change de nature : l’énergie et la finitude imposent des contraintes nouvelles. » | 21–23 |

Deux annexes (A : compléments algébriques et certificats ; B : explorations et contre-épreuves) rassemblent les calculs.

## Parcours de lecture

Repris de la *Note au lecteur* :

- **I. De la taille au rang de génération.** La question de l’existence d’une construction devient celle de son nombre d’étapes (chapitre 1).
- **II. Des masses aux phases.** Une condition de couplage (théorème 2.2) ne doit pas être confondue avec une réalisation unitaire. Les matrices de moments signés rendent également visible l’obstruction à une représentation positive (théorème 5.10).
- **III. De l’unicité à l’identité.** Le contre-exemple 7.1 sépare naturalité et cartésianité. Les théorèmes 12.1 et 12.3 confrontent l’identité algébrique aux invariants d’une porte quantique.
- **IV. De la loi à sa mémoire.** Le théorème 13.8 sépare le coût de la réalisation d’une loi produit de celui d’une dynamique tensorielle fixée. Le théorème 14.1 étudie l’effet arithmétique d’un facteur uniforme.
- **V. De la mémoire au réservoir.** Le théorème 21.2 isole le coût de cohérence ; les théorèmes 22.1 et 22.4 imposent des contraintes de dimension et de largeur spectrale lorsque les opérations sont soumises aux hypothèses thermiques indiquées.

## Statut des résultats

Les résultats empruntés à la littérature sont cités ; les démonstrations proposées ici et les arguments conditionnels doivent être lus sous leurs hypothèses respectives, et leur nouveauté historique n’est pas tenue pour acquise. Les arguments catégoriques de rigidité (chapitre 4, notamment le théorème 4.2, « énoncé soumis à vérification ») appellent une vérification indépendante ; les résultats scalaires qui en sont séparés ont une portée propre. Les corrections et contre-épreuves sont bienvenues : ouvrez une *issue* en citant le numéro de l’énoncé et la page.

## Régénérer les index

```bash
python3 -m pip install pypdf
python3 tools/build_index.py carnets/Carnets_mathematiques_edition_augmentee.pdf
```

Le script n’extrait que les numéros, les titres et les pages, jamais le texte des énoncés : les formules extraites d’un PDF sont trop altérées pour être citées fidèlement. Pour citer un énoncé avec ses formules, partir de la source LaTeX.

## Compiler

```bash
cd carnets
pdflatex carnets_mathematiques_edition_augmentee.tex
pdflatex carnets_mathematiques_edition_augmentee.tex
```

Deux passes suffisent pour la table des matières et les renvois ; aucune image ni fichier externe n’est nécessaire.
