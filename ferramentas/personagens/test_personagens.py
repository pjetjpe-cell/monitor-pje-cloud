import os, subprocess, tempfile, unittest
from personagens import PAGINA, pagina, carregar, achar, prompt_cena, validar, rota, emenda
EL = carregar()
def c(**k): return {**dict(personagem='sara', acao='smiles', ambiente='recepção clara', fala='Olá, eu sou a Sara.', duracao=6), **k}
def bloq(*cs): return ' | '.join(m for n, i, m in validar({'cenas': list(cs)}, EL) if n == 'bloqueio')
class T(unittest.TestCase):
    def test_ok(self): self.assertEqual(bloq(c()), '')
    def test_identidade_no_prompt(self):
        for p in EL['personagens']:
            if p['travas']:
                t = prompt_cena(p, 'x', 'y', 'z')
                for tr in p['travas']: self.assertIn(tr['en'], t)
    def test_sem_referencia(self):
        self.assertIn('inventaria', bloq(c(personagem='luan')))
        with self.assertRaises(ValueError): prompt_cena(achar(EL, 'luan'), 'x', 'y')
    def test_desconhecido(self): self.assertIn('desconhecido', bloq(c(personagem='pedro')))
    def test_contradicao(self):
        self.assertIn('contradiz', bloq(c(acao='Sara de cabelo preto acena')))
        self.assertIn('contradiz', bloq(c(personagem='weiden', acao='sem óculos, sorri')))
        self.assertIn('contradiz', bloq(c(personagem='gil', acao='com blazer risca de giz')))
    def test_fala_longa(self): self.assertIn('não cabem', bloq(c(fala='palavra ' * 40, duracao=8)))
    def test_clipe_longo(self): self.assertIn('limite', bloq(c(duracao=20)))
    def test_oab(self):
        for f in ('Garantimos a devolução do seu dinheiro', 'A análise é gratuita', 'Entre com uma ação agora', 'Somos o melhor escritório'): self.assertIn('Provimento', bloq(c(fala=f)), f)
        self.assertEqual(bloq(c(fala='Leia o contrato antes de decidir.')), '')
    def test_fonte(self):
        self.assertIn('sem fonte', bloq(c(fala='A retenção chega a 50% do valor')))
        self.assertIn('sem fonte', bloq(c(fala='Segundo a Lei 13.786')))
        self.assertEqual(bloq(c(fala='A retenção chega a 50% do valor', fonte='Lei 4.591/64, art. 67-A')), '')
    def test_continuacao(self):
        self.assertIn('primeira cena', bloq(c(continua=True)))
        self.assertIn('outro ambiente', bloq(c(), c(continua=True, ambiente='praia')))
        self.assertIn('outro personagem', bloq(c(), c(continua=True, personagem='gil')))
        self.assertEqual(bloq(c(), c(continua=True)), '')
    def test_autorizacao_e_aviso(self):
        r = validar({'cenas': [c(personagem='weiden')]}, EL); self.assertTrue(any(n == 'aviso' and 'autorização' in m for n, _, m in r)); self.assertFalse([x for x in r if x[0] == 'bloqueio'])
    def test_livre_e_oculos(self):
        f = c(fala='A entrada é gratuita'); self.assertEqual([x for x in validar({'livre': True, 'cenas': [f]}, EL) if x[0] == 'bloqueio'], [])
        self.assertIn('contradiz', bloq(c(acao='ajusta os óculos'))); self.assertEqual(bloq(c(acao='sem óculos, acena')), '')
    def test_pagina_em_dia(self): self.assertEqual(open(PAGINA, encoding='utf8').read(), pagina())
    def test_rota(self):
        ok, fora = rota(EL, 'fala', {'vids': 0}); self.assertEqual(ok[0][0]['id'], 'flow'); self.assertEqual(fora[0][0]['id'], 'vids')
        self.assertEqual(rota(EL, 'voz', {'aistudio_api': 0, 'higgsfield': 0})[0], [])
    def test_emenda(self):
        with tempfile.TemporaryDirectory() as t:
            f = lambda n, src: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', src, '-t', '1', '-pix_fmt', 'yuv420p', os.path.join(t, n)], check=True)
            f('a.mp4', 'color=c=0x204060:s=180x320'); f('b.mp4', 'color=c=0x204060:s=180x320'); f('c.mp4', 'color=c=0xC04060:s=180x320')
            self.assertEqual(emenda(t + '/a.mp4', t + '/b.mp4')['veredito'], 'perfeita'); self.assertEqual(emenda(t + '/a.mp4', t + '/c.mp4')['veredito'], 'quebrada')
if __name__ == '__main__': unittest.main()
