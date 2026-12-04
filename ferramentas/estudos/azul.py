"""Separa as questões circuladas em azul de um PDF de questões comentadas.

Uso:
    python3 azul.py mapa  ENTRADA.pdf  [--folha badges.png]
    python3 azul.py monta ENTRADA.pdf  SAIDA.pdf --titulo "Processo Penal (CPP)"
                          [--incluir 3,7] [--excluir 12] [--pular "Questões adicionadas"]

`mapa` lista cada questão (#n, página, selo) e diz se o número está circulado
em azul e/ou vermelho. Também grava uma folha de conferência com o recorte do
selo de cada questão: olhe essa imagem antes de montar, porque a detecção é
geométrica e às vezes erra um círculo torto.

`monta` gera o PDF reduzido só com as questões azuis (as marcações a tinta são
incorporadas ao conteúdo). `--incluir`/`--excluir` corrigem a detecção pelo
número #n do mapa (os selos se repetem: pode haver três "Q54" no mesmo arquivo).

Formatos de selo reconhecidos:
    Q54 | PC-PE Q109 | PC-MA 2026 Q04        (caixinha no canto esquerdo)
    QUESTÃO 73. Assinale...                  (bloco de questões adicionadas)
Critério (o mesmo usado desde o primeiro lote): entra a questão cujo NÚMERO está
circulado em azul, ainda que também tenha círculo vermelho. Sublinhado ou risco
azul no texto não conta.
"""
import argparse
import re
import sys

import pymupdf

SELO = re.compile(r"^(PC-[A-Z]{2}(?: \d{4})? )?Q\d+$")
LONGO = re.compile(r"^QUEST[ÃA]O\s+(\d+)\.")
TOPO = 30          # folga acima do selo ao recortar
INDICE = 6         # página com mais selos que isso é sumário/índice


def azul(c):
    return bool(c) and len(c) == 3 and c[2] > 0.8 and c[0] < 0.4 and c[1] < 0.6


def vermelho(c):
    return bool(c) and len(c) == 3 and c[0] > 0.8 and c[1] < 0.45 and c[2] < 0.5


def selos(p):
    out = []
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            full = "".join(s["text"] for s in l["spans"]).strip()
            m = LONGO.match(full)
            if m:
                x0, y0, x1, y1 = l["bbox"]
                out.append((f"QUESTÃO {int(m.group(1)):02d}", pymupdf.Rect(x0, y0, x0 + 75, y1)))
                continue
            for s in l["spans"]:
                t = s["text"].strip()
                if SELO.match(t) and s["bbox"][0] < 120:
                    out.append((t, pymupdf.Rect(s["bbox"])))
    return out


def tracos(p, cor):
    """Retângulos de cada traço de tinta (anotação Ink ou desenho vetorial já incorporado)."""
    st = []
    for a in (p.annots() or []):
        if a.type[1] != "Ink" or not cor(a.colors.get("stroke")):
            continue
        for poly in (a.vertices or []):
            if poly and isinstance(poly[0], (list, tuple)):
                xs = [q[0] for q in poly]
                ys = [q[1] for q in poly]
                st.append(pymupdf.Rect(min(xs), min(ys), max(xs), max(ys)))
    for x in p.get_drawings():
        if cor(x.get("color")) or cor(x.get("fill")):
            st.append(x["rect"])
    return st


def circula(s, h):
    c = pymupdf.Point((h.x0 + h.x1) / 2, (h.y0 + h.y1) / 2)
    return (pymupdf.Rect(s.x0 - 8, s.y0 - 8, s.x1 + 8, s.y1 + 8).contains(c)
            and 12 < s.width < 220 and 12 < s.height < 160)


def mapear(doc, pular):
    """Sequência ordenada de (pagina, y, rotulo, azul, vermelho); rotulo None = fronteira."""
    seq = []
    for i, p in enumerate(doc):
        t = p.get_text()
        if any(x in t for x in pular):
            seq.append((i, 0, None, False, False))
            continue
        hs = selos(p)
        if len(hs) > INDICE:
            continue
        az, vm = tracos(p, azul), tracos(p, vermelho)
        for lab, r in hs:
            seq.append((i, r.y0, lab, any(circula(s, r) for s in az), any(circula(s, r) for s in vm), r))
    seq.sort(key=lambda s: (s[0], s[1]))
    return seq


