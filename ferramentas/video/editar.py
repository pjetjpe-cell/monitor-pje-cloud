#!/usr/bin/env python3
"""Edição sem gastar crédito: montar, legendar, cortar silêncio e virar vertical. Só precisa de ffmpeg.

  python3 editar.py montar plano.json --clipes pasta/ --saida final.mp4 [--voz voz.wav | --som] [--tarja "..."]
  python3 editar.py silencio bruto.mp4 --saida limpo.mp4 [--limite -35] [--pausa 0.5]
  python3 editar.py vertical deitado.mp4 --saida em_pe.mp4
  python3 editar.py ficha video.mp4                   tamanho, duração, som e volume

montar procura "...cena1.mp4", "...cena2.mp4" na pasta (ou o campo "arquivo" da cena), junta na ordem do
plano, escreve a fala como legenda em blocos curtos e põe a tarja de IA quando há personagem.
Sem --voz e sem --som o vídeo sai mudo, para nenhuma voz errada passar.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
TARJA = 'Personagem criado com IA'
LIGA = r'(?:[aoe]s?|[àá]s?|ao|um|uma|d[aeo]s?|n[ao]s?|em|com|por|para|pra|que|se|ou|sem|seu|sua)'
VOLUME = 'loudnorm=I=-14:TP=-1.5:LRA=11'


def _ff(*a, cwd=None): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True, cwd=cwd)


def ficha(v):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v], capture_output=True, text=True, check=True).stdout)
    vid = next((s for s in j['streams'] if s['codec_type'] == 'video'), {})
    return {'largura': vid.get('width'), 'altura': vid.get('height'), 'duracao': round(float(j['format']['duration']), 2), 'som': any(s['codec_type'] == 'audio' for s in j['streams'])}


def blocos(fala, ini, fim, n=4):
    """Divide a fala em blocos de até n palavras, com tempo proporcional ao tamanho. Quebra na pontuação,
    não deixa palavra sozinha no meio da frase nem linha terminando em artigo ou preposição."""
    g, at, ws = [], [], fala.split()
    for i, w in enumerate(ws):
        at.append(w); fim_frase = re.search(r'[.!?…]$', w)
        if fim_frase or (len(at) > 1 and re.search(r'[,;:]$', w)): g.append(' '.join(at)); at = []
        elif len(at) == n:
            k = n
            while k > 1 and re.fullmatch(LIGA, at[k - 1], re.I): k -= 1
            if k == n and len(at) > 2 and i + 1 < len(ws) and re.search(r'[.!?…]$', ws[i + 1]): k -= 1
            g.append(' '.join(at[:k])); at = at[k:]
    if at: g.append(' '.join(at))
    if not g: return []
    tot, t, r = sum(len(x) + 4 for x in g), ini, []
    for x in g:
        d = (fim - ini) * (len(x) + 4) / tot; r.append((round(t, 2), round(t + d, 2), x)); t += d
    return r


def _t(s): c = round(s * 100); return f'{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}'


def legenda_ass(itens, larg, alt, tarja='', total=0):
    limpa = lambda s: re.sub(r'[{}\\\n]', ' ', s)
    k = min(larg, alt) / 1080
    est = lambda nome, tam, cor, borda, alinha, margem: f'Style: {nome},Arial,{round(tam * k)},{cor},{cor},&H00401F0D,&H64000000,-1,0,0,0,100,100,0,0,1,{round(borda * k, 1)},0,{alinha},{round(70 * k)},{round(70 * k)},{round(margem * k)},1'
    L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {larg}', f'PlayResY: {alt}', 'WrapStyle: 0', '', '[V4+ Styles]',
         'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
         est('Fala', 74, '&H00FFFFFF', 6, 2, 400 if alt > larg else 90), est('Tarja', 36, '&H00FFFFFF', 3, 8, 70),
         '', '[Events]', 'Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
    if tarja: L.append(f'Dialogue: 0,{_t(0)},{_t(total)},Tarja,,0,0,0,,{limpa(tarja)}')
    L += [f'Dialogue: 1,{_t(a)},{_t(b)},Fala,,0,0,0,,{limpa(x)}' for a, b, x in itens]
    return '\n'.join(L) + '\n'


def achar_clipe(pasta, i, c):
    if c.get('arquivo'): v = [os.path.join(pasta, c['arquivo'])]
    else: v = [os.path.join(pasta, f) for f in sorted(os.listdir(pasta)) if re.search(rf'cena[-_ ]?0*{i}\.mp4$', f, re.I) and 'reprovad' not in f.lower()]
    v = [x for x in v if os.path.exists(x)]
    if len(v) != 1: raise ValueError(f'cena {i}: esperava 1 clipe em {pasta}, achei {len(v)}. Use o campo "arquivo" no plano.')
    return v[0]


def montar(plano, pasta, saida, voz=None, som=False, tarja=None, legenda=True):
    cenas = plano.get('cenas') or []
    if not cenas: raise ValueError('o plano não tem cenas')
    if voz and som: raise ValueError('escolha --voz ou --som')
    clipes = [achar_clipe(pasta, i, c) for i, c in enumerate(cenas, 1)]; fs = [ficha(c) for c in clipes]
    L, A = (1920, 1080) if plano.get('formato') == '16:9' else (1080, 1920)
    if som and not all(f['som'] for f in fs): raise ValueError('nem todo clipe tem som; use --voz ou monte mudo')
    if tarja is None: tarja = TARJA if any(c.get('personagem') for c in cenas) else ''
    itens, t = [], 0.0
    for c, f in zip(cenas, fs):
        if legenda: itens += blocos((c.get('legenda') or c.get('fala') or '').strip(), t + .2, t + f['duracao'] - .2)
        t += f['duracao']
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, 'l.ass'), 'w', encoding='utf8') as h: h.write(legenda_ass(itens, L, A, tarja, t))
        fc = ''.join(f'[{i}:v]scale={L}:{A}:force_original_aspect_ratio=increase,crop={L}:{A},fps=30,setsar=1,format=yuv420p[v{i}];' for i in range(len(clipes)))
        fc += ''.join(f'[v{i}]' + (f'[{i}:a]' if som else '') for i in range(len(clipes))) + f"concat=n={len(clipes)}:v=1:a={int(som)}[v]{'[a0]' if som else ''};[v]ass=l.ass[vo]"
        ent = [x for c in clipes for x in ('-i', os.path.abspath(c))]; au = []
        if som: fc += f';[a0]{VOLUME}[a]'; au = ['-map', '[a]']
        if voz: ent += ['-i', os.path.abspath(voz)]; fc += f';[{len(clipes)}:a]{VOLUME},apad[a]'; au = ['-map', '[a]']
        if au: au += ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        # O ffmpeg roda dentro da pasta temporária: assim o caminho do Windows (C:\...) não quebra o filtro.
        _ff(*ent, '-filter_complex', fc, '-map', '[vo]', *au, '-t', f'{t:.2f}', '-c:v', 'libx264', '-crf', 20, '-preset', 'fast', '-movflags', '+faststart', os.path.abspath(saida), cwd=d)
    r = ficha(saida)
    if abs(r['duracao'] - t) > .3: raise ValueError(f"montagem com {r['duracao']} s; as cenas somam {t:.2f} s")
    if voz and ficha(voz)['duracao'] > t + .1: r['aviso'] = 'a voz é mais longa que o vídeo e foi cortada no fim'
    return r


def trechos(v, limite=-35, pausa=.5, folga=.12):
    """Partes com som. Pausa menor que `pausa` fica, para a fala não soar picotada."""
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-vn', '-af', f'silencedetect=n={limite}dB:d={pausa}', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    ini = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', e)]; fim = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    tot = ficha(v)['duracao']; fim += [tot] * (len(ini) - len(fim)); r, p = [], 0.0
    for a, b in zip(ini, fim):
        a, b = max(0, a + folga) if a > .05 else 0, b - folga if b < tot - .05 else tot
        if b <= a: continue
        if a - p > .05: r.append((round(p, 3), round(a, 3)))
        p = b
    if tot - p > .05: r.append((round(p, 3), tot))
    return r


def silencio(v, saida, limite=-35, pausa=.5):
    if not ficha(v)['som']: raise ValueError('o vídeo não tem som; não dá para achar silêncio')
    tr = trechos(v, limite, pausa)
    if not tr: raise ValueError('só achei silêncio; aumente o limite (ex.: --limite -45)')
    fc = ''.join(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];' for i, (a, b) in enumerate(tr))
    fc += ''.join(f'[v{i}][a{i}]' for i in range(len(tr))) + f'concat=n={len(tr)}:v=1:a=1[v][a]'
    _ff('-i', v, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', 19, '-c:a', 'aac', '-movflags', '+faststart', saida)
    return {'antes': ficha(v)['duracao'], 'depois': ficha(saida)['duracao'], 'cortes': len(tr) - 1}


def vertical(v, saida):
    _ff('-i', v, '-filter_complex', 'split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[f];[b]scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2[p];[f][p]overlay=(W-w)/2:(H-h)/2,setsar=1', '-c:v', 'libx264', '-crf', 20, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', saida)
    return ficha(saida)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True)
    x = s.add_parser('montar'); x.add_argument('plano'); x.add_argument('--clipes', required=True); x.add_argument('--saida', required=True); x.add_argument('--voz'); x.add_argument('--som', action='store_true'); x.add_argument('--tarja'); x.add_argument('--sem-legenda', action='store_true')
    x = s.add_parser('silencio'); x.add_argument('video'); x.add_argument('--saida', required=True); x.add_argument('--limite', type=float, default=-35); x.add_argument('--pausa', type=float, default=.5)
    x = s.add_parser('vertical'); x.add_argument('video'); x.add_argument('--saida', required=True); s.add_parser('ficha').add_argument('video')
    a = ap.parse_args()
    if not shutil.which('ffmpeg'): raise ValueError('ffmpeg não encontrado')
    if a.c == 'montar':
        with open(a.plano, encoding='utf8') as h: pl = json.load(h)
        r = montar(pl, a.clipes, a.saida, a.voz, a.som, a.tarja, not a.sem_legenda)
    elif a.c == 'silencio': r = silencio(a.video, a.saida, a.limite, a.pausa)
    elif a.c == 'vertical': r = vertical(a.video, a.saida)
    else: r = ficha(a.video)
    print(json.dumps(r, ensure_ascii=False)); return 0


if __name__ == '__main__':
    try: sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as e: sys.exit(f'erro: {e}')
