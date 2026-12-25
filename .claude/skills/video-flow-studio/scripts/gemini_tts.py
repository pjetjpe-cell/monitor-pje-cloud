#!/usr/bin/env python3
"""Narração com as vozes do Google AI Studio (Gemini TTS).

O estilo é instrução em linguagem natural, então dá para pedir sotaque, ritmo e emoção
(ex.: "Fale como um advogado pernambucano, de Recife, tom firme e acolhedor").

  # 6 amostras da mesma frase para escolher a voz (como no vídeo de referência)
  python3 gemini_tts.py amostras --texto "Você ainda paga cota de resort que não usa?" --saida amostras/
  # uma fala
  python3 gemini_tts.py falar --texto "..." --voz Orus --estilo "sotaque pernambucano" --saida fala.wav
  # roteiro inteiro: lê cenas[].locucao (ou fala) de um projeto do Estúdio e grava voz/NN.wav
  python3 gemini_tts.py roteiro projeto.json --voz Orus --estilo "..." --pasta voz/
"""
import argparse, base64, json, os, sys, time, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gemini import escolher, gerar, partes

# Vozes pré-definidas do Gemini TTS (conferir a lista atual no AI Studio > Generate speech)
VOZES = ['Zephyr', 'Puck', 'Charon', 'Kore', 'Fenrir', 'Leda', 'Orus', 'Aoede', 'Callirrhoe', 'Autonoe',
         'Enceladus', 'Iapetus', 'Umbriel', 'Algieba', 'Despina', 'Erinome', 'Algenib', 'Rasalgethi',
         'Laomedeia', 'Achernar', 'Alnilam', 'Schedar', 'Gacrux', 'Pulcherrima', 'Achird',
         'Zubenelgenubi', 'Vindemiatrix', 'Sadachbia', 'Sadaltager', 'Sulafat']
AMOSTRA = ['Charon', 'Orus', 'Fenrir', 'Kore', 'Aoede', 'Leda']  # 3 masculinas, 3 femininas
VOZ_PADRAO = 'Orus'  # voz da marca, escolhida pelo escritório em 25/12/2026
ESTILO_PADRAO = ('Locutor nascido em Recife, com sotaque pernambucano natural e marcante, voz humana, '
                 'tom confiante e próximo, como um advogado explicando algo importante a um cliente')
NOTAS_PADRAO = 'Ritmo de conversa, sem pressa. Pausa curta depois de perguntas.'


def roteiro_tts(texto, estilo, notas=NOTAS_PADRAO):
    # Formato do guia de TTS do Gemini: a voz segue o perfil e as notas e lê só a TRANSCRIÇÃO.
    # (Direção e texto na mesma linha fazem o modelo ler a direção em voz alta.)
    if not estilo: return texto
    return f'# PERFIL DE ÁUDIO\n{estilo}\n\n### NOTAS DO DIRETOR\n{notas}\n\n#### TRANSCRIÇÃO\n{texto}'


def aparar(pcm, taxa, limiar=500, folga=0.12):
    # Corta o silêncio das pontas (blocos de 20 ms abaixo do limiar), deixando uma folga natural
    import array
    a = array.array('h', pcm); bloco = int(taxa * 0.02)
    ativos = [i for i in range(0, len(a), bloco) if max((abs(v) for v in a[i:i + bloco]), default=0) > limiar]
    if not ativos: return pcm
    ini = max(0, ativos[0] - int(taxa * folga)); fim = min(len(a), ativos[-1] + bloco + int(taxa * folga))
    return a[ini:fim].tobytes()


def modelos_tts(preferido=None):
    """Modelo pedido primeiro; depois os outros modelos de voz, como reserva (cada um tem a sua cota)."""
    from _gemini import modelos
    todos = [m['name'] for m in modelos() if 'tts' in m['name'] and 'lite' not in m['name']]
    todos.sort(key=lambda n: ('flash' not in n, n), reverse=False)
    primeiro = preferido or escolher('tts', preferir=('flash',))
    return [primeiro] + [m for m in todos if m != primeiro]


def falar(texto, voz, estilo, saida, modelo=None):
    corpo = {'contents': [{'parts': [{'text': roteiro_tts(texto, estilo)}]}],
             'generationConfig': {'responseModalities': ['AUDIO'],
                                  'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voz}}}}}
    # Português falado: ~2,3 palavras/s. Bem acima disso, o modelo repetiu o texto ou leu a direção.
    limite = len(texto.split()) / 2.3 * 1.7 + 3.0
    for m in (modelo if isinstance(modelo, list) else modelos_tts(modelo)):
        for tentativa in range(2):  # 2 por modelo: a cota diária é pequena
            dado = next((p['inlineData'] for p in partes(gerar(m, corpo)) if 'inlineData' in p), None)
            if not dado:
                time.sleep(2); continue
            taxa = int(next((x.split('=')[1] for x in dado.get('mimeType', '').split(';') if 'rate=' in x), 24000))
            pcm = aparar(base64.b64decode(dado['data']), taxa)
            if len(pcm) / 2 / taxa <= limite:
                os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
                with wave.open(saida, 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(pcm)
                print(f'{saida}  ({len(pcm) / 2 / taxa:.1f} s, voz {voz}, {m})')
                return saida
            print(f'  {voz} em {m}: {len(pcm) / 2 / taxa:.1f} s para {len(texto.split())} palavras '
                  f'(máx. {limite:.1f} s); gerando de novo', file=sys.stderr)
        print(f'  {m} não entregou áudio limpo; tentando o próximo modelo de voz', file=sys.stderr)
    sys.exit(f'Não consegui um áudio limpo da voz {voz} em nenhum modelo de voz.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('amostras'); a.add_argument('--texto', required=True); a.add_argument('--saida', default='amostras')
    a.add_argument('--estilo', default=ESTILO_PADRAO); a.add_argument('--vozes', default=','.join(AMOSTRA))
    f = sub.add_parser('falar'); f.add_argument('--texto', required=True); f.add_argument('--voz', default=VOZ_PADRAO)
    f.add_argument('--estilo', default=ESTILO_PADRAO); f.add_argument('--saida', required=True)
    for sp in (a, f): sp.add_argument('--modelo', help='força um modelo (ex.: models/gemini-2.5-flash-preview-tts)')
    r = sub.add_parser('roteiro'); r.add_argument('projeto'); r.add_argument('--modelo'); r.add_argument('--voz', default=VOZ_PADRAO)
    r.add_argument('--estilo', default=ESTILO_PADRAO); r.add_argument('--pasta', default='voz')
    sub.add_parser('vozes')
    x = ap.parse_args()
    if x.cmd == 'vozes':
        print('\n'.join(VOZES)); return
    modelo = modelos_tts(x.modelo)
    if x.cmd == 'amostras':
        for v in x.vozes.split(','):
            falar(x.texto, v.strip(), x.estilo, os.path.join(x.saida, f'{v.strip()}.wav'), modelo)
    elif x.cmd == 'falar':
        falar(x.texto, x.voz, x.estilo, x.saida, modelo)
    else:
        p = json.load(open(x.projeto))
        for i, c in enumerate(p['cenas']):
            t = c.get('locucao') or c.get('fala')
            if t: falar(t, x.voz, x.estilo, os.path.join(x.pasta, f'{i:02d}.wav'), modelo)


if __name__ == '__main__':
    main()
