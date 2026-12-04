"""Junta, num PDF só, as questões de um assunto tiradas dos PDFs de RESPOSTAS da prova oral.

Uso:
    python3 oral_tema.py SPEC.json SAIDA.pdf

SPEC.json:
    {"titulo": "ORAL PCPI — Indulto (Penal e CPP)",
     "fontes": [{"arquivo": ".../Direito Penal - RESPOSTAS - Completo (Metas 01 a 45)-1.pdf",
                 "questoes": ["36.1", "42.1"]},
                {"arquivo": ".../Direito Processual Penal - RESPOSTAS - Completo (Metas 01 a 45).pdf",
                 "questoes": ["19.4"]}],
     "destacar": ["indulto"]}

"36.1" = META 36, QUESTÃO 1. Os PDFs de respostas têm "META NN — DISCIPLINA — RESPOSTAS"
e "QUESTÃO N: TÍTULO"; cabeçalho com logo até y≈54 e rodapé a partir de altura-60,
que são cortados para não repetir o logo a cada recorte.

`plano()` é reutilizado por repoe_destaques.py para levar marcações do PDF recortado
de volta ao original — por isso o layout aqui não pode mudar sem mudar lá.
"""
import json
import re
import sys

import pymupdf

QRE = re.compile(r"^QUEST[ÃA]O\s+(\d+)\s*[:\-–]")
MRE = re.compile(r"^META\s+(\d+)\b")
W, H, M = 595, 842, 20
CAB, ROD = 58, 60


def sequencia(d):
    seq, meta = [], None
    for pi, pg in enumerate(d):
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                m = MRE.match(t)
                if m:
                    meta = int(m.group(1))
                    seq.append((pi, l["bbox"][1], None))
                q = QRE.match(t)
                if q and meta is not None:
                    seq.append((pi, l["bbox"][1], "%d.%d" % (meta, int(q.group(1)))))
    seq.sort(key=lambda s: (s[0], s[1]))
    return seq


def plano(fontes):
    """Lista de (pagina_saida, alvo_rect, arquivo, pagina_origem, recorte) + docs abertos."""
    pl, docs, op, y = [], {}, 0, M + 26
    for f in fontes:
        d = docs.setdefault(f["arquivo"], pymupdf.open(f["arquivo"]))
        seq = sequencia(d)
        achadas = set()
        for k, (pi, y0, key) in enumerate(seq):
            if key not in f["questoes"]:
                continue
            achadas.add(key)
            nxt = seq[k + 1] if k + 1 < len(seq) else (d.page_count, 0, None)
            cp, cy = pi, max(0, y0 - 8)
            while cp < d.page_count:
                P = d[cp].rect
                stop = min(nxt[1] - 4, P.height - ROD) if cp == nxt[0] else P.height - ROD
                if cp == nxt[0] and stop - cy < 5:
                    break
                clip = pymupdf.Rect(0, cy, P.width, max(cy, stop))
                while clip.height > 2:
                    room = H - M - y
                    if room < 100 and clip.height > room:
                        op, y = op + 1, M
                        room = H - M - y
                    part = pymupdf.Rect(0, clip.y0, P.width, clip.y0 + min(clip.height, room))
                    pl.append((op, pymupdf.Rect(0, y, W, y + part.height), f["arquivo"], cp, part))
                    y += part.height + 2
                    clip = pymupdf.Rect(0, part.y1, P.width, clip.y1)
                if cp == nxt[0]:
                    break
                cp, cy = cp + 1, CAB
            y += 10
        faltam = set(f["questoes"]) - achadas
        if faltam:
            print("AVISO: não achei", sorted(faltam), "em", f["arquivo"], file=sys.stderr)
    return pl, docs


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    pl, docs = plano(spec["fontes"])
    out = pymupdf.open()
    for _ in range((pl[-1][0] + 1) if pl else 1):
        out.new_page(width=W, height=H)
    out[0].insert_text((M, M + 16), spec["titulo"], fontsize=16, color=(0.1, 0.15, 0.4))
    for op, alvo, arq, cp, part in pl:
        out[op].show_pdf_page(alvo, docs[arq], cp, clip=part)
    n = 0
    for pg in out:
        for termo in spec.get("destacar", []):
            for r in pg.search_for(termo):
                a = pg.add_highlight_annot(r)
                a.set_colors(stroke=(1, 0.93, 0.3))
                a.update()
                n += 1
    out.save(sys.argv[2], garbage=4, deflate=True)
    print(sys.argv[2], "| páginas:", out.page_count, "| destaques:", n)


if __name__ == "__main__":
    main()
