"""Mark in yellow every word and equation of the revised paper that is new or changed
relative to an earlier version.

    python3 paper/conference/highlight_changes.py OLD.docx NEW.docx OUT.docx

Both inputs are Word files made by make_conference_docx.py. The text of each is read in
document order (body, tables, captions, references) as a sequence of words, with every
equation as a single token. The sequences are aligned with difflib; whatever in the new
version has no match in the old one is highlighted. Deleted text is not shown.
"""
import copy
import difflib
import re
import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

WORD = re.compile(r"\S+\s*|\s+")


def norm(w):
    return w.strip()


def tokens(doc):
    """Ordered tokens: ('w', run_element, start, end, text) for words, ('m', omath) for equations."""
    out = []
    body = doc.element.body
    for el in body.iter():
        if el.tag == qn("w:drawing"):
            pr = el.find(".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr")
            title = (pr.get("title") or "") if pr is not None else ""
            if title.startswith("Equation"):   # display equation image: compare its LaTeX source
                out.append(("e", el, pr.get("descr") or ""))
        elif el.tag == qn("m:oMath"):
            out.append(("m", el, "".join(t.text or "" for t in el.iter(qn("m:t")))))
        elif el.tag == qn("w:r"):
            if any(a.tag == qn("m:oMath") for a in el.iterancestors()):
                continue
            text = "".join(t.text or "" for t in el.findall(qn("w:t")))
            for m in WORD.finditer(text):
                if m.group().strip():
                    out.append(("w", el, m.start(), m.end(), m.group()))
    return out


def key(t):
    if t[0] in ("m", "e"):
        return t[0].upper() + ":" + re.sub(r"\s+", "", t[2])
    return norm(t[4])


def highlight_math(omath):
    for mr in omath.iter(qn("m:r")):
        rpr = mr.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            mrpr = mr.find(qn("m:rPr"))
            (mrpr.addnext(rpr) if mrpr is not None else mr.insert(0, rpr))
        h = OxmlElement("w:highlight")
        h.set(qn("w:val"), "yellow")
        rpr.append(h)


def mark_run(run):
    rp = run.find(qn("w:rPr"))
    if rp is None:
        rp = OxmlElement("w:rPr")
        run.insert(0, rp)
    h = OxmlElement("w:highlight")
    h.set(qn("w:val"), "yellow")
    rp.append(h)


def shade_paragraph(p):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "FFFF00")
    ppr.append(shd)


def split_run(run, marks):
    """Rewrite one w:r as several runs so that the marked character ranges are highlighted."""
    if any(c.tag not in (qn("w:rPr"), qn("w:t")) for c in run):   # tabs, breaks: mark the whole run
        mark_run(run)
        return
    text = "".join(t.text or "" for t in run.findall(qn("w:t")))
    flags = [False] * len(text)
    for a, b in marks:
        for i in range(a, b):
            flags[i] = True
    # a highlighted word carries its trailing space only when the next word is highlighted too
    pieces, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and flags[j] == flags[i]:
            j += 1
        pieces.append((text[i:j], flags[i]))
        i = j
    rpr = run.find(qn("w:rPr"))
    parent = run.getparent()
    idx = list(parent).index(run)
    for k, (piece, hl) in enumerate(pieces):
        r = OxmlElement("w:r")
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        if hl:
            rp = r.find(qn("w:rPr"))
            if rp is None:
                rp = OxmlElement("w:rPr")
                r.insert(0, rp)
            h = OxmlElement("w:highlight")
            h.set(qn("w:val"), "yellow")
            rp.append(h)
        t = OxmlElement("w:t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = piece
        r.append(t)
        parent.insert(idx + k, r)
    parent.remove(run)


def main(old_path, new_path, out_path):
    old, new = Document(old_path), Document(new_path)
    a, b = tokens(old), tokens(new)
    sm = difflib.SequenceMatcher(None, [key(t) for t in a], [key(t) for t in b], autojunk=False)
    matched = [False] * len(b)
    for blk in sm.get_matching_blocks():
        for j in range(blk.b, blk.b + blk.size):
            matched[j] = True
    marks = {}
    n_new = 0
    for t, ok in zip(b, matched):
        if ok:
            continue
        n_new += 1
        if t[0] == "e":
            par = t[1]
            while par is not None and par.tag != qn("w:p"):
                par = par.getparent()
            shade_paragraph(par)
            continue
        if t[0] == "m":
            highlight_math(t[1])
            par = t[1].getparent()
            while par is not None and par.tag != qn("w:p"):
                par = par.getparent()
            # a numbered display equation: band the whole line, which every viewer shows
            if par is not None and par.find(".//" + qn("w:tab")) is not None and par.find(qn("w:pPr") + "/" + qn("w:shd")) is None:
                shade_paragraph(par)
        else:
            marks.setdefault(t[1], []).append((t[2], t[3]))
    # extend each mark over the space to the next marked word in the same run
    for run, ms in marks.items():
        ms.sort()
        merged = []
        for s, e in ms:
            if merged and s <= merged[-1][1] + 0:
                merged[-1] = (merged[-1][0], max(e, merged[-1][1]))
            else:
                merged.append((s, e))
        text = "".join(x.text or "" for x in run.findall(qn("w:t")))
        trimmed = []
        for s, e in merged:
            while e > s and text[e - 1].isspace():
                e -= 1
            trimmed.append((s, e))
        split_run(run, trimmed)
    new.save(out_path)
    total = len(b)
    print(f"{n_new} of {total} words/equations highlighted ({100 * n_new / total:.0f}%)")


if __name__ == "__main__":
    main(*sys.argv[1:4])
