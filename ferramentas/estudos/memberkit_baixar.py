"""Baixa, aula por aula, os PDFs de um curso Memberkit e organiza em pastas no PC.

Roda NO PC do usuário (Windows), conectado ao Chrome dele já logado:
    1. Abrir o Chrome com depuração (perfil próprio, o login fica salvo nele):
       "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222
           --user-data-dir=C:\\Users\\gigica\\chrome-memberkit-profile
    2. O usuário loga no Memberkit nessa janela (uma vez).
    3. python memberkit_baixar.py URL_DO_CURSO "PASTA DESTINO"
       ex.: python memberkit_baixar.py https://b-p-consultoria.memberkit.com.br/288817-prova-oral-pcpi-metas-de-estudo
                                        "%USERPROFILE%\\Downloads\\Delegado PI - Prova Oral"

Cria uma pasta "Meta NN" por aula (ou "NN - título"), só PDFs, pula o que já existe
e grava _relatorio.csv com o status de cada arquivo. Precisa de: pip install playwright.
Defina PYTHONIOENCODING=utf-8 no PowerShell, senão acento quebra o print.
"""
import csv
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

COURSE = sys.argv[1].rstrip("/")
DEST = Path(os.path.expandvars(sys.argv[2]))
DEST.mkdir(parents=True, exist_ok=True)
SLUG = urlparse(COURSE).path.strip("/")


def clean(s):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", s)
    return re.sub(r"\s+", " ", s).strip(" .")


def folder_name(order, title):
    m = re.match(r"\s*Meta\s+(\d+)", title, re.I)
    return "Meta %02d" % int(m.group(1)) if m else "%02d - %s" % (order, clean(title)[:60])


rows = []
with sync_playwright() as p:
    ctx = p.chromium.connect_over_cdp("http://127.0.0.1:9222").contexts[0]
    page = ctx.new_page()
    page.goto(COURSE, wait_until="networkidle")
    links = page.eval_on_selector_all(
        "a[href]", "els => els.map(e => ({t: e.innerText.trim().replace(/\\s+/g,' '), h: e.href}))")
    seen, items = set(), []
    for l in links:
        if re.search("/" + re.escape(SLUG) + r"/\d+-", l["h"]) and l["h"] not in seen:
            seen.add(l["h"])
            items.append(l)
    print("Aulas encontradas:", len(items))
    for order, it in enumerate(items, 1):
        page.goto(it["h"], wait_until="networkidle")
        files = page.eval_on_selector_all(
            ".content__materials a[href*='/downloads/']",
            """els => els.map(e => ({h: e.href,
                 kind: e.querySelector('.badge')?.innerText.trim(),
                 name: e.querySelector('p.grow')?.innerText.trim(),
                 size: e.querySelector('p.shrink-0')?.innerText.trim()}))""")
        pdfs = [f for f in files if (f["kind"] or "").upper() == "PDF"]
        print("[%02d] %s -> %d PDF(s) de %d anexo(s)" % (order, it["t"], len(pdfs), len(files)))
        if not pdfs:
            continue
        folder = DEST / folder_name(order, it["t"])
        folder.mkdir(exist_ok=True)
        used = set()
        for f in pdfs:
            fn = clean(f["name"] or "arquivo")
            fn = fn if fn.lower().endswith(".pdf") else fn + ".pdf"
            n, base = 2, fn
            while fn.lower() in used:
                fn, n = base[:-4] + " (%d).pdf" % n, n + 1
            used.add(fn.lower())
            path, status = folder / fn, "ok"
            try:
                if path.exists() and path.stat().st_size > 0:
                    status = "ja_existia"
                else:
                    r = ctx.request.get(f["h"], timeout=120000)
                    body = r.body()
                    if r.status != 200 or not body.startswith(b"%PDF"):
                        status = "ERRO http=%s" % r.status
                    else:
                        path.write_bytes(body)
            except Exception as e:
                status = "ERRO " + str(e)[:80]
            rows.append([order, it["t"], folder.name, fn, f["size"], path.stat().st_size if path.exists() else 0, status])
            print("     ", fn, "|", f["size"], "|", status)
    page.close()

with open(DEST / "_relatorio.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["ordem", "aula", "pasta", "arquivo", "tamanho_site", "bytes_baixados", "status"])
    w.writerows(rows)
print("TOTAL PDFs:", len(rows), "| com erro:", sum(1 for r in rows if r[6].startswith("ERRO")))
