#!/usr/bin/env python3
"""Passo 6: transforma o plano de edição (modelos/plano.json) nos prompts do Google Flow.

Cada plano com "gerar": "flow" vira um bloco pronto para colar no Flow (Veo), sempre com o mesmo
prefixo de estilo, para os planos parecerem do mesmo filme. Planos de texto/gráfico ficam para o
Estúdio (render em código) e não gastam crédito.

  python3 plano_para_flow.py plano.json > flow_prompts.md
"""
import json, sys

p = json.load(open(sys.argv[1]))
prefixo = p.get('estilo_prefixo', '')
print(f"# {p.get('titulo', 'Plano')} — prompts para o Google Flow\n")
print(f"Formato {p.get('formato', '9:16')} · modelo sugerido: {p.get('modelo_flow', 'Veo (Fast para testes, Quality para a versão final)')}\n")
gasto = 0
for i, c in enumerate(p['planos'], 1):
    if c.get('gerar') != 'flow':
        print(f"## {i:02d} · {c['tempo']} · fica no Estúdio ({c.get('tipo', 'gráfico')})\n{c.get('tela', '')}\n"); continue
    modo = c.get('modo', 'Text to Video')
    print(f"## {i:02d} · {c['tempo']} · Flow: {modo}")
    if c.get('quadro_inicial'): print(f"Quadro inicial: `{c['quadro_inicial']}`" + (f" · final: `{c['quadro_final']}`" if c.get('quadro_final') else ''))
    print('```')
    print(f"{prefixo} {c['prompt']}".strip())
    if c.get('camera'): print(f"Camera: {c['camera']}.")
    if c.get('audio'): print(f"Audio: {c['audio']}.")
    print('```')
    print(f"Batida: {c.get('batida', '-')} · Narração por cima: {c.get('narracao', '-')}\n")
    gasto += 1
print(f"---\n{gasto} geração(ões) no Flow. Gere 2 variações de cada e baixe só a melhor.")
