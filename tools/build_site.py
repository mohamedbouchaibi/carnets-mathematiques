#!/usr/bin/env python3
"""Build the website from the LaTeX source.

    python3 tools/build_site.py --tex carnets/carnets_mathematiques_edition_augmentee.tex \
        --aux build/carnet.aux --pdf build/carnet.pdf --out _site

Needs pandoc on the PATH (or $PANDOC) and pypdf. The .aux and .pdf come from a
pdflatex run on the same source: they give every number (theorems, sections,
equations, citations) and the PDF page of each statement.
"""
import argparse, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/mrb-eel/carnets-mathematiques"

ENVS = {"theorem": "Théorème", "proposition": "Proposition", "lemma": "Lemme",
        "corollary": "Corollaire", "conjecture": "Conjecture", "definition": "Définition",
        "remark": "Remarque", "example": "Exemple", "question": "Question"}
ITALIC = {"theorem", "proposition", "lemma", "corollary", "conjecture"}
MATH_ENVS = ("equation", "align", "gather", "multline", "flalign", "alignat")
# words in a statement title that mark a counterexample, a separation or an obstruction
COUNTER = re.compile(r"contre-exemple|séparation stricte|séparation exponentielle|incomparabilit|"
                     r"obstruction|exclusion|impossib|absence|ne force pas|n.est pas|ne suffit pas|"
                     r"rupture", re.I)


# ---------------------------------------------------------------- small TeX helpers

def group(s, i, open_="{", close="}"):
    """s[i] == open_; return (content, index after the matching close)."""
    assert s[i] == open_, (s[i:i + 40], open_)
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("unbalanced group near: " + s[i:i + 80])


def skip_ws(s, i):
    while i < len(s) and s[i] in " \t\n":
        i += 1
    return i


def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def roman(n):
    return ["", "I", "II", "III", "IV", "V", "VI"][n]


# ---------------------------------------------------------------- .aux

def read_aux(path):
    labels, cites = {}, {}
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if line.startswith("\\newlabel{"):
            name, k = group(line, len("\\newlabel"))
            k = skip_ws(line, k)
            body, _ = group(line, k)
            parts, j = [], 0
            while j < len(body) and len(parts) < 2:
                j = skip_ws(body, j)
                if j < len(body) and body[j] == "{":
                    p, j = group(body, j)
                    parts.append(p)
                else:
                    break
            if len(parts) == 2:
                labels[name] = (parts[0], parts[1])
        elif line.startswith("\\bibcite{"):
            name, k = group(line, len("\\bibcite"))
            num, _ = group(line, k)
            cites[name] = num
    return labels, cites


def pdf_page_index(pdf):
    """printed page label -> 1-based index in the PDF."""
    import pypdf
    r = pypdf.PdfReader(pdf)
    out = {}
    for i, lab in enumerate(r.page_labels):
        out.setdefault(lab, i + 1)
    return out, len(r.pages)


# ---------------------------------------------------------------- picture -> svg

