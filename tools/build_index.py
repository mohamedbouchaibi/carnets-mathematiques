"""Regenerate SOMMAIRE.md, ENONCES.md and CONTRE-EXEMPLES.md from the notebook PDF.

Usage: python tools/build_index.py carnets/Carnets_mathematiques_edition_augmentee.pdf
Requires: pypdf. Only titles, numbers and pages are extracted; no statement text.
"""
import re, sys, pathlib, unicodedata
import pypdf

PDF = pathlib.Path(sys.argv[1])
ROOT = pathlib.Path(__file__).resolve().parent.parent
REL = PDF.resolve().relative_to(ROOT).as_posix()
OFFSET = 9  # printed (arabic) page n is PDF page n + 9

# pypdf drops spaces in a few headings; spacing restored by hand (wording unchanged).
TITLE_FIX = {
    ("Théorème", "1.8"): "Absence de quotient constant entre deux sommes de systèmes pro-nuls",
    ("Théorème", "2.14"): "Équivalence du couplage et des inégalités scalaires",
    ("Lemme", "16.1"): "Extraction d’une mémoire pure",
}
KINDS = "Théorème|Proposition|Lemme|Corollaire|Définition|Exemple|Remarque|Question|Conjecture|Problème"
COUNTER = re.compile(r"contre-exemple|séparation|sépare|incomparabilit|obstruction|exclusion|impossib|absence|ne force pas|n’est pas|ne suffit pas|rupture|nécessité des phases", re.I)
OPEN = re.compile(r"^questions|pistes|encore indécis|ouvertes|subsistent|problèmes de croissance|problème inverse", re.I)
NOT_COUNTER = re.compile(r"séparation des supports", re.I)

pages = [p.extract_text() or "" for p in pypdf.PdfReader(PDF).pages]
ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii"]
link = lambda pdfp: f"[p. {pdfp - OFFSET if pdfp > OFFSET else ROMAN[pdfp - 1]}]({REL}#page={pdfp})"

# ---- table of contents (PDF pages 2-7) ----
toc = []
for t in pages[1:7]:
    for line in t.splitlines():
        line = re.sub(r"(\s*\.\s*){2,}", " ", line).strip().rstrip(".").strip()
        m = re.fullmatch(r"(.+?)\s+([0-9]+|[ivx]+)", line)
        if not m or line.startswith("Carnets mathématiques"):
            continue
        label, pg = m.group(1), m.group(2)
        if re.fullmatch(r"[IV]+ .+", label): kind = "book"
        elif re.fullmatch(r"[0-9]+ .+|[AB] .+", label): kind = "chapter"
        elif re.fullmatch(r"([0-9]+|[AB])\.[0-9]+ .+", label): kind = "section"
        else: kind = "other"
        roman = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8}
        toc.append((kind, label, int(pg) + OFFSET if pg.isdigit() else roman[pg] + 1))

def anchor(pdfp, pg=None):
    return link(pdfp) if pdfp else ""

out = ["# Sommaire", "", f"Table des matières des *Carnets mathématiques* ([PDF]({REL})), avec les numéros de page imprimés ; chaque lien ouvre la page correspondante du PDF.", ""]
for kind, label, pdfp in toc:
    if kind == "book":
        n, name = label.split(" ", 1)
        out += ["", f"## Livre {n} — {name}  {anchor(pdfp)}", ""]
    elif kind == "chapter":
        n, name = label.split(" ", 1)
        out += ["", f"### {'Annexe' if n.isalpha() else 'Chapitre'} {n} — {name}  {anchor(pdfp)}", ""]
    elif kind == "section":
        out.append(f"- {label} — {anchor(pdfp)}")
    else:
        out.append(f"- *{label}* — {anchor(pdfp)}")
(ROOT / "SOMMAIRE.md").write_text("\n".join(out).replace("\n\n\n", "\n\n") + "\n")

# ---- numbered statements ----
pat = re.compile(rf"(?m)^({KINDS})\s*([0-9]+|[AB])\.([0-9]+)\s*(\((?:[^()]|\([^()]*\))*\))?")
entries = []
for i, t in enumerate(pages):
    flat = re.sub(r"-\n", "", t)
    for m in pat.finditer(flat):
        kind, num = m.group(1), f"{m.group(2)}.{m.group(3)}"
        title = " ".join(m.group(4)[1:-1].split()) if m.group(4) else ""
        title = TITLE_FIX.get((kind, num), title)
        entries.append((kind, num, title, i + 1))
chapters = {lab.split(" ", 1)[0]: lab for k, lab, _ in toc if k == "chapter"}
key = lambda n: (n.split(".")[0].isalpha(), int(n.split(".")[0]) if n.split(".")[0].isdigit() else ord(n[0]), int(n.split(".")[1]))
entries.sort(key=lambda e: key(e[1]))

out = ["# Énoncés numérotés", "", "Liste générée automatiquement (`tools/build_index.py`) de tous les énoncés numérotés du PDF : numéro, type, titre tel qu’il figure dans le texte, page. Les énoncés eux-mêmes sont à lire dans le PDF.", ""]
cur = None
for kind, num, title, pdfp in entries:
    ch = num.split(".")[0]
    if ch != cur:
        cur = ch
        lab = chapters.get(ch, ch).split(" ", 1)
        out += ["", f"## {'Annexe' if ch.isalpha() else 'Chapitre'} {ch} — {lab[-1]}", "", "| N° | Type | Titre | Page |", "|---|---|---|---|"]
    out.append(f"| {num} | {kind} | {title or '—'} | {link(pdfp)} |")
(ROOT / "ENONCES.md").write_text("\n".join(out) + "\n")

# ---- counterexamples / obstructions and open questions ----
out = ["# Contre-exemples, séparations et questions ouvertes", "",
       "Sélection générée automatiquement (`tools/build_index.py`) par mots-clés dans les **titres** du carnet (contre-exemple, séparation, obstruction, exclusion, impossibilité, …). Elle peut omettre un contre-exemple dont le titre ne le dit pas : le théorème 7.1, par exemple, est sans titre mais la *Note au lecteur* l’appelle « le contre-exemple 7.1 » ; il est ajouté à la main.", "",
       "## Sections", "", "| Section | Page |", "|---|---|"]
for kind, label, pdfp in toc:
    if kind == "section" and COUNTER.search(label) and not NOT_COUNTER.search(label):
        out.append(f"| {label} | {link(pdfp)} |")
out += ["", "## Énoncés", "", "| N° | Type | Titre | Page |", "|---|---|---|---|"]
for kind, num, title, pdfp in entries:
    if (COUNTER.search(title) and not NOT_COUNTER.search(title)) or (kind, num) == ("Théorème", "7.1"):
        t = title or "— (« le contre-exemple 7.1 », Note au lecteur)"
        out.append(f"| {num} | {kind} | {t} | {link(pdfp)} |")
out += ["", "## Questions ouvertes", "", "| Référence | Titre | Page |", "|---|---|---|"]
for kind, num, title, pdfp in entries:
    if kind in ("Question", "Conjecture", "Problème"):
        out.append(f"| {kind} {num} | {title or '—'} | {link(pdfp)} |")
for kind, label, pdfp in toc:
    if kind == "section" and OPEN.search(label):
        out.append(f"| Section {label.split(' ', 1)[0]} | {label.split(' ', 1)[1]} | {link(pdfp)} |")
(ROOT / "CONTRE-EXEMPLES.md").write_text("\n".join(out) + "\n")
print(f"{len(toc)} TOC lines, {len(entries)} statements")
