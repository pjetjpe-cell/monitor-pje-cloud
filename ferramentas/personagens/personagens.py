#!/usr/bin/env python3
"""Elenco da Di Pallacio: identidade travada, plano verificado e continuidade medida.

  python3 personagens.py elenco                       quem existe e o que falta
  python3 personagens.py cena sara --acao "..." --ambiente "..." --fala "..." [--continua]
  python3 personagens.py validar plano.json           barra erro ANTES de gastar crédito (código 1 se houver bloqueio)
  python3 personagens.py prompts plano.json           escreve o prompt de cada cena, com a identidade travada
  python3 personagens.py quadros clipe.mp4 --saida d  primeiro.png, ultimo.png e folha.png para o revisor
  python3 personagens.py emenda A.mp4 B.mp4           mede se B começa onde A terminou (código 1 se quebrou)
  python3 personagens.py rota fala --creditos c.json  próxima plataforma com saldo
  python3 personagens.py pagina                       regrava as regras usadas pelo Estúdio de Vídeo
"""
import argparse, json, os, re, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
NEGATIVO = 'no text, no captions, no logos, no watermark, no extra people, no extra fingers, no face morphing'


def juntar(pub, priv):
    """A cópia privada só acrescenta IDs, autorização e voz. Regra e aparência valem sempre as da ficha pública."""
    do = {p['id']: p for p in priv.get('personagens', [])}
    ps = [{**do.pop(p['id'], {}), **p, **{k: v for k, v in do_.items() if k in ('autorizacao', 'voz')}} for p in pub['personagens'] for do_ in [do.get(p['id'], {})]]
    return {**priv, **pub, 'personagens': ps + list(do.values())}


def carregar(caminho=None):
    ler = lambda c: json.load(open(c, encoding='utf8'))
    if caminho: return ler(caminho)
    el, local = ler(os.path.join(AQUI, 'elenco.json')), os.path.join(AQUI, 'elenco.local.json')
    return juntar(el, ler(local)) if os.path.exists(local) else el


def achar(el, pid):
    p = next((x for x in el['personagens'] if x['id'] == str(pid).lower()), None)
    if not p: raise ValueError(f'personagem desconhecido: {pid}. Existem: ' + ', '.join(x['id'] for x in el['personagens']))
    return p


def prompt_cena(p, acao, ambiente, fala='', camera='static medium shot', duracao=8, formato='9:16', continua=False, traje=''):
    if not p['travas']: raise ValueError(f"{p['nome']} não tem referência: crie a ficha antes de gerar cena")
    L = [f"{'Horizontal' if formato == '16:9' else 'Vertical'} {formato}, photorealistic, {duracao} seconds."]
    if continua: L.append('START FRAME: use the attached last frame of the previous clip as the exact first frame. Continue the same shot: same position, light, lens and background; no cut.')
    L.append('REFERENCE: the attached image is the only source for the face. Keep the identity exactly the same.')
    tr = (p.get('trajes') or {}).get(traje) if traje else None
    if traje and not tr: raise ValueError(f"{p['nome']} não tem o traje “{traje}” na ficha")
    looks = [t['en'] for t in p['travas'] if not tr or t['id'] not in tr['troca']] + ([tr['en']] if tr else [])
    L.append(f"CHARACTER (locked, do not change): {p['identidade_en']}, " + ', '.join(looks) + '.')
    L += [f'SETTING: {ambiente}.', f'ACTION: {acao}.', f'CAMERA: {camera}.']
    if fala: L.append(f'SPEECH: says in Brazilian Portuguese, natural Recife accent, exact words only, natural lip sync: "{fala}"')
    L.append(f'AVOID: {NEGATIVO}.')
    return '\n'.join(L)


