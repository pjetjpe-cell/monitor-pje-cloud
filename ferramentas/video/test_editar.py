import os, subprocess, tempfile, unittest
from editar import blocos, legenda_ass, montar, silencio, vertical, ficha
def gera(cam, *a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a, '-pix_fmt', 'yuv420p', cam], check=True)
def cor(cam, c='0x204060', s='360x640', d='2'): gera(cam, '-f', 'lavfi', '-i', f'color=c={c}:s={s}:r=24', '-t', d)
class T(unittest.TestCase):
    def setUp(self): self.d = tempfile.TemporaryDirectory(); self.j = lambda x: os.path.join(self.d.name, x)
    def tearDown(self): self.d.cleanup()
    def test_blocos(self):
        b = blocos('Antes de assinar, leia com calma a cláusula de rescisão.', 1, 5)
        self.assertEqual(' '.join(x[2] for x in b), 'Antes de assinar, leia com calma a cláusula de rescisão.')
        self.assertTrue(all(len(x[2].split()) <= 4 for x in b)); self.assertEqual((b[0][0], b[-1][1]), (1, 5))
        self.assertTrue(all(b[i][1] == b[i + 1][0] for i in range(len(b) - 1))); self.assertEqual(blocos('', 0, 3), [])
    def test_quebra_bonita(self):
        q = lambda s: [x[2] for x in blocos(s, 0, 5)]
        self.assertEqual(q('Oi, eu sou a Sara. Antes de assinar, leia com calma a cláusula de rescisão.'), ['Oi, eu sou', 'a Sara.', 'Antes de assinar,', 'leia com calma', 'a cláusula de rescisão.'])
        self.assertEqual(q('Ela mostra o que acontece se você quiser desistir do contrato.')[0], 'Ela mostra'); self.assertEqual(' '.join(q('a a a a a a')), 'a a a a a a')
    def test_legenda_nao_injeta(self): self.assertNotIn('{', legenda_ass([(0, 1, r'a{\b1}b')], 1080, 1920))
    def test_montar_mudo(self):
        cor(self.j('x-cena1.mp4')); cor(self.j('x-cena2.mp4'), '0x604020'); cor(self.j('reprovado-cena1.mp4'))
        pl = {'formato': '9:16', 'cenas': [{'personagem': 'sara', 'fala': 'Sou a Sara.'}, {'personagem': 'sara', 'fala': 'Leia o contrato.'}]}
        r = montar(pl, self.d.name, self.j('f.mp4')); self.assertEqual((r['largura'], r['altura'], r['som']), (1080, 1920, False)); self.assertAlmostEqual(r['duracao'], 4, delta=.2)
        q = lambda n: subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '1', '-i', self.j(n), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        montar(pl, self.d.name, self.j('s.mp4'), legenda=False, tarja=''); self.assertGreater(max(q('f.mp4')), 200); self.assertLess(max(q('s.mp4')), 120)
    def test_montar_voz_e_erros(self):
        cor(self.j('cena1.mp4')); gera(self.j('v.wav'), '-f', 'lavfi', '-i', 'sine=300', '-t', '1')
        r = montar({'cenas': [{'fala': 'Oi'}]}, self.d.name, self.j('f.mp4'), voz=self.j('v.wav')); self.assertTrue(r['som']); self.assertAlmostEqual(r['duracao'], 2, delta=.2)
        with self.assertRaises(ValueError): montar({'cenas': [{}, {}]}, self.d.name, self.j('g.mp4'))
        with self.assertRaises(ValueError): montar({'cenas': [{}]}, self.d.name, self.j('g.mp4'), som=True)
    def test_silencio(self):
        gera(self.j('b.mp4'), '-f', 'lavfi', '-i', 'color=c=blue:s=320x180:r=30', '-f', 'lavfi', '-i', "aevalsrc='if(between(t,2,4),0,0.3*sin(2*PI*300*t))'", '-t', '6')
        r = silencio(self.j('b.mp4'), self.j('l.mp4')); self.assertEqual(r['cortes'], 1); self.assertAlmostEqual(r['depois'], 4.24, delta=.25)
        cor(self.j('m.mp4'))
        with self.assertRaises(ValueError): silencio(self.j('m.mp4'), self.j('n.mp4'))
    def test_vertical(self):
        cor(self.j('h.mp4'), s='640x360', d='1'); r = vertical(self.j('h.mp4'), self.j('v.mp4')); self.assertEqual((r['largura'], r['altura']), (1080, 1920))
if __name__ == '__main__': unittest.main()
