"""Acesso mínimo à API do Google AI Studio (Gemini) só com a biblioteca padrão.

A chave vem de GEMINI_API_KEY. Numa sessão de nuvem do Claude a chave pode ficar salva no
ambiente: o proxy injeta o cabeçalho e GEMINI_API_KEY pode ser qualquer valor ("proxy").
"""
import base64, json, os, sys, urllib.error, urllib.request

BASE = 'https://generativelanguage.googleapis.com/v1beta'


def _req(url, corpo=None, metodo=None, _tentativa=0):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(url, data=dados, method=metodo or ('POST' if dados else 'GET'))
    r.add_header('x-goog-api-key', os.environ.get('GEMINI_API_KEY', 'proxy'))
    if dados: r.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(r, timeout=600) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors='replace')[:1500]
        if e.code == 429 and _tentativa < 4 and 'PerDay' not in msg and 'per day' not in msg.lower():
            # limite por minuto do plano gratuito: espera o que a API pedir e tenta de novo
            import re, time
            m = re.search(r'retry in ([0-9.]+)s', msg)
            time.sleep(float(m.group(1)) + 2 if m else 30)
            return _req(url, corpo, metodo, _tentativa + 1)
        if e.code in (500, 502, 503, 504) and _tentativa < 3:
            import time
            time.sleep(5 * (_tentativa + 1))  # falha temporária do Google: tenta de novo
            return _req(url, corpo, metodo, _tentativa + 1)
        if e.code == 429 and 'limit: 0' in msg:
            sys.exit('Este modelo não tem cota no plano gratuito do AI Studio (limite 0). Ative o faturamento '
                     'no projeto do Google Cloud da chave ou faça este passo pela interface (AI Studio, app '
                     'Gemini ou Flow), que é gratuita.')
        if e.code == 429:
            import re
            m = re.search(r'model: ([\w.-]+)', msg); q = re.search(r'Please retry in ([^"]+?)\.', msg)
            sys.exit(f"Limite diário do plano gratuito atingido{' para ' + m.group(1) if m else ''}"
                     f"{'; volta em ' + q.group(1) if q else ''}. Use --modelo com outro modelo, que tem cota própria.")
        if e.code in (401, 403) or 'API_KEY_INVALID' in msg:
            sys.exit(f'Sem acesso à API do Gemini ({e.code}). Crie a chave em aistudio.google.com/apikey '
                     f'com a conta do escritório e defina GEMINI_API_KEY.\n{msg}')
        sys.exit(f'Erro {e.code} na API do Gemini: {msg}')


def modelos():
    """Lista os modelos disponíveis para a chave (nomes mudam: escolha pelo que a API devolve)."""
    out, token = [], ''
    while True:
        r = _req(f'{BASE}/models?pageSize=1000' + (f'&pageToken={token}' if token else ''))
        out += r.get('models', [])
        token = r.get('nextPageToken')
        if not token: return out


def escolher(palavra, preferir=('flash',), evitar=()):
    """Primeiro modelo cujo nome contém `palavra`, preferindo os que têm algum termo de `preferir`."""
    cands = [m['name'] for m in modelos() if palavra in m['name'] and not any(x in m['name'] for x in evitar)
             and 'generateContent' in m.get('supportedGenerationMethods', ['generateContent'])]
    if not cands: sys.exit(f'Nenhum modelo com "{palavra}" disponível para esta chave.')
    import re
    versao = lambda n: tuple(int(v) for v in re.findall(r'\d+', n.split('gemini-')[-1])[:2]) or (0,)
    # prefere: termo pedido, versão estável, versão cheia (não "lite") e a mais nova
    cands.sort(key=lambda n: (not any(p in n for p in preferir), 'preview' in n, 'lite' in n, tuple(-v for v in versao(n))))
    return cands[0]


def gerar(modelo, corpo):
    return _req(f'{BASE}/{modelo}:generateContent', corpo)


def partes(resposta):
    try:
        return resposta['candidates'][0]['content']['parts']
    except (KeyError, IndexError):
        sys.exit('Resposta sem conteúdo: ' + json.dumps(resposta)[:600])


def b64(arquivo):
    return base64.b64encode(open(arquivo, 'rb').read()).decode()