def validar(plano, el):
    """Devolve [(nivel, cena, mensagem)]. nivel: bloqueio | aviso."""
    r, R, ant = [], el['regras'], None
    cenas = plano.get('cenas') or []
    if not cenas: return [('bloqueio', 0, 'o plano não tem cenas')]
    for i, c in enumerate(cenas, 1):
        b = lambda m: r.append(('bloqueio', i, m)); a = lambda m: r.append(('aviso', i, m))
        dur, fala = float(c.get('duracao') or 0), (c.get('fala') or '').strip()
        p = None
        if c.get('personagem'):
            try: p = achar(el, c['personagem'])
            except ValueError as e: b(str(e))
        if p:
            if not p['travas']: b(f"{p['nome']} não tem imagem de referência; a IA inventaria o rosto")
            txt = ' '.join(str(c.get(k) or '') for k in ('acao', 'ambiente', 'roupa', 'visual'))
            for rx in p['contradiz']:
                m = re.search(rx, txt, re.I)
                if m: b(f"contradiz a ficha de {p['nome']}: “{m.group(0)}”")
            if c.get('traje') and c['traje'] not in (p.get('trajes') or {}): b(f"{p['nome']} não tem o traje “{c['traje']}” na ficha")
            for x, onde in [(x, txt) for x in R.get('cenario_real', [])] + [(x, fala) for x in p.get('nao_dizer', [])]:
                m = re.search(x['re'], onde, re.I)
                if m: b(f"“{m.group(0)}”: {x['motivo']}")
            if not (c.get('ambiente') or '').strip(): b('falta o ambiente; sem ele a IA inventa o cenário')
            if not (c.get('acao') or '').strip(): b('falta a ação')
            if dur > R['duracao_max']: b(f"{dur:g} s passa do limite de {R['duracao_max']} s por clipe; divida e use a continuação")
            if p['autorizacao']['situacao'] == 'pendente': a(f"{p['nome']}: sem autorização registrada; serve para rascunho, não para publicar nem clonar a voz")
        if dur <= 0: b('duração inválida')
        elif fala:
            n = len(fala.split()); cabe = dur * R['palavras_por_segundo']
            if n > cabe + 1: b(f'{n} palavras não cabem em {dur:g} s (máximo {int(cabe)}); a boca atropela a fala')
        for x in ([] if plano.get('livre') else R['proibidas']):
            m = re.search(x['re'], fala, re.I)
            if m: b(f"“{m.group(0)}”: {x['motivo']}")
        if not (c.get('fonte') or '').strip():
            for x in R['exige_fonte']:
                m = re.search(x['re'], fala, re.I)
                if m: b(f"“{m.group(0)}”: {x['motivo']}")
        if c.get('continua'):
            if ant is None: b('a primeira cena não pode ser continuação')
            else:
                if ant.get('personagem') != c.get('personagem'): b('continuação com outro personagem: use corte')
                if (ant.get('traje') or '') != (c.get('traje') or ''): b('continuação com outra roupa: use corte')
                if (ant.get('ambiente') or '').strip().lower() != (c.get('ambiente') or '').strip().lower(): b('continuação com outro ambiente: use corte')
        ant = c
    return r


def rota(el, tarefa, creditos=None):
    """Primeira plataforma que faz a tarefa e ainda tem saldo. Saldo desconhecido passa, com aviso."""
    creditos = creditos or {}
    ok, fora = [], []
    for p in el['plataformas']:
        if tarefa not in p['faz']: continue
        s = creditos.get(p['id'])
        (fora if s is not None and float(s) <= 0 else ok).append((p, s))
    return ok, fora


def pagina():
    """As regras da página saem daqui, para o estúdio e a linha de comando nunca divergirem."""
    el = carregar(os.path.join(AQUI, 'elenco.json'))
    return '// Gerado por personagens.py pagina. Não edite à mão.\nwindow.REGRAS_VIDEO = ' + json.dumps({k: el[k] for k in ('personagens', 'regras', 'plataformas')}, ensure_ascii=False) + ';\n'


PAGINA = os.path.join(AQUI, '..', 'artefato', 'regras-video.js')


def _ff(*a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)
def _dur(v): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True, check=True).stdout.strip())


def quadros(video, saida, n=6):
    os.makedirs(saida, exist_ok=True); d = _dur(video); j = lambda x: os.path.join(saida, x)
    _ff('-i', video, '-frames:v', '1', j('primeiro.png'))
    _ff('-sseof', '-0.4', '-i', video, '-update', '1', j('ultimo.png'))
    _ff('-i', video, '-vf', f'fps={n}/{d},scale=-2:640,tile={n}x1:padding=6', '-frames:v', '1', j('folha.png'))
    return [j(x) for x in ('primeiro.png', 'ultimo.png', 'folha.png')]


