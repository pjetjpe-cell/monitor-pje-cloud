"""Leva os destaques/traços que o usuário fez num PDF montado por oral_tema.py de volta aos originais.

Uso:
    python3 repoe_destaques.py SPEC.json DESTACADO.pdf            # só confere
    python3 repoe_destaques.py SPEC.json DESTACADO.pdf --gravar   # grava nos originais (saveIncr)

SPEC.json é o MESMO usado para gerar o PDF (o plano de recortes é refeito para mapear
coordenada recortada -> página/posição no original). Antes de gravar:
  1. faça backup dos originais (ex.: Downloads/BACKUP originais antes dos destaques);
  2. rode sem --gravar e confira: "ok" deve ser quase tudo; "dif" mostra amostras onde
     o texto sob o destaque não bate (vizinho de linha costuma ser inofensivo);
     "sem_lugar" costuma ser só o título do PDF recortado.
Anotações já existentes no original são mantidas; as novas são somadas.
Em PDF grande (centenas de páginas) rode no contêiner, não no PC: o cache de textpage
por página é o que deixa isto em segundos.
"""
import collections
import difflib
import json
import re
import sys

import pymupdf

from oral_tema import plano


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    gravar = "--gravar" in sys.argv
    up = pymupdf.open(sys.argv[2])
    pl, docs = plano(spec["fontes"])

    def to_src(op, pt):
        for (o, t, f, cp, part) in pl:
            if o == op and t.y0 - 1 <= pt.y <= t.y1 + 1:
                s = min(t.width / part.width, t.height / part.height)
                oy = (t.height - part.height * s) / 2
                ox = (t.width - part.width * s) / 2
                return f, cp, pymupdf.Point((pt.x - t.x0 - ox) / s + part.x0, (pt.y - t.y0 - oy) / s + part.y0)
        return None

    norm = lambda s: re.sub(r"\W+", "", s.lower())
    st = collections.Counter()
    amostra, novos, cache = [], [], {}
    for op, pg in enumerate(up):
        tpu = pg.get_textpage()
        for a in (pg.annots() or []):
            typ = a.type[1]
            if typ == "Highlight":
                v = a.vertices
                quads = [pymupdf.Quad(v[i:i + 4]) for i in range(0, len(v), 4)]
                c = quads[0].rect
                r = to_src(op, pymupdf.Point((c.x0 + c.x1) / 2, (c.y0 + c.y1) / 2))
                if not r:
                    st["sem_lugar"] += 1
                    continue
                f, cp = r[0], r[1]
                nq = [pymupdf.Quad(*[to_src(op, p)[2] for p in (q.ul, q.ur, q.ll, q.lr)]) for q in quads]
                if (f, cp) not in cache:
                    sp = docs[f][cp]
                    cache[(f, cp)] = (sp, sp.get_textpage())
                sp, tp = cache[(f, cp)]
                a_txt = "".join(pg.get_textbox(q.rect, textpage=tpu) for q in quads)
                b_txt = "".join(sp.get_textbox(q.rect, textpage=tp) for q in nq)
                sim = difflib.SequenceMatcher(None, norm(a_txt), norm(b_txt)).ratio() if norm(a_txt) else 1
                if sim >= 0.8:
                    st["ok"] += 1
                else:
                    st["dif"] += 1
                    if len(amostra) < 8:
                        amostra.append((op + 1, round(sim, 2), a_txt[:45], b_txt[:45]))
                novos.append(("hl", f, cp, nq, a.colors.get("stroke"), a.opacity))
            elif typ == "Ink":
                r = to_src(op, pymupdf.Point(a.vertices[0][0]))
                if not r:
                    st["sem_lugar"] += 1
                    continue
                strokes = [[tuple(x[2]) for x in (to_src(op, pymupdf.Point(p)) for p in s_) if x] for s_ in a.vertices]
                novos.append(("ink", r[0], r[1], strokes, a.colors.get("stroke"), a.opacity, a.border.get("width") or 1))
                st["ok"] += 1
    print(dict(st), "| a gravar:", len(novos))
    for x in amostra:
        print("  DIF", x)
    print(collections.Counter((n[1].split("/")[-1].split("\\")[-1], n[2] + 1) for n in novos))
    if not gravar:
        print("(conferência apenas — rode com --gravar para escrever nos originais)")
        return
    for n in novos:
        pg = docs[n[1]][n[2]]
        an = pg.add_highlight_annot(n[3]) if n[0] == "hl" else pg.add_ink_annot(n[3])
        if n[0] == "ink":
            an.set_border(width=n[6])
        if n[4]:
            an.set_colors(stroke=n[4])
        if n[5] is not None and 0 <= n[5] < 1:
            an.set_opacity(n[5])
        an.update()
    for f, d in docs.items():
        d.saveIncr()
        print("gravado", f)


if __name__ == "__main__":
    main()
