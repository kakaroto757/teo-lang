import unittest

from tests.util import rodar


class TesteFluxo(unittest.TestCase):
    def test_se_senao(self):
        codigo = ('se: 1 == 2\n'
                  '    esc: "sim"\n'
                  'senao:\n'
                  '    esc: "nao"\n'
                  'fim')
        self.assertIn("nao", rodar(codigo))

    def test_rep_contado(self):
        saida = rodar('rep: 3\n    esc: "x"\nfim')
        self.assertEqual(saida.count("x"), 3)

    def test_rep_enquanto(self):
        codigo = ('var: i = 0\n'
                  'rep: enquanto i < 3\n'
                  '    esc: i\n'
                  '    calc: i + 1 -> i\n'
                  'fim')
        self.assertEqual(rodar(codigo).split(), ["0", "1", "2"])

    def test_para_cada(self):
        codigo = ('lista: xs = ["a", "b", "c"]\n'
                  'para_cada: item em xs\n'
                  '    esc: item\n'
                  'fim')
        self.assertEqual(rodar(codigo).split(), ["a", "b", "c"])

    def test_func_e_chamada(self):
        codigo = ('func: dobrar\n'
                  '    calc: 6 * 7 -> r\n'
                  '    esc: r\n'
                  'fim\n'
                  'dobrar')
        self.assertIn("42", rodar(codigo))

    def test_tentar_se_falhar(self):
        codigo = ('tentar:\n'
                  '    calc: 1 / 0 -> r\n'
                  'se_falhar:\n'
                  '    esc: "recuperou"\n'
                  'fim')
        self.assertIn("recuperou", rodar(codigo))

    def test_se_acertar_inline(self):
        codigo = ('se: 2 == 2\n'
                  'fim\n'
                  'se acertar: esc: "certo"\n'
                  'se errar: esc: "errado"')
        saida = rodar(codigo)
        self.assertIn("certo", saida)
        self.assertNotIn("errado", saida)


if __name__ == "__main__":
    unittest.main()