def cmd_mapa(a):
    doc = pymupdf.open(a.entrada)
    seq = [s for s in mapear(doc, a.pular) if s[2]]
    crops = []
    for n, (pg, y, lab, az, vm, r) in enumerate(seq, 1):
        print(f"#{n:<3} p{pg + 1:<4} {lab:18} {'AZUL' if az else '    '} {'verm' if vm else ''}")
        clip = pymupdf.Rect(0, max(0, r.y0 - 40), 300, r.y1 + 40) & doc[pg].rect
        crops.append((n, pg, lab, az, doc[pg].get_pixmap(dpi=60, clip=clip)))
    print(f"\n{sum(1 for s in seq if s[3])} de {len(seq)} questões circuladas em azul")
    if a.folha and crops:
        cols = 6
        cw = max(c[4].width for c in crops) + 8
        ch = max(c[4].height for c in crops) + 20
        rows = (len(crops) + cols - 1) // cols
        big = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, cw * cols, ch * rows), False)
        big.set_rect(big.irect, (90, 90, 90))
        for k, (*_, px) in enumerate(crops):
            px.set_origin((k % cols) * cw, (k // cols) * ch + 16)
            big.copy(px, px.irect)
        tmp = pymupdf.open()
        pg = tmp.new_page(width=big.width, height=big.height)
        pg.insert_image(pg.rect, pixmap=big)
        for k, (n, p, lab, az, _) in enumerate(crops):
            pg.insert_text(((k % cols) * cw + 3, (k // cols) * ch + 12),
                           f"#{n} p{p + 1} {lab}{' AZUL' if az else ''}", fontsize=11, color=(1, 1, 0))
        pg.get_pixmap().save(a.folha)
        print("folha de conferência:", a.folha)


def nums(s):
    return {int(x) for x in s.split(",") if x.strip()} if s else set()


def cmd_monta(a):
    src = pymupdf.open(a.entrada)
    seq = mapear(src, a.pular)
    src.bake()                      # incorpora as marcações a tinta ao conteúdo
    inc, exc = nums(a.incluir), nums(a.excluir)
    fatias, escolhidas, n = [], [], 0
    for k, s in enumerate(seq):
        if s[2] is None:
            continue
        n += 1
        if not ((s[3] or n in inc) and n not in exc):
            continue
        pg, y, lab = s[0], s[1], s[2]
        escolhidas.append(lab)
        fim = seq[k + 1] if k + 1 < len(seq) else (src.page_count, 0, None)
        cp, cy, partes = pg, max(0, y - TOPO), []
        while cp < src.page_count:
            P = src[cp].rect
            if cp == fim[0]:
                stop = max(0, fim[1] - TOPO) if fim[2] is not None else 0
                if stop - cy > 5:
                    partes.append((cp, pymupdf.Rect(0, cy, P.width, stop)))
                break
            if P.height - cy > 5:
                partes.append((cp, pymupdf.Rect(0, cy, P.width, P.height)))
            cp, cy = cp + 1, 0
        fatias.append(partes)
    if not escolhidas:
        sys.exit("Nenhuma questão azul encontrada — rode `mapa` e confira a folha.")

    W, H, M = 595, 842, 18
    out = pymupdf.open()
    page = out.new_page(width=W, height=H)
    y = M
    page.insert_text((M, y + 14), f"{a.titulo} — questões circuladas em azul", fontsize=15, color=(0.1, 0.15, 0.35))
    y += 24
    page.insert_text((M, y + 9), f"{len(escolhidas)} questões: " + ", ".join(escolhidas)[:150], fontsize=8, color=(0.3, 0.3, 0.3))
    y += 18
    for partes in fatias:
        for j, (sp, clip) in enumerate(partes):
            sc = (W - 2 * M) / clip.width
            while clip.height > 1:
                room = (H - M - y) / sc
                cheia = (H - 2 * M) / sc
                if clip.height > room and (clip.height <= cheia or room < 120):
                    page = out.new_page(width=W, height=H)    # não corta o que cabe numa página
                    y = M
                    room = cheia
                part = pymupdf.Rect(clip.x0, clip.y0, clip.x1, clip.y0 + min(clip.height, room))
                page.show_pdf_page(pymupdf.Rect(M, y, W - M, y + part.height * sc), src, sp, clip=part)
                y += part.height * sc + 2
                clip = pymupdf.Rect(clip.x0, part.y1, clip.x1, clip.y1)
        y += 8
    out.save(a.saida, garbage=4, deflate=True, clean=True)
    print(f"{a.saida}\n{len(escolhidas)} questões | {out.page_count} páginas | " + ", ".join(escolhidas))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mapa")
    m.add_argument("entrada")
    m.add_argument("--folha", default="badges.png")
    m.add_argument("--pular", action="append", default=["Questões adicionadas"])
    b = sub.add_parser("monta")
    b.add_argument("entrada")
    b.add_argument("saida")
    b.add_argument("--titulo", required=True)
    b.add_argument("--incluir", default="")
    b.add_argument("--excluir", default="")
    b.add_argument("--pular", action="append", default=["Questões adicionadas"])
    a = ap.parse_args()
    cmd_mapa(a) if a.cmd == "mapa" else cmd_monta(a)


if __name__ == "__main__":
    main()
