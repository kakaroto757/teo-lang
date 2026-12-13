import unittest
from unittest import mock

from tests.util import rodar


class TesteVar(unittest.TestCase):
    def test_forma_classica(self):
        self.assertIn("Mundo", rodar('var: ola = "Mundo"\nesc: ola'))

    def test_forma_seta_esquerda(self):
        self.assertIn("12", rodar('var: idade <- 12\nesc: idade'))

    def test_forma_invertida(self):
        self.assertIn("Mundo", rodar('var: "Mundo" -> ola\nesc: ola'))

    def test_alias_variavel_nas_tres_formas(self):
        saida = rodar(
            'variavel: a = 1\n'
            'variavel: b <- 2\n'
            'variavel: 3 -> c\n'
            'esc: "{a}{b}{c}"')
        self.assertIn("123", saida)

    def test_seta_dentro_de_string_nao_confunde(self):
        self.assertIn("a -> b", rodar('var: x = "a -> b"\nesc: x'))
        self.assertIn("a -> b", rodar('var: "a -> b" -> x\nesc: x'))

    def test_reatribuicao_e_interpolacao(self):
        saida = rodar('var: n = "Téo"\nvar: n <- "Téo!"\nesc: "oi {n}"')
        self.assertIn("oi Téo!", saida)

    def test_forma_invalida_erro(self):
        import teo
        with self.assertRaises(teo.ErroTeo):
            teo.Parser('var: "sem nome"').parse()


class TesteEntradaCalculo(unittest.TestCase):
    def test_ler(self):
        with mock.patch("builtins.input", return_value="Davi"):
            saida = rodar('ler: "nome?" -> n\nesc: n')
        self.assertIn("Davi", saida)

    def test_calc(self):
        self.assertIn("7", rodar('calc: 3 + 4 -> r\nesc: r'))
        self.assertIn("2.5", rodar('calcule: 10 / 4 -> r\nesc: r'))

    def test_comentario_natural_e_ignorado(self):
        self.assertIn("ok", rodar('isto é só um comentário qualquer\nesc: "ok"'))


if __name__ == "__main__":
    unittest.main()
