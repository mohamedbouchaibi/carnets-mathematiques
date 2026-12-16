# Certificats

Les quinze fichiers joints au PDF (annexe A), sortis tels quels. Les scripts vérifient leurs calculs avec des `assert` et reconstruisent les `.json` sans les lire. Le workflow `certificats` les relance à chaque modification et vérifie que les `.json` sortent identiques.

Leur portée est celle de l'annexe A : ils ne prouvent pas les autres chapitres.

- `certificat_fusion.py` → `couplages_exacts.json`, `certificats_quadratiques.json`, `bilan_exact.json`
- `certificat_positions.py`
- `mineurs.py` → `mineurs.json`
- `certificat_complements.py` → `couplages_rang3.json`, `rangs_projectifs.json`
- `certificat_fini.py`
- `controle_geometrie_reelle.py` (joint à la fin du chapitre 19)
- `controle_rayons_ponderes.py` (joint à la fin du chapitre 20)
- `certificat_bordure_impaire.py` (joint au chapitre 2 ; il n'utilise que mpmath)
- `certificat_congruents.py` (joint au chapitre sur les nombres congruents ; Python seul)

Python 3.10 ou plus, sans `-O` :

```bash
pip install sympy numpy
cd certificats
for s in *.py; do python "$s"; done
```
