#!/usr/bin/env python3
"""Passo 3 do método: estudar um vídeo de referência quadro a quadro.

Gera, para cada referência: quadros (2 por segundo), folhas de contato, os pontos de corte,
a duração média dos planos e, com --gemini, uma análise de estilo feita pelo Gemini assistindo
ao vídeo inteiro (cores, tipografia, movimentos, transições, ritmo/BPM, som).

  python3 analisar_referencia.py https://www.instagram.com/reel/... --saida estilos/ref1
  python3 analisar_referencia.py ref.mp4 --saida estilos/ref1 --gemini
  # YouTube bloqueou o download? O Gemini assiste pelo link (só vídeos públicos):
  python3 analisar_referencia.py https://youtube.com/shorts/ID --saida estilos/ref1 --so-gemini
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


def so_gemini(url, x):
    from _gemini import gerar, partes
    r = gerar(x.modelo, {'contents': [{'parts': [{'fileData': {'fileUri': url}}, {'text': PERGUNTA +
              ' Inclua também a chave "transcricao" com a fala completa e a chave "ferramentas" com apps, sites e prompts citados.'}]}],
                         'generationConfig': {'responseMimeType': 'application/json'}})
    texto = ''.join(p.get('text', '') for p in partes(r))
    ficha = dict(fonte=x.fonte, modelo_analise=x.modelo, metodo='gemini assistiu pelo link (sem quadros locais)')
    try: ficha['estilo'] = json.loads(texto)
    except ValueError: ficha['estilo_texto'] = texto
    json.dump(ficha, open(os.path.join(x.saida, 'ficha.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'Análise do Gemini em {os.path.join(x.saida, "ficha.json")}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fonte'); ap.add_argument('--saida', required=True); ap.add_argument('--gemini', action='store_true')
    ap.add_argument('--so-gemini', action='store_true', help='não baixa: o Gemini assiste pelo link do YouTube')
    ap.add_argument('--modelo', default='models/gemini-flash-latest', help='modelo que assiste ao vídeo')
    x = ap.parse_args()
    os.makedirs(x.saida, exist_ok=True)
    video = x.fonte
    youtube = re.search(r'(?:youtu\.be/|youtube\.com/(?:shorts/|watch\?v=|embed/))([\w-]{11})', x.fonte)
    if x.so_gemini:
        if not youtube: sys.exit('--so-gemini funciona só com link público do YouTube.')
        return so_gemini(f'https://www.youtube.com/watch?v={youtube.group(1)}', x)
    if re.match(r'https?://', video):
        video = os.path.join(x.saida, 'referencia.mp4')
        r = sh('yt-dlp', '-f', 'mp4/bv*+ba/b', '--merge-output-format', 'mp4', '-o', video, x.fonte)
        if r.returncode and youtube:
            # O YouTube costuma bloquear downloads da nuvem ("confirme que não é um robô")
            r = sh('yt-dlp', '--extractor-args', 'youtube:player_client=android_vr', '-f', 'b', '-o', video, x.fonte)
        if r.returncode and youtube and x.gemini:
            print('Download bloqueado pelo YouTube; o Gemini vai assistir pelo link.', file=sys.stderr)
            return so_gemini(f'https://www.youtube.com/watch?v={youtube.group(1)}', x)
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
        modelo = x.modelo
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
