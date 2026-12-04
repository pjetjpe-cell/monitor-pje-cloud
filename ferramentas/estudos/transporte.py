"""Leva arquivos do PC para o contêiner sem passar o conteúdo pelo contexto.

Truque do "PNG transportador": um PNG 8x8 válido seguido de ##PDF## e dos bytes do arquivo.
O read_file do Desktop Commander trata como imagem e salva o blob inteiro em
~/.claude/projects/<projeto>/<sessao>/tool-results/mcp-Remote_Desktop_Commander-blob-*.png

No PC:        python transporte.py empacota ARQUIVO.pdf [ARQ2.pdf ...] --para C:\\Users\\gigica\\scripts-memberkit\\carrier
              (imprime o sha256 de cada um)
              -> read_file em cada carrier\\cN.png
No contêiner: python3 transporte.py desempacota BLOB.png SAIDA.pdf SHA256_ESPERADO

Sentido contrário (contêiner -> PC): mcp__Google_Drive__create_file com
base64Content "sha256:<hex>:<caminho absoluto>" na conta pjetjpe; o arquivo aparece
em I:\\Meu Drive no PC (Drive para Desktop) e um .ps1 espera o hash bater e copia
para o destino (H:, G:, J:...). Depois mande o temporário do Drive para a lixeira.
"""
import hashlib
import os
import sys

MARCA = b"##PDF##"
PNG8 = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000080000000808020000004b6d29dc"
    "000000097048597300000ec400000ec401952b0e1b0000000f49444154789c63f88f"
    "03300c2d0900ba1ebf4130930afc0000000049454e44ae426082")   # PNG 8x8 branco válido


def empacota(args):
    dst = args[args.index("--para") + 1] if "--para" in args else "carrier"
    files = [a for a in args if a != "--para" and a != dst]
    os.makedirs(dst, exist_ok=True)
    for i, f in enumerate(files):
        data = open(f, "rb").read()
        out = os.path.join(dst, "c%d.png" % i)
        open(out, "wb").write(PNG8 + MARCA + data)
        print(out, os.path.basename(f), len(data), hashlib.sha256(data).hexdigest())


def desempacota(blob, saida, esperado):
    raw = open(blob, "rb").read()
    i = raw.find(MARCA)
    if i < 0:
        sys.exit("marca ##PDF## não encontrada")
    data = raw[i + len(MARCA):]
    h = hashlib.sha256(data).hexdigest()
    if esperado and h != esperado.lower():
        sys.exit(f"HASH DIFERENTE: {h}")
    open(saida, "wb").write(data)
    print(saida, len(data), h, "OK")


if __name__ == "__main__":
    if sys.argv[1] == "empacota":
        empacota(sys.argv[2:])
    else:
        desempacota(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