def emenda(a, b):
    """Diferença entre o fim de A e o começo de B, de 0 (igual) a 100."""
    import numpy as np
    from PIL import Image
    with tempfile.TemporaryDirectory() as t:
        fa, fb = quadros(a, t + '/a')[1], quadros(b, t + '/b')[0]
        A, B = (np.asarray(Image.open(f).convert('RGB').resize((180, 320)), float) for f in (fa, fb))
    dif = float(np.abs(A - B).mean() / 255 * 100); cor = float(np.abs(A.mean((0, 1)) - B.mean((0, 1))).max() / 255 * 100)
    v = 'perfeita' if dif < 3 and cor < 2 else 'aceitavel' if dif < 7 and cor < 4 else 'quebrada'
    return {'diferenca': round(dif, 2), 'mudanca_de_cor': round(cor, 2), 'veredito': v}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='c', required=True)
    s.add_parser('elenco'); s.add_parser('pagina'); x = s.add_parser('cena'); x.add_argument('id')
    for k in ('acao', 'ambiente'): x.add_argument('--' + k, required=True)
    x.add_argument('--fala', default=''); x.add_argument('--camera', default='static medium shot'); x.add_argument('--duracao', type=int, default=8); x.add_argument('--formato', default='9:16'); x.add_argument('--continua', action='store_true')
    for k in ('validar', 'prompts'): s.add_parser(k).add_argument('plano')
    x = s.add_parser('quadros'); x.add_argument('video'); x.add_argument('--saida', default='quadros')
    x = s.add_parser('emenda'); x.add_argument('a'); x.add_argument('b')
    x = s.add_parser('rota'); x.add_argument('tarefa'); x.add_argument('--creditos')
    a = ap.parse_args(); el = carregar()
    if a.c == 'elenco':
        for p in el['personagens']: print(f"{p['nome']:8} {p['situacao']:15} voz: {p['voz']['situacao']:45} autorização: {p['autorizacao']['situacao']}")
    elif a.c == 'pagina': open(PAGINA, 'w', encoding='utf8').write(pagina())
    elif a.c == 'cena': print(prompt_cena(achar(el, a.id), a.acao, a.ambiente, a.fala, a.camera, a.duracao, a.formato, a.continua))
    elif a.c in ('validar', 'prompts'):
        pl = json.load(open(a.plano, encoding='utf8')); r = validar(pl, el); bl = [x for x in r if x[0] == 'bloqueio']
        for n, i, m in r: print(f'[{n}] cena {i}: {m}', file=sys.stderr if a.c == 'prompts' else sys.stdout)
        if bl: print(f'REPROVADO: {len(bl)} bloqueio(s). Corrija antes de gerar.', file=sys.stderr); return 1
        if a.c == 'validar': print(f"APROVADO: {len(pl['cenas'])} cena(s).")
        else:
            for i, c in enumerate(pl['cenas'], 1):
                if c.get('personagem'): print(f"## Cena {i}\n{prompt_cena(achar(el, c['personagem']), c['acao'], c['ambiente'], c.get('fala', ''), c.get('camera') or 'static medium shot', int(c['duracao']), pl.get('formato', '9:16'), bool(c.get('continua')), c.get('traje') or '')}\n")
                else: print(f"## Cena {i}\n(sem personagem: gerar em código no Estúdio) {c.get('visual') or c.get('acao') or ''}\n")
    elif a.c == 'quadros': print('\n'.join(quadros(a.video, a.saida)))
    elif a.c == 'emenda': r = emenda(a.a, a.b); print(json.dumps(r, ensure_ascii=False)); return int(r['veredito'] == 'quebrada')
    elif a.c == 'rota':
        ok, fora = rota(el, a.tarefa, json.load(open(a.creditos)) if a.creditos else None)
        for p, _ in fora: print(f"sem saldo: {p['nome']}")
        if not ok: print('NENHUMA plataforma com saldo. Salve o plano e avise: esperar a renovação ou comprar créditos.'); return 1
        p, sd = ok[0]; print(f"USAR: {p['nome']} (saldo {sd if sd is not None else 'desconhecido: ' + p['limite']}; acesso: {p['acesso']})")
        if len(ok) > 1: print('depois: ' + ', '.join(q['nome'] for q, _ in ok[1:]))
    return 0


if __name__ == '__main__':
    try: sys.exit(main())
    except (ValueError, FileNotFoundError, subprocess.CalledProcessError) as e: sys.exit(f'erro: {e}')
