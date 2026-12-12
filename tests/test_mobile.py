import os
import shutil
import subprocess
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(shutil.which("node"), "node não instalado")
class TesteMobile(unittest.TestCase):
    """O mini-interpretador web (docs/teo-mini.js) que roda no Android."""

    def test_mini_interpretador(self):
        script = (
            "const {interpretar} = require(process.argv[1]);"
            "const s = interpretar("
            "'var: x <- 2\\nvar: 3 -> y\\nesc: \"{x}{y}\"'"
            ", () => '');"
            "if (!s.includes('23')) process.exit(1);"
            "console.log('ok');"
        )
        r = subprocess.run(
            ["node", "-e", script, os.path.join(RAIZ, "docs", "teo-mini.js")],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok", r.stdout)


if __name__ == "__main__":
    unittest.main()
