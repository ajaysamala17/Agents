#!/usr/bin/env python3
"""
docx_to_md.py <input.docx> <output.md>

Converts a Word document to Markdown using only the Python standard library
(no python-docx needed). Keeps headings, paragraphs, bullet/numbered lists, and
tables, in document order. Text is copied verbatim; formatting other than
headings and lists is dropped.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def text_of(el):
    parts = []
    for node in el.iter():
        if node.tag == W + "t" and node.text:
            parts.append(node.text)
        elif node.tag == W + "tab":
            parts.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts)


def style_map(z):
    names = {}
    try:
        root = ET.fromstring(z.read("word/styles.xml"))
    except KeyError:
        return names
    for st in root.iter(W + "style"):
        sid = st.get(W + "styleId")
        nm = st.find(W + "name")
        if sid and nm is not None:
            names[sid] = nm.get(W + "val", sid)
    return names


def paragraph(p, styles):
    txt = text_of(p).strip()
    if not txt:
        return ""
    ppr = p.find(W + "pPr")
    style, is_list, level = "", False, 0
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            style = styles.get(ps.get(W + "val"), ps.get(W + "val")) or ""
        num = ppr.find(W + "numPr")
        if num is not None:
            is_list = True
            ilvl = num.find(W + "ilvl")
            level = int(ilvl.get(W + "val", "0")) if ilvl is not None else 0
    m = re.match(r"(?i)heading\s*(\d)", style)
    if m:
        return "#" * min(int(m.group(1)), 6) + " " + txt
    if style.lower() == "title":
        return "# " + txt
    if is_list or style.lower().startswith("list"):
        return "  " * level + "- " + txt
    return txt


def table(tbl):
    rows = []
    for tr in tbl.findall(W + "tr"):
        cells = []
        for tc in tr.findall(W + "tc"):
            paras = [text_of(p).strip() for p in tc.findall(W + "p")]
            cells.append("<br>".join(x for x in paras if x).replace("|", "\\|").replace("\n", "<br>"))
        rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def convert(src, dst):
    with zipfile.ZipFile(src) as z:
        styles = style_map(z)
        body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
    blocks = []
    for el in body:
        if el.tag == W + "p":
            b = paragraph(el, styles)
        elif el.tag == W + "tbl":
            b = table(el)
        else:
            b = ""
        if b:
            blocks.append(b)
    md, prev_list = [], False
    for b in blocks:
        is_list = b.lstrip().startswith("- ")
        if md and not (is_list and prev_list):
            md.append("")
        md.append(b)
        prev_list = is_list
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {dst} ({len(blocks)} blocks)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    convert(sys.argv[1], sys.argv[2])
