"""Rapikan daftar isi + daftar gambar + sisa heading lama pada PROPOSAL_PENELITIAN 4 bab."""
import copy, re
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph

DOC = Path("proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx")
FIG = "table of figures"


def main():
    doc = Document(str(DOC))

    proto = {}
    for p in doc.paragraphs:
        if p.style is None:
            continue
        nm = p.style.name
        if nm in ("toc 1", "toc 2", "toc 3") and nm not in proto:
            proto[nm] = copy.deepcopy(p._p)
    for lv in ("toc 1", "toc 2", "toc 3"):
        if lv not in proto:
            raise SystemExit("prototipe %s tidak ada" % lv)

    def make(el, text):
        el = copy.deepcopy(el)
        par = Paragraph(el, doc._body)
        for r in list(par.runs)[1:]:
            r._r.getparent().remove(r._r)
        if par.runs:
            par.runs[0].text = text
        else:
            par.add_run(text)
        return el

    def head_el(title):
        for p in doc.paragraphs:
            if p.style is not None and p.style.name == "Heading 1" and p.text.strip().startswith(title):
                return p._p
        return None

    entries = [(1, "KATA PENGANTAR"), (1, "DAFTAR TABEL"), (1, "DAFTAR GAMBAR"), (1, "DAFTAR LAMPIRAN")]
    grab = False
    for p in doc.paragraphs:
        if p.style is None:
            continue
        nm, t = p.style.name, p.text.strip()
        if nm == "Heading 1" and t.startswith("DAFTAR LAMPIRAN"):
            grab = True
            continue
        if not grab or not t:
            continue
        if nm == "Heading 1":
            entries.append((1, re.sub(r"\s+", " ", t)))
        elif nm == "Heading 2":
            entries.append((2, t))
        elif nm == "Heading 3":
            entries.append((3, t))

    start, end = head_el("DAFTAR ISI"), head_el("DAFTAR TABEL")
    if start is None or end is None:
        raise SystemExit("batas daftar isi tidak ketemu")
    body = doc.element.body
    el, old = start.getnext(), []
    while el is not None and el is not end:
        nxt = el.getnext()
        old.append(el)
        el = nxt
    for e in old:
        body.remove(e)
    anchor = start
    for lv, txt in entries:
        anchor.addnext(make(proto["toc %d" % lv], txt + "\t1"))
        anchor = anchor.getnext()

    for p in doc.paragraphs:
        if p.style is not None and p.style.name == "Heading 3" and re.match(r"^4\.\d", p.text.strip()):
            p.style = doc.styles["Normal"]
            if p.runs:
                p.runs[0].text = "Proses pemilihan solusi dilakukan sebagai berikut."
                for r in list(p.runs)[1:]:
                    r.text = ""

    fig_pars = [p for p in doc.paragraphs if p.style is not None and p.style.name == FIG]
    figs = []
    for p in fig_pars:
        m = re.match(r"^Gambar (\d+)\.(\d+)\s+(.*?)(\t.*)?$", p.text.strip())
        if m:
            figs.append((int(m.group(1)), int(m.group(2)), m.group(3).strip()))
    if figs:
        figs.sort()
        for p, (ch, no, title) in zip(fig_pars, figs):
            new = "Gambar %d.%d %s\t1" % (ch, no, title)
            if p.runs:
                p.runs[0].text = new
                for r in list(p.runs)[1:]:
                    r.text = ""
            else:
                p.add_run(new)

    doc.save(str(DOC))
    print("daftar isi:", len(entries), "entri")
    for lv, t in entries:
        print("   ", "  " * (lv - 1) + t)
    print("daftar gambar:", len(figs), "entri")


if __name__ == "__main__":
    main()
