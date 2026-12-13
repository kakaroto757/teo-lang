import os
import unittest

from tests.util import rodar


class TesteGraficos(unittest.TestCase):
    def test_linha_ascii(self):
        saida = rodar('lista: nums = [1, 5, 3, 8]\n'
                      'grafico_linha: nums, "Vendas"')
        self.assertIn("Vendas", saida)
        self.assertIn("*", saida)

    def test_barras_numeros_soltos(self):
        saida = rodar('barras: 3, 7, 2, 9, "Semana"')
        self.assertIn("Semana", saida)
        self.assertIn("█", saida)

    def test_pizza_legenda_percentual(self):
        saida = rodar('lista: gastos = [50, 25, 25]\n'
                      'pizza: gastos, "Gastos"')
        self.assertIn("50.0%", saida)
        self.assertIn("25.0%", saida)

    def test_grafico_com_destino_guarda_o_texto(self):
        saida = rodar('grafico: 1, 9, 4 -> texto\nesc: texto')
        self.assertIn("*", saida)

    def test_janela_sem_tela_cai_pro_ascii(self):
        antiga = os.environ.get("TEO_GRAFICO_ASCII")
        os.environ["TEO_GRAFICO_ASCII"] = "1"
        try:
            saida = rodar('grafico_janela: 2, 6, 3, "Titulo"')
        finally:
            if antiga is None:
                os.environ.pop("TEO_GRAFICO_ASCII", None)
            else:
                os.environ["TEO_GRAFICO_ASCII"] = antiga
        self.assertIn("Titulo", saida)
        self.assertIn("█", saida)


if __name__ == "__main__":
    unittest.main()