def picture_svg(src):
    """The two drawings of the notebook use \\put, \\multiput, \\line, \\vector,
    \\circle, \\circle* and \\makebox only."""
    w, h = map(float, re.match(r"\s*\(([\d.]+),([\d.]+)\)", src).groups())
    k = 4.0
    els = []

    def obj(x, y, cmd):
        m = re.match(r"\\(line|vector)\((-?\d+),(-?\d+)\)\{([\d.]+)\}", cmd)
        if m:
            dx, dy, L = int(m[2]), int(m[3]), float(m[4])
            if dx == 0:
                x2, y2 = x, y + (L if dy > 0 else -L)
            else:
                x2, y2 = x + (L if dx > 0 else -L), y + L * dy / abs(dx)
            marker = ' marker-end="url(#arrow)"' if m[1] == "vector" else ""
            els.append(f'<line x1="{x*k}" y1="{(h-y)*k}" x2="{x2*k}" y2="{(h-y2)*k}"{marker}/>')
            return
        m = re.match(r"\\circle(\*?)\{([\d.]+)\}", cmd)
        if m:
            fill = "currentColor" if m[1] else "none"
            els.append(f'<circle cx="{x*k}" cy="{(h-y)*k}" r="{float(m[2])/2*k}" fill="{fill}"/>')
            return
        m = re.match(r"\\makebox\(([\d.]+),([\d.]+)\)(?:\[(\w)\])?\{(?:\\small\s*)?(.*)\}$", cmd)
        if m:
            anchor = "start" if m[3] == "l" else "middle"
            bx = x if m[3] == "l" else x + float(m[1]) / 2
            els.append(f'<text x="{bx*k}" y="{(h-y)*k}" text-anchor="{anchor}" '
                       f'dominant-baseline="central">{html.escape(m[4])}</text>')
            return
        raise ValueError("picture command not handled: " + cmd)

    for m in re.finditer(r"\\put\((-?[\d.]+),(-?[\d.]+)\)(\{(?:[^{}]|\{[^{}]*\}|\{(?:[^{}]|\{[^{}]*\})*\})*\})", src):
        x, y = float(m[1]), float(m[2])
        obj(x, y, m[3][1:-1].strip())
    for m in re.finditer(r"\\multiput\((-?[\d.]+),(-?[\d.]+)\)\((-?[\d.]+),(-?[\d.]+)\)\{(\d+)\}(\{(?:[^{}]|\{[^{}]*\})*\})", src):
        x, y, dx, dy, n = float(m[1]), float(m[2]), float(m[3]), float(m[4]), int(m[5])
        for t in range(n):
            obj(x + t * dx, y + t * dy, m[6][1:-1].strip())
    return (f'<svg class="picture" viewBox="-8 -8 {w*k+16} {h*k+16}" width="{(w*k+16)*1.1:.0f}" '
            f'role="img" stroke="currentColor" stroke-width="1.4" font-size="15">'
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>'
            + "".join(els) + "</svg>")


# ---------------------------------------------------------------- split the document

class Doc:
    pass


def split(tex):
    pre, body = tex.split("\\begin{document}", 1)
    body = body.split("\\end{document}", 1)[0]
    body = body[body.index("\\tableofcontents") + len("\\tableofcontents"):]

    # macro definitions: preamble ones that matter for content, and the \Ouverture* ones
    defs = []
    for m in re.finditer(r"^\\newcommand\{\\(\w+)\}.*$", pre, re.M):
        if m[1] not in {"Livre", "Interlude", "JoindreCertificat", "symbf"}:
            defs.append(m[0])
    defs.append(r"\newcommand{\symbf}[1]{\boldsymbol{#1}}")
    i = 0
    while True:
        m = re.compile(r"\\newcommand\{\\(Ouverture\w+)\}").search(body, i)
        if not m:
            break
        k = body.index("{", m.end())
        content, end = group(body, k)
        defs.append(f"\\newcommand{{\\{m[1]}}}{{{content}}}")
        body = body[:m.start()] + body[end:]
        i = m.start()

    # cut points
    cut = re.compile(r"\\chapter\*?\{|\\Livre\{|\\appendix\b|\\begin\{thebibliography\}")
    pieces, pos = [], []
    for m in cut.finditer(body):
        pos.append(m.start())
    pos.append(len(body))
    chunks = [body[a:b] for a, b in zip(pos, pos[1:])]
    return defs, chunks


# ---------------------------------------------------------------- per-chunk LaTeX rewriting

