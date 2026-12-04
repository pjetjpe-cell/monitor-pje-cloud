"""Acha no PC (Google Drive para Desktop) o caminho local de uma pasta/arquivo do Drive pelo ID.

Roda NO PC (Windows):  python drive_pasta.py 1oKfxeTkLtvEpikWtng5K9YiES4Q_fi1b

Por que existe: o conector Google Drive desta sessão só enxerga a conta pjetjpe.
Pastas das outras contas (dipallacioenterprise, leodecs14estudar, dipallacio) só são
alcançáveis pelo PC, onde cada conta está montada numa letra (ver memoria.md).
O script lê o banco do DriveFS de cada conta (cópia temporária, nome único por conta,
senão o Windows dá "Invalid argument" no -shm) e monta o caminho subindo os pais.
"""
import glob
import os
import shutil
import sqlite3
import sys
import tempfile

FID = sys.argv[1]
base = os.path.expandvars(r"%LOCALAPPDATA%\Google\DriveFS")
for acc in glob.glob(base + r"\[0-9]*"):
    db = os.path.join(acc, "metadata_sqlite_db")
    if not os.path.exists(db):
        continue
    tmp = os.path.join(tempfile.gettempdir(), "dfs_copy_%s.db" % os.path.basename(acc))
    shutil.copy(db, tmp)
    for ext in ("-wal", "-shm"):
        if os.path.exists(db + ext):
            shutil.copy(db + ext, tmp + ext)
    c = sqlite3.connect(tmp)
    try:
        r = c.execute("select stable_id, local_title from items where id=?", (FID,)).fetchone()
    except Exception as e:
        print(os.path.basename(acc), "erro", e)
        continue
    if not r:
        print(os.path.basename(acc), "nao tem")
        continue
    sid, title = r
    path = [title]
    for _ in range(30):
        p = c.execute("select parent_stable_id from stable_parents where item_stable_id=?", (sid,)).fetchone()
        if not p:
            break
        sid = p[0]
        t = c.execute("select local_title from items where stable_id=?", (sid,)).fetchone()
        if not t:
            break
        path.append(t[0])
    print(os.path.basename(acc), "ACHOU:", " / ".join(reversed(path)))
