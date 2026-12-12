import os
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cli(*args):
    return subprocess.run(
        [sys.executable, os.path.join(RAIZ, "teo.py"), *args],
        capture_output=True, text=True, cwd=RAIZ)


class TesteCLI(unittest.TestCase):
    def test_checar_arquivo_quebrado(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".teo", delete=False, encoding="utf-8") as arq:
            arq.write('se: 1 == 1\n    ecs: "oi"\n')
            caminho = arq.name
        r = cli("--checar", caminho)
        self.assertEqual(r.returncode, 1)
        self.assertIn("sem o respectivo 'fim'", r.stdout)
        self.assertIn("você quis dizer 'esc'", r.stdout)

    def test_checar_e_executar_exemplo(self):
        r = cli("--checar", "exemplos/debug.teo")
        self.assertEqual(r.returncode, 0)
        r2 = cli("exemplos/debug.teo")
        self.assertEqual(r2.returncode, 0)
        self.assertIn("Fim do exemplo.", r2.stdout)

    def test_sugestao_ao_rodar(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".teo", delete=False, encoding="utf-8") as arq:
            arq.write('ecs: "oi"\nesc: "funcionou"\n')
            caminho = arq.name
        r = cli(caminho)
        self.assertEqual(r.returncode, 0)
        self.assertIn("você quis dizer 'esc:'", r.stderr)
        self.assertIn("funcionou", r.stdout)


if __name__ == "__main__":
    unittest.main()
