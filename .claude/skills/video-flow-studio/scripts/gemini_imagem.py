#!/usr/bin/env python3
"""Imagem com o Nano Banana (modelo de imagem do Gemini) pelo Google AI Studio.

Serve para quadros-chave do Flow (Frames to Video), fundos, B-roll parado e fichas de personagem.

  python3 gemini_imagem.py --prompt "..." --formato 9:16 --saida quadro.png
  python3 gemini_imagem.py --prompt "mesma cena, agora à noite" --ref quadro.png --saida quadro2.png
"""
import argparse, base64, mimetypes, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gemini import b64, escolher, gerar, partes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--prompt', required=True); ap.add_argument('--saida', required=True)
    ap.add_argument('--formato', default='9:16', help='9:16, 16:9, 1:1, 4:5…')
    ap.add_argument('--ref', action='append', default=[], help='imagem de referência (pode repetir)')
    ap.add_argument('--modelo', help='força um modelo (ex.: models/gemini-2.5-flash-image)')
    x = ap.parse_args()
    modelo = x.modelo or escolher('image', preferir=('flash',), evitar=('imagen',))
    conteudo = [{'inlineData': {'mimeType': mimetypes.guess_type(r)[0] or 'image/png', 'data': b64(r)}} for r in x.ref]
    conteudo.append({'text': x.prompt})
    r = gerar(modelo, {'contents': [{'parts': conteudo}],
                       'generationConfig': {'responseModalities': ['TEXT', 'IMAGE'], 'imageConfig': {'aspectRatio': x.formato}}})
    img = next((p['inlineData'] for p in partes(r) if 'inlineData' in p), None)
    if not img: sys.exit('O modelo não devolveu imagem: ' + ' '.join(p.get('text', '') for p in partes(r))[:400])
    os.makedirs(os.path.dirname(os.path.abspath(x.saida)), exist_ok=True)
    open(x.saida, 'wb').write(base64.b64decode(img['data']))
    print(f'{x.saida}  ({modelo})')


if __name__ == '__main__':
    main()
