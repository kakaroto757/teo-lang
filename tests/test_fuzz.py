"""Fuzz leve permanente: formas inesperadas nunca podem vazar traceback.

Roda uma seleção de usos quebrados/estranhos de vários comandos em
subprocesso e garante que o resultado é sempre sucesso (0) ou um único
"Erro Téo: linha N: ..." limpo (1) — nunca um traceback do Python.
"""
import os
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CASOS = [
    "calc: 1 / 0 -> r\nesc: r",
    "calc: 5 % 0 -> r\nesc: r",
    "calc: 2 + variavel_inexistente_xyz -> r\nesc: r",
    'calc: "abc" + 1 -> r\nesc: r',
    "ale: 10..1 -> r\nesc: r",
    "ale: 0 -> r\nesc: r",
    'ale: "abc" -> r\nesc: r',
    "esp: -5\nesc: \"depois\"",
    'fatiar: "abc", 10, 99 -> s\nesc: s',
    "lista: xs = [1, 2]\npegar: xs, 99 -> v\nesc: v",
    "var: x =\nesc: x",
    'var: "sem nome"',
    'abr: "/tmp/teo_fuzz_nao_existe_xyz.txt" -> t\nesc: t',
    'sal: "/tmp/teo_fuzz_pasta_xyz/arq.txt" <- "oi"',
    'json_ler: "{invalido", "caminho" -> v\nesc: v',
    "rep: -3\n    esc: \"x\"\nfim\nesc: \"fim\"",
    "se:\n    esc: \"x\"\nfim",
    "func: 123abc\n    esc: \"x\"\nfim",
    "comando_que_nao_existe_xyz\nesc: \"ok\"",
    "perguntar_que_nao_existe: 1\nesc: \"ok\"",
    "tamanho: 12345 -> t\nesc: t",
    "grafico_linha: []",
    "pizza: [0, 0, 0]",
    "barras: [-5, -1]",
    "sys: \"exit 3\"\nesc: \"ok\"",
    "env: \"VAR_QUE_NAO_EXISTE_XYZ\" -> v\nesc: v",
    "hash_arq: \"/tmp/teo_fuzz_nao_xyz\" -> h\nesc: h",
]


class TesteFuzz(unittest.TestCase):
    def test_sem_traceback_nunca(self):
        for i, codigo in enumerate(CASOS):
            with tempfile.NamedTemporaryFile(
                    "w", suffix=".teo", delete=False, encoding="utf-8") as arq:
                arq.write(codigo)
                caminho = arq.name
            try:
                r = subprocess.run(
                    [sys.executable, os.path.join(RAIZ, "teo.py"), caminho],
                    capture_output=True, text=True, timeout=15,
                    env={k: v for k, v in os.environ.items() if k != "DISPLAY"})
            finally:
                os.unlink(caminho)
            self.assertNotIn(
                "Traceback (most recent call last)", r.stderr + r.stdout,
                f"caso {i} vazou traceback:\n{codigo}\n{r.stderr}")
            self.assertIn(r.returncode, (0, 1),
                          f"caso {i} saiu com código {r.returncode}: {codigo}")


if __name__ == "__main__":
    unittest.main()
