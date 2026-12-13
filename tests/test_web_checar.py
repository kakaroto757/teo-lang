import unittest

import teo


class TesteChecar(unittest.TestCase):
    def test_site_limpo(self):
        codigo = ('site: "Teste"\n'
                  'front:\n'
                  '    <p>http://exemplo.com:8080/x</p>\n'
                  'fim\n'
                  'back:\n'
                  '    esc: "oi"\n'
                  'fim')
        self.assertEqual(teo.checar_codigo(codigo), [])

    def test_bloco_sem_fim(self):
        erros = teo.checar_codigo('se: 1 == 1\n    esc: "x"')
        self.assertTrue(any("sem o respectivo 'fim'" in m for _, m in erros))

    def test_aspas_abertas(self):
        erros = teo.checar_codigo('esc: "sem fechar')
        self.assertTrue(any("aspas" in m for _, m in erros))

    def test_comando_desconhecido_com_sugestao(self):
        erros = teo.checar_codigo('ecs: "oi"')
        self.assertTrue(any("'esc'" in m for _, m in erros))

    def test_var_tres_formas_passam(self):
        codigo = ('var: a = 1\n'
                  'var: b <- 2\n'
                  'var: 3 -> c\n'
                  'esc: "{a}{b}{c}"')
        self.assertEqual(teo.checar_codigo(codigo), [])

    def test_parse_site(self):
        comandos = teo.Parser(
            'site: "S"\nfront:\n    esc: "x"\nfim').parse()
        tipos = [c[0] for c in comandos]
        self.assertIn("site", tipos)
        self.assertIn("front", tipos)


if __name__ == "__main__":
    unittest.main()
