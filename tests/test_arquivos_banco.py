import os
import tempfile
import unittest

from tests.util import rodar


class TesteArquivosEBanco(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="teo_arq_")

    def test_sal_abr_apa(self):
        alvo = os.path.join(self.pasta, "nota.txt")
        rodar(f'sal: "{alvo}" <- "conteudo secreto"', self.pasta)
        saida = rodar(f'abr: "{alvo}" -> texto\nesc: texto', self.pasta)
        self.assertIn("conteudo secreto", saida)
        rodar(f'apa: "{alvo}"', self.pasta)
        self.assertFalse(os.path.exists(alvo))

    def test_banco_gravar_buscar(self):
        banco = os.path.join(self.pasta, "teste.db")
        rodar(f'banco: "{banco}"\ngravar: "chave", "k" <- 42', self.pasta)
        saida = rodar(f'banco: "{banco}"\nbuscar: "chave", "k" -> v\nesc: v',
                      self.pasta)
        self.assertIn("42", saida)


if __name__ == "__main__":
    unittest.main()
