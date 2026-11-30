#!/usr/bin/env python3
"""Gera a planilha da varredura a partir do estados.json do ativador.
   python3 planilha.py estados.json saida.xlsx [--titulo "Ipojuca x GAV (nov-2026)"]
Dados de cliente: o resultado vai para o Drive privado, nunca para o repositório."""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
ent, sai = sys.argv[1], sys.argv[2]
titulo = sys.argv[sys.argv.index('--titulo') + 1] if '--titulo' in sys.argv else 'Ipojuca x GAV'
E = json.load(open(ent))['estados']
E.sort(key=lambda e: (e['advogado'], e['vara'], e['numero']))
principal = [e for e in E if e['gav'] and e['ipojuca']]; fora = [e for e in E if not (e['gav'] and e['ipojuca'])]
H = PatternFill('solid', fgColor='17233A'); HF = Font(bold=True, color='FFFFFF'); fio = Side(style='thin', color='D0D5DD'); B = Border(left=fio, right=fio, top=fio, bottom=fio)
cores = {'DEFERIDA': 'C6EFCE', 'DEFERIDA EM PARTE': 'E2EFDA', 'INDEFERIDA': 'F8CBAD', 'SEM DECISÃO': 'FFF2CC'}
def folha(ws, cab, linhas, larg):
    ws.append(cab)
    for c in ws[1]: c.fill = H; c.font = HF; c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = B
    for l in linhas: ws.append(l)
    for r in ws.iter_rows(min_row=2):
        for c in r: c.alignment = Alignment(wrap_text=True, vertical='top'); c.border = B
    for i, w in enumerate(larg, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'D2'; ws.auto_filter.ref = ws.dimensions
wb = Workbook(); ws = wb.active; ws.title = titulo[:31]
folha(ws, ['Advogado', 'Vara', 'Processo', 'Cliente(s)', 'Réu', 'Distribuído em', 'Liminar / tutela', 'Fase', 'Última movimentação', 'Próxima providência', 'Alertas', 'Observação'],
      [[e['advogado'], e['vara'], e['numero'], e['autores'], e['reu'], e['distribuicao'], e['liminar']['status'], e['fase'], e['ultimaMovimentacao'], '\n'.join(e['proxima']), '\n'.join(e['alertas']), 'Pedido à parte: fora do período da busca' if e['extra'] else ''] for e in principal], [16, 10, 26, 32, 30, 12, 16, 30, 38, 60, 48, 22])
for r in ws.iter_rows(min_row=2): r[6].fill = PatternFill('solid', fgColor=cores.get(r[6].value, 'FFFFFF'))
wa = wb.create_sheet('Ativador (fase e prazos)')
folha(wa, ['Advogado', 'Vara', 'Processo', 'Cliente(s)', 'Fase', 'Liminar', 'Custas (o que a consulta pública mostra)', 'Citação', 'Data da citação', 'Prazo de revelia (estimado)', 'Contestação', 'Réplica', 'Alertas'],
      [[e['advogado'], e['vara'], e['numero'], e['autores'], e['fase'], e['liminar']['status'], e['custas']['status'] + (' — ' + e['custas']['detalhe'] if e['custas']['detalhe'] else ''), e['citacao']['status'], e['citacao']['data'], e['citacao']['prazoRevelia'], e['contestacao'], e['replica'], '\n'.join(e['alertas'])] for e in principal], [16, 10, 26, 32, 34, 16, 60, 24, 14, 16, 18, 18, 48])
wf = wb.create_sheet('Fora do filtro')
folha(wf, ['Advogado', 'Vara / órgão', 'Processo', 'Cliente(s)', 'Réu / parte contrária', 'Por que ficou de fora', 'Fase', 'Última movimentação'],
      [[e['advogado'], e['vara'], e['numero'], e['autores'], e['reu'], ('Não é Ipojuca; ' if not e['ipojuca'] else '') + ('sem GAV como parte' if not e['gav'] else 'GAV é parte'), e['fase'], e['ultimaMovimentacao']] for e in fora], [16, 40, 26, 30, 36, 30, 34, 38])
wn = wb.create_sheet('Como ler')
for l in ['Fonte: Consulta Pública do PJe/TJPE (sem login). Busca por OAB com data de autuação no período informado.',
          'Entram processos em que o advogado consta como representante; processo só de outro advogado do escritório pode não aparecer.',
          'Liminar: lida nas movimentações e no texto das decisões públicas. "SEM DECISÃO" = nenhuma decisão sobre tutela/liminar foi proferida.',
          'Custas: a consulta pública NÃO mostra guia, boleto nem comprovante de pagamento. Conferir "Guias/Custas" na tela logada.',
          'Prazo de revelia: 15 dias úteis (CPC 335 e 219) do 1º dia útil seguinte à citação; estimativa, sem feriado local. Conferir sempre.',
          'Regras: ferramentas/pje/estagio.mjs. Esta planilha tem dados de cliente: fica só no Drive privado.']: wn.append([l])
wn.column_dimensions['A'].width = 150
wb.save(sai); print(len(principal), 'principal;', len(fora), 'fora')