class Rewriter:
    def __init__(self, labels, cites, label_page):
        self.labels, self.cites, self.label_page = labels, cites, label_page
        self.statements = []   # dicts
        self.chapter = None    # "7" or "A"
        self.counter = 0
        self.eq = 0
        self.sec = 0
        self.subsec = 0
        self.problems = []

    def href(self, label, text):
        page = self.label_page.get(label)
        if page is None:
            self.problems.append("unknown label " + label)
            return text
        if label in self.chapter_labels:
            return f"\\href{{{page}}}{{{text}}}"
        return f"\\href{{{page}\\#{label}}}{{{text}}}"

    def refs(self, s):
        def ref(m):
            lab = m[2]
            if lab not in self.labels:
                self.problems.append("undefined ref " + lab)
                return "??"
            num = self.labels[lab][0]
            if m[1] == "eqref":
                return "(" + self.href(lab, num) + ")"
            return self.href(lab, num)
        s = re.sub(r"\\(ref|eqref)\{([^}]*)\}", ref, s)
        s = re.sub(r"\\pageref\{([^}]*)\}", lambda m: self.labels.get(m[1], ("", "?"))[1], s)

        def cite(m):
            opt, keys = m[1], m[2]
            parts = []
            for key in [k.strip() for k in keys.split(",")]:
                n = self.cites.get(key)
                if n is None:
                    self.problems.append("unknown citation " + key)
                    n = "?"
                parts.append(f"\\href{{bibliographie.html\\#cite-{key}}}{{{n}}}")
            inner = ", ".join(parts)
            if opt:
                inner += ", " + opt
            return "[" + inner + "]"
        s = re.sub(r"\\cite(?:\[([^\]]*)\])?\{([^}]*)\}", cite, s)
        return s

    def math_numbers(self, s):
        """Number display equations as LaTeX does (equation counter reset per chapter):
        a labelled row gets \\tag{number from the .aux}, every numbered row moves the
        counter, and environments become starred so MathJax adds nothing itself."""
        out, i = [], 0
        pat = re.compile(r"\\begin\{(" + "|".join(MATH_ENVS) + r")(\*?)\}")
        while True:
            m = pat.search(s, i)
            if not m:
                out.append(s[i:])
                break
            out.append(s[i:m.start()])
            env, star = m[1], m[2]
            end_tag = f"\\end{{{env}{star}}}"
            e = s.index(end_tag, m.end())
            inner = s[m.end():e]
            anchors = []
            if env in ("equation", "multline"):
                rows = [inner]
            else:
                rows = split_rows(inner)
            new_rows = []
            for row in rows:
                labs = re.findall(r"\\label\{([^}]*)\}", row)
                row = re.sub(r"\\label\{[^}]*\}", "", row)
                has_tag = "\\tag" in row
                skip = bool(re.search(r"\\(nonumber|notag)\b", row))
                row = re.sub(r"\\(nonumber|notag)\b", "", row)
                if not star and not skip and not has_tag:
                    self.eq += 1
                    num = f"{self.chapter}.{self.eq}"
                    for lab in labs:
                        want = self.labels.get(lab, (None,))[0]
                        if want and want != num:
                            self.problems.append(f"equation {lab}: counted {num}, aux says {want}")
                            num = want
                    if labs or True:
                        row = row.rstrip() + f" \\tag{{{num}}}"
                for lab in labs:
                    anchors.append(lab)
                    if star or skip:
                        self.problems.append("label on unnumbered row " + lab)
                new_rows.append(row)
            inner = "\\\\".join(new_rows)
            anchor_tex = "".join(f"\\hypertarget{{{a}}}{{}}" for a in anchors)
            out.append(f"{anchor_tex}\\begin{{{env}*}}{inner}\\end{{{env}*}}")
            i = e + len(end_tag)
        return "".join(out)

    def sections(self, s):
        def sec(m):
            kind, star = m[1], m[2]
            k = m.end()
            short = None
            if s_[k] == "[":
                short, k = group(s_, k, "[", "]")
            title, k2 = group(s_, k)
            self._consumed = k2
            if star:
                return f"\\{kind}*{{{title}}}"
            if kind == "section":
                self.sec += 1
                self.subsec = 0
                num = f"{self.chapter}.{self.sec}"
                self.sections_list.append((num, title))
            else:
                self.subsec += 1
                num = f"{self.chapter}.{self.sec}.{self.subsec}"
            return f"\\{kind}{{ZZSEC{num}ZZ {title}}}"
        out, i = [], 0
        pat = re.compile(r"\\(section|subsection)(\*?)(?=[\[{])")
        s_ = s
        while True:
            m = pat.search(s_, i)
            if not m:
                out.append(s_[i:])
                break
            out.append(s_[i:m.start()])
            out.append(sec(m))
            i = self._consumed
        return "".join(out)

    def theorems(self, s, page_name):
        out, i = [], 0
        pat = re.compile(r"\\begin\{(" + "|".join(ENVS) + r")\}")
        while True:
            m = pat.search(s, i)
            if not m:
                out.append(s[i:])
                break
            out.append(s[i:m.start()])
            env = m[1]
            k = m.end()
            title = None
            k2 = skip_ws(s, k)
            if k2 < len(s) and s[k2] == "[":
                title, k = group(s, k2, "[", "]")
            end_tag = f"\\end{{{env}}}"
            e = s.index(end_tag, k)
            inner = s[k:e]
            outside = re.sub(r"\\begin\{(" + "|".join(MATH_ENVS) + r")\*?\}.*?\\end\{\1\*?\}", "", inner, flags=re.S)
            outside = re.sub(r"\\begin\{(enumerate|itemize|description)\}.*?\\end\{\1\}", "", outside, flags=re.S)
            labs = re.findall(r"\\label\{([^}]*)\}", outside)
            for lab in labs:
                inner = inner.replace("\\label{" + lab + "}", "", 1)
            self.counter += 1
            num = f"{self.chapter}.{self.counter}"
            for lab in labs:
                want = self.labels.get(lab, (None,))[0]
                if want and want != num:
                    self.problems.append(f"{env} {lab}: counted {num}, aux says {want}")
                    num = want
            idx = len(self.statements)
            sid = labs[0] if labs else f"enonce-{num}"
            self.statements.append(dict(idx=idx, env=env, kind=ENVS[env], num=num, title_tex=title,
                                        id=sid, labels=labs, page_name=page_name, chapter=self.chapter,
                                        body_tex=inner))
            head = f"\\textbf{{{ENVS[env]} {num}}}"
            if title:
                head += f" ({title})"
            head = "ZZH " + head + ". ZZEH"
            style = "plain" if env in ITALIC else "upright"
            out.append(f"\\begin{{thm}}ZZSTMT{idx}ZZ {head} {inner}\\end{{thm}}")
            i = e + len(end_tag)
        return "".join(out)

    def misc(self, s):
        s = re.sub(r"\\(needspace|vspace\*?|hspace\*?)\{[^}]*\}", "", s)
        s = re.sub(r"\\(phantomsection|clearpage|newpage|noindent|smallskip|medskip|bigskip)\b", "", s)
        s = re.sub(r"\\addcontentsline\{[^}]*\}\{[^}]*\}\{(?:[^{}]|\{[^{}]*\})*\}", "", s)
        s = re.sub(r"\\JoindreCertificat\{([^}]*)\}",
                   lambda m: f"\\begin{{certificat}}\\href{{{REPO}/blob/main/certificats/{m[1]}}}{{\\texttt{{{m[1]}}}}}\\end{{certificat}}", s)
        s = re.sub(r"\\begin\{samepage\}|\\end\{samepage\}", "", s)
        pics = []

        def pic(m):
            pics.append(picture_svg(m[1]))
            return f"\n\nZZPIC{len(self.pictures) + len(pics) - 1}ZZ\n\n"
        s = re.sub(r"(?:\\setlength\{\\unitlength\}\{[^}]*\}\s*)?\\begin\{picture\}(.*?)\\end\{picture\}", pic, s, flags=re.S)
        self.pictures.extend(pics)
        return s


