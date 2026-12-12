import unittest

from tests.util import rodar


class TesteTexto(unittest.TestCase):
    def test_juntar_e_contem(self):
        saida = rodar('juntar: "ab", "cd" -> s\nesc: s')
        self.assertIn("abcd", saida)

    def test_maiusculo_minusculo(self):
        self.assertIn("AB", rodar('esc: maiusculo: "ab"'))
        self.assertIn("ab", rodar('esc: minusculo: "AB"'))

    def test_tamanho_e_fatiar(self):
        self.assertIn("5", rodar('tamanho: "abcde" -> t\nesc: t'))
        self.assertIn("bc", rodar('esc: fatiar: "abcd", 1, 3'))

    def test_substituir(self):
        self.assertIn("olá", rodar('esc: substituir: "ola", "ola", "olá"'))


class TesteListas(unittest.TestCase):
    def test_add_pegar(self):
        codigo = ('lista: xs = [1, 2]\n'
                  'add: xs <- 3\n'
                  'pegar: xs, 2 -> v\n'
                  'esc: v')
        self.assertIn("3", rodar(codigo))

    def test_soma_com_para_cada(self):
        codigo = ('var: total = 0\n'
                  'lista: xs = [10, 20, 12]\n'
                  'para_cada: n em xs\n'
                  '    calc: total + n -> total\n'
                  'fim\n'
                  'esc: total')
        self.assertIn("42", rodar(codigo))


if __name__ == "__main__":
    unittest.main()
