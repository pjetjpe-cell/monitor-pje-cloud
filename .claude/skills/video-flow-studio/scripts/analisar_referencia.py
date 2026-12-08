#!/usr/bin/env python3
"""Passo 3 do método: estudar um vídeo de referência quadro a quadro.

Gera, para cada referência: quadros (2 por segundo), folhas de contato, os pontos de corte,
a duração média dos planos e, com --gemini, uma análise de estilo feita pelo Gemini assistindo
ao vídeo inteiro (cores, tipografia, movimentos, transições, ritmo/BPM, som).

  python3 analisar_referencia.py https://www.instagram.com/reel/... --saida estilos/ref1
  python3 analisar_referencia.py ref.mp4 --saida estilos/ref1 --gemini
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PERGUNTA = """Analise este vídeo quadro a quadro como um editor de motion design. Responda em português, em JSON com as chaves:
paleta (hex e onde aparece), tipografia (famílias prováveis, peso, caixa, tamanho relativo, animação de entrada),
movimentos (zoom, pan, parallax, máscara, rotoscopia, kinetic type; com curvas de easing), transicoes (tipo e duração),
ritmo (duração média dos planos em segundos, BPM estimado, cortes no beat sim/não), estrutura (gancho, desenvolvimento,
CTA com tempos), audio (narração, trilha, efeitos), textura (grão, luz, sombras, glow), receita (passos numerados para
reproduzir o estilo em outro tema). Seja específico e mensurável."""


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fonte'); ap.add_argument('--saida', required=True); ap.add_argument('--gemini', action='store_true')
    x = ap.parse_args()
    os.makedirs(x.saida, exist_ok=True)
    video = x.fonte
    if re.match(r'https?://', video):
        video = os.path.join(x.saida, 'referencia.mp4')
        r = sh('yt-dlp', '-f', 'mp4/bv*+ba/b', '--merge-output-format', 'mp4', '-o', video, x.fonte)
        if r.returncode: sys.exit('Não consegui baixar a referência:\n' + r.stderr[-600:])
    dur = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video).stdout or 0)
    q = os.path.join(x.saida, 'quadros'); os.makedirs(q, exist_ok=True)
    sh('ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'fps=2,scale=360:-2', os.path.join(q, 'q_%04d.jpg'))
    sh('ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'fps=2,scale=240:-2,tile=8x4:padding=4:color=white',
       os.path.join(x.saida, 'folha_%02d.jpg'))
    log = sh('ffmpeg', '-i', video, '-vf', "select='gt(scene,0.3)',showinfo", '-an', '-f', 'null', '-').stderr
    cortes = [round(float(t), 2) for t in re.findall(r'pts_time:([0-9.]+)', log)]
    planos = [b - a for a, b in zip([0] + cortes, cortes + [dur])]
    ficha = dict(fonte=x.fonte, duracao=round(dur, 2), cortes=cortes, planos=len(planos),
                 plano_medio_s=round(sum(planos) / len(planos), 2) if planos else None)
    if x.gemini:
        from _gemini import b64, escolher, gerar, partes
        leve = os.path.join(x.saida, 'para_gemini.mp4')  # inline cabe até ~20 MB
        sh('ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'scale=-2:720', '-c:v', 'libx264', '-crf', '30',
           '-c:a', 'aac', '-b:a', '64k', leve)
        modelo = escolher('gemini', preferir=('pro',), evitar=('tts', 'image', 'embedding', 'live', 'native-audio'))
        r = gerar(modelo, {'contents': [{'parts': [{'inlineData': {'mimeType': 'video/mp4', 'data': b64(leve)}}, {'text': PERGUNTA}]}],
                           'generationConfig': {'responseMimeType': 'application/json'}})
        texto = ''.join(p.get('text', '') for p in partes(r))
        try: ficha['estilo'] = json.loads(texto)
        except ValueError: ficha['estilo_texto'] = texto
        ficha['modelo_analise'] = modelo
    json.dump(ficha, open(os.path.join(x.saida, 'ficha.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in ficha.items() if k not in ('estilo', 'estilo_texto')}, ensure_ascii=False))
    print(f'Quadros em {q}; folhas de contato e ficha.json em {x.saida}')


if __name__ == '__main__':
    main()