def split_rows(s):
    """Split an align body on top-level \\\\ (not inside braces or nested environments)."""
    rows, depth, env, start, i = [], 0, 0, 0, 0
    while i < len(s):
        if s.startswith("\\begin{", i):
            env += 1
        elif s.startswith("\\end{", i):
            env -= 1
        c = s[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif s.startswith("\\\\", i):
            if depth == 0 and env == 0:
                rows.append(s[start:i])
                i += 2
                start = i
                continue
            i += 2
            continue
        elif c == "\\":
            i += 2
            continue
        i += 1
    rows.append(s[start:])
    if len(rows) > 1 and not rows[-1].strip():
        rows.pop()
        rows[-1] = rows[-1]
    return rows


# ---------------------------------------------------------------- pandoc

def pandoc(tex, defs):
    exe = os.environ.get("PANDOC", "pandoc")
    src = "\n".join(defs) + "\n" + tex
    r = subprocess.run([exe, "-f", "latex", "-t", "html5", "--mathjax", "--wrap=none",
                        "--shift-heading-level-by=1"],
                       input=src, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    for line in r.stderr.splitlines():
        print("pandoc:", line, file=sys.stderr)
    return r.stdout


def post(htm, rw):
    def stmt(m):
        st = rw.statements[int(m[1])]
        cls = "statement " + st["env"] + (" italic" if st["env"] in ITALIC else "")
        pg = st.get("pdf")
        link = (f'<a class="pdfpage" href="carnet.pdf#page={pg}" title="ouvrir dans le PDF">p.\u00a0{st["page"]}</a>'
                if pg else "")
        extra = "".join(f'<span id="{html.escape(l)}"></span>' for l in st["labels"][1:])
        return f'<div class="{cls}" id="{html.escape(st["id"])}">{link}{extra}<p>'
    htm = re.sub(r'<div class="thm">\s*<p>ZZSTMT(\d+)ZZ\s*', stmt, htm)
    htm = re.sub(r"<p>ZZPIC(\d+)ZZ</p>", lambda m: f'<figure>{rw.pictures[int(m[1])]}</figure>', htm)
    htm = htm.replace("<em>Proof.</em>", "<em>Démonstration.</em>")
    htm = re.sub(r"ZZH\s*", '<span class="shead">', htm)
    htm = re.sub(r"\s*ZZEH\s*", "</span> ", htm)
    htm = re.sub(r'<div id="([^"]+)">\s*</div>', r'<span class="anchor" id="\1"></span>', htm)
    assert "ZZSTMT" not in htm and "ZZPIC" not in htm
    # the continuation header of a longtable ("... (suite)") only makes sense on paper
    htm = re.sub(r"<tr[^>]*>(?:(?!</tr>).)*\(suite\)(?:(?!</tr>).)*</tr>\s*", "", htm, flags=re.S)
    # the list of attached files in annexe A: link each one
    htm = re.sub(r"(?<=[>\n])(\w+\.(?:py|json))(?=<br />|</p>)",
                 lambda m: f'<a href="{REPO}/blob/main/certificats/{m[1]}"><code>{m[1]}</code></a>', htm)
    return htm


# ---------------------------------------------------------------- templates

def page(title, body, nav, toc_html="", prevnext=("", ""), cls=""):
    tpl = (HERE / "site" / "page.html").read_text(encoding="utf-8")
    prev, nxt = prevnext
    pn = ""
    if prev or nxt:
        pn = f'<nav class="prevnext">{prev}{nxt}</nav>'
    return (tpl.replace("{{title}}", html.escape(title))
               .replace("{{nav}}", nav)
               .replace("{{toc}}", toc_html)
               .replace("{{body}}", body)
               .replace("{{prevnext}}", pn)
               .replace("{{class}}", cls)
               .replace("{{repo}}", REPO))


def tex_inline(s):
    """Tiny TeX-to-text for titles in menus."""
    s = s.replace("---", "—").replace("--", "–").replace("~", "\u00a0").replace("'", "’")
    s = re.sub(r"\\'e", "é", s); s = re.sub(r"\\`e", "è", s); s = re.sub(r"\\`a", "à", s)
    s = re.sub(r"\\\^o", "ô", s); s = re.sub(r"\\\^e", "ê", s); s = re.sub(r"\\\^i", "î", s)
    s = re.sub(r"\\\^u", "û", s); s = re.sub(r"\\'E", "É", s)
    return s


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    tex = strip_comments(Path(a.tex).read_text(encoding="utf-8"))
    assert not re.search(r"ZZ(H|EH|STMT|SEC|PIC|BIB|T\d)", tex), "marker text found in the source"
    labels, cites = read_aux(a.aux)
    page_index, npages = pdf_page_index(a.pdf)
    defs, chunks = split(tex)

    # ---- describe every chunk
    pages, book = [], 0
    for ch in chunks:
        if ch.startswith("\\Livre"):
            t, k = group(ch, len("\\Livre"))
            ep, k = group(ch, k)
            book += 1
            pages.append(dict(kind="book", n=book, title=t, epigraph=ep, rest=ch[k:]))
        elif ch.startswith("\\appendix"):
            pages.append(dict(kind="appendix-mark", rest=ch[len("\\appendix"):]))
        elif ch.startswith("\\begin{thebibliography}"):
            pages.append(dict(kind="bib", rest=ch))
        else:
            star = ch.startswith("\\chapter*")
            k = ch.index("{")
            t, k = group(ch, k)
            pages.append(dict(kind="front" if star else "chapter", title=t, rest=ch[k:]))
    # numbering and file names
    chap, appendix, cur_book = 0, False, 0
    for p in pages:
        if p["kind"] == "book":
            cur_book = p["n"]
            p["file"] = f"livre-{roman(p['n']).lower()}.html"
        elif p["kind"] == "appendix-mark":
            appendix = True
        elif p["kind"] == "chapter":
            if appendix:
                p["num"] = "AB"[sum(1 for q in pages if q.get("num") in ("A", "B"))]
                p["file"] = f"annexe-{p['num'].lower()}.html"
            else:
                chap += 1
                p["num"] = str(chap)
                p["file"] = f"chapitre-{chap:02d}.html"
            p["book"] = None if appendix else cur_book
        elif p["kind"] == "front":
            slug = re.sub(r"[^a-z0-9]+", "-", tex_inline(p["title"]).lower()
                          .translate(str.maketrans("àâéèêëîïôûùç’'", "aaeeeeiiouuc--"))).strip("-")
            p["file"] = slug + ".html"
        elif p["kind"] == "bib":
            p["file"] = "bibliographie.html"
            p["title"] = "Bibliographie"

    # which page holds each label
    label_page = {}
    for p in pages:
        if "file" in p:
            for lab in re.findall(r"\\label\{([^}]*)\}", p.get("rest", "")):
                label_page[lab] = p["file"]
            if p["kind"] == "chapter":
                for lab in re.findall(r"\\label\{([^}]*)\}", p["rest"][:300]):
                    label_page[lab] = p["file"]

    rw = Rewriter(labels, cites, label_page)
    rw.chapter_labels = set()
    for p in pages:
        if p["kind"] == "chapter":
            lead = re.match(r"^\s*((?:\\label\{[^}]*\}\s*)+)", p["rest"])
            if lead:
                rw.chapter_labels.update(re.findall(r"\\label\{([^}]*)\}", lead[1]))
    rw.pictures = []
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    # ---- convert
    bib_entries = []
    for p in pages:
        if p["kind"] in ("book", "appendix-mark"):
            p["html"] = ""
            continue
        s = p["rest"]
        if p["kind"] == "bib":
            items = re.split(r"\\bibitem\{([^}]*)\}", s.split("\\end{thebibliography}")[0])[1:]
            parts = []
            for key, txt in zip(items[::2], items[1::2]):
                bib_entries.append(key)
                parts.append(f"\\begin{{bibentry}}ZZBIB{key}ZZ {rw.refs(txt.strip())}\\end{{bibentry}}")
            htm = pandoc("\n\n".join(parts), defs)
            htm = re.sub(r'<div class="bibentry">\s*<p>ZZBIB(.*?)ZZ\s*',
                         lambda m: f'<div class="bibentry" id="cite-{m[1]}"><span class="bibnum">[{cites.get(m[1], "?")}]</span><p>', htm)
            p["html"] = htm
            continue
        if p["kind"] == "chapter":
            rw.chapter, rw.counter, rw.eq, rw.sec = p["num"], 0, 0, 0
        else:
            rw.chapter = None
        rw.sections_list = []
        first = len(rw.statements)
        s = re.sub(r"^\s*(\\label\{[^}]*\}\s*)+", "", s)
        s = rw.misc(s)
        if p["kind"] == "chapter":
            s = rw.theorems(s, p["file"])
            s = rw.sections(s)
            s = rw.math_numbers(s)
        s = rw.refs(s)
        p["sections"] = rw.sections_list
        for st in rw.statements[first:]:
            lab = st["labels"][0] if st["labels"] else None
            printed = labels[lab][1] if lab in labels else None
            st["page"] = printed
            st["pdf"] = page_index.get(printed) if printed else None
        p["html"] = post(pandoc(s, defs), rw)

    if rw.problems:
        print("\n".join(sorted(set(rw.problems))), file=sys.stderr)
        sys.exit("numbering or references do not match the .aux: fix before publishing")

    # statement titles and bodies as HTML, in one pandoc call
    batch = []
    for st in rw.statements:
        t = rw.refs(st["title_tex"]) if st["title_tex"] else ""
        batch.append(f"\\begin{{stitle}}ZZT{st['idx']}ZZ {t}\\end{{stitle}}")
    htm = pandoc("\n\n".join(batch), defs)
    for m in re.finditer(r'<div class="stitle">\s*<p>ZZT(\d+)ZZ\s*(.*?)</p>\s*</div>', htm, re.S):
        rw.statements[int(m[1])]["title"] = m[2].strip()
    for st in rw.statements:
        st.setdefault("title", "")

    # pull the rendered statement bodies back out of the chapter pages
    for p in pages:
        if p["kind"] != "chapter":
            continue
        for m in re.finditer(r'<div class="statement[^"]*" id="([^"]+)">(.*?)</div>\s*(?=<|$)', p["html"], re.S):
            pass
    bodies = {}
    for p in pages:
        if p["kind"] == "chapter":
            for st in [s for s in rw.statements if s["page_name"] == p["file"]]:
                i = p["html"].find(f'id="{html.escape(st["id"])}"')
                j = p["html"].rfind("<div", 0, i)
                depth, k = 0, j
                while True:
                    o = p["html"].find("<div", k + 1)
                    c = p["html"].find("</div>", k + 1)
                    if o != -1 and o < c:
                        depth += 1
                        k = o
                    else:
                        if depth == 0:
                            bodies[st["idx"]] = p["html"][j:c + 6]
                            break
                        depth -= 1
                        k = c

    # ---- navigation
    reading = [p for p in pages if "file" in p]
    nav_items = []
    for p in pages:
        if p["kind"] == "book":
            nav_items.append(f'<li class="book"><a href="{p["file"]}">Livre {roman(p["n"])} · {html.escape(tex_inline(p["title"]))}</a></li>')
        elif p["kind"] == "chapter":
            label = f'{p["num"]}. ' if p["num"].isdigit() else f'{p["num"]}. '
            nav_items.append(f'<li><a href="{p["file"]}">{label}{html.escape(tex_inline(p["title"]))}</a></li>')
        elif p["kind"] == "appendix-mark":
            nav_items.append('<li class="book">Annexes</li>')
        elif p["kind"] in ("front", "bib"):
            nav_items.append(f'<li class="front"><a href="{p["file"]}">{html.escape(tex_inline(p["title"]))}</a></li>')
    nav = "<ol>" + "".join(nav_items) + "</ol>"

    def link(p, rel):
        if not p:
            return "<span></span>"
        t = tex_inline(p["title"])
        if p["kind"] == "chapter":
            t = f'{p["num"]}. {t}'
        elif p["kind"] == "book":
            t = f'Livre {roman(p["n"])}'
        arrow = "← " if rel == "prev" else ""
        tail = " →" if rel == "next" else ""
        return f'<a class="{rel}" href="{p["file"]}">{arrow}{html.escape(t)}{tail}</a>'

    for i, p in enumerate(reading):
        prev = reading[i - 1] if i else None
        nxt = reading[i + 1] if i + 1 < len(reading) else None
        if p["kind"] == "book":
            chs = [q for q in pages if q.get("book") == p["n"] and q["kind"] == "chapter"]
            li = "".join(f'<li><a href="{q["file"]}">{q["num"]}. {html.escape(tex_inline(q["title"]))}</a></li>' for q in chs)
            body = (f'<header class="book-head"><p class="kicker">Livre {roman(p["n"])}</p>'
                    f'<h1>{html.escape(tex_inline(p["title"]))}</h1>'
                    f'<p class="epigraph">{html.escape(tex_inline(p["epigraph"]))}</p></header>'
                    f'<ol class="chapters">{li}</ol>')
            title = f'Livre {roman(p["n"])} — {tex_inline(p["title"])}'
            toc = ""
        else:
            title = tex_inline(p["title"])
            if p["kind"] == "chapter":
                kicker = f'Chapitre {p["num"]}' if p["num"].isdigit() else f'Annexe {p["num"]}'
                head = f'<header class="chapter-head"><p class="kicker">{kicker}</p><h1>{html.escape(title)}</h1></header>'
                toc = "".join(f'<li><a href="#sec-{n}">{n}\u2003{html.escape(tex_inline(t))}</a></li>' for n, t in p["sections"])
                toc = f'<ol>{toc}</ol>' if toc else ""
                title = f'{p["num"]}. {title}'
            else:
                head = f'<header class="chapter-head"><h1>{html.escape(title)}</h1></header>'
                toc = ""
            body = head + p["html"]
            # numbered sections: keep pandoc's id (it may be a \\label), add a sec-N anchor
            body = re.sub(r'<(h[23])( id="[^"]*")?>ZZSEC([0-9A-B.]+)ZZ\s*',
                          lambda m: f'<{m[1]}{m[2] or ""}><span class="anchor" id="sec-{m[3]}"></span>'
                                    f'<span class="secnum">{m[3]}</span> ', body)
            assert "ZZSEC" not in body, p["file"]
        (out / p["file"]).write_text(page(title, body, nav, toc, (link(prev, "prev"), link(nxt, "next"))), encoding="utf-8")

    # ---- statements index
    data = []
    for st in rw.statements:
        plain_title = re.sub(r"<[^>]+>", "", st["title"])
        tag = "counter" if (COUNTER.search(plain_title) or st["num"] == "7.1") else ""
        if st["env"] in ("question", "conjecture"):
            tag = "open"
        data.append(dict(n=st["num"], k=st["kind"], t=st["title"], f=st["page_name"], id=st["id"],
                         p=st["page"], pdf=st["pdf"], tag=tag, ch=st["chapter"]))
    rows = []
    for d, st in zip(data, rw.statements):
        b = bodies.get(st["idx"], "")
        b = re.sub(r'<a class="pdfpage"[^>]*>.*?</a>', "", b, count=1)
        b = re.sub(r' id="[^"]*"', "", b)
        title = f' <span class="stitle">({d["t"]})</span>' if d["t"] else ""
        pdf = f'<a href="carnet.pdf#page={d["pdf"]}">p.\u00a0{d["p"]}</a>' if d["pdf"] else ""
        rows.append(
            f'<details class="entry" data-tag="{d["tag"]}" data-kind="{d["k"]}">'
            f'<summary><span class="snum">{d["k"]} {d["n"]}</span>{title}'
            f'<span class="links"><a href="{d["f"]}#{html.escape(d["id"])}">lire</a>{pdf}</span></summary>'
            f'{b}</details>')
    note = ("<p class=\"lede\">Tous les énoncés numérotés des carnets. Le filtre « contre-exemples » garde ceux dont le titre "
            "parle de contre-exemple, de séparation, d’obstruction ou d’exclusion (plus le 7.1, qui n’a pas de titre). "
            "Cliquer sur un énoncé l’ouvre ici ; « lire » mène à sa place dans le chapitre.</p>")
    filt = ('<div class="filters"><input id="q" type="search" placeholder="chercher (titre, numéro, type)…">'
            '<button data-f="" class="on">tout</button><button data-f="counter">contre-exemples</button>'
            '<button data-f="open">questions</button><button data-f="Théorème">théorèmes</button></div>')
    body = '<header class="chapter-head"><h1>Énoncés</h1></header>' + note + filt + '<div id="entries">' + "".join(rows) + "</div>"
    (out / "enonces.html").write_text(page("Énoncés", body, nav, "", ("", ""), "enonces"), encoding="utf-8")

    # ---- home
    front = {p["file"]: p for p in pages if p["kind"] == "front"}
    books = [p for p in pages if p["kind"] == "book"]
    blocks = []
    for b in books:
        chs = [q for q in pages if q.get("book") == b["n"] and q["kind"] == "chapter"]
        li = "".join(f'<li><a href="{q["file"]}">{q["num"]}. {html.escape(tex_inline(q["title"]))}</a></li>' for q in chs)
        blocks.append(f'<section class="book-card"><p class="kicker"><a href="{b["file"]}">Livre {roman(b["n"])}</a></p>'
                      f'<h2><a href="{b["file"]}">{html.escape(tex_inline(b["title"]))}</a></h2>'
                      f'<p class="epigraph">{html.escape(tex_inline(b["epigraph"]))}</p><ol>{li}</ol></section>')
    apps = [p for p in pages if p["kind"] == "chapter" and not p["num"].isdigit()]
    app_li = "".join(f'<li><a href="{q["file"]}">{q["num"]}. {html.escape(tex_inline(q["title"]))}</a></li>' for q in apps)
    cover = picture_svg(re.search(r"\\begin\{picture\}(.*?)\\end\{picture\}", tex, re.S)[1])
    ncounter = sum(1 for d in data if d["tag"] == "counter")
    home = (HERE / "site" / "home.html").read_text(encoding="utf-8")
    home = (home.replace("{{cover}}", cover)
                .replace("{{books}}", "".join(blocks))
                .replace("{{appendices}}", app_li)
                .replace("{{nstatements}}", str(len(data)))
                .replace("{{ncounter}}", str(ncounter))
                .replace("{{npages}}", str(npages)))
    (out / "index.html").write_text(page("Carnets mathématiques", home, nav, "", ("", ""), "home"), encoding="utf-8")

    # ---- assets
    for f in ("style.css", "site.js"):
        shutil.copy(HERE / "site" / f, out / f)
    shutil.copy(a.pdf, out / "carnet.pdf")
    (out / ".nojekyll").write_text("")
    print(f"{len(reading)} pages, {len(rw.statements)} statements, {len(bib_entries)} references -> {out}")


if __name__ == "__main__":
    main()
