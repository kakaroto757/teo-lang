import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import mod_iot
import teo
from tests.util import rodar


class TesteSimulador(unittest.TestCase):
    def tearDown(self):
        mod_iot.desconectar()

    def test_oled_e_pixel_no_terminal(self):
        saida = rodar(
            'placa: "simulador"\n'
            'oled_limpar:\n'
            'oled: "CHURRASCO"\n'
            'pixel: 1, 1, 255, 0, 0')
        self.assertIn("CHURRASCO", saida)
        self.assertIn("[matriz", saida)

    def test_token_aceito_no_simulador(self):
        saida = rodar('placa: "simulador" token="segredo"\nesc: "ok"')
        self.assertIn("ok", saida)
        saida2 = rodar('placa: "local", "segredo2"\nesc: "ok2"')
        self.assertIn("ok2", saida2)

    def test_sensor_retorna_valor(self):
        saida = rodar('placa: "simulador"\ntemperatura: -> t\nesc: t')
        self.assertRegex(saida, r"2[45]\.\d")

    def test_sem_placa_da_erro(self):
        mod_iot.desconectar()
        with self.assertRaises(teo.ErroTeo):
            rodar('pino: "D13", 1')

    def test_lote_desenha_uma_vez(self):
        saida = rodar(
            'placa: "simulador"\n'
            'iniciar_lote:\n'
            'pixel: 0, 0, 255, 0, 0\n'
            'pixel: 1, 0, 0, 255, 0\n'
            'pixel: 2, 0, 0, 0, 255\n'
            'enviar_lote:')
        self.assertIn("lote enviado: 3 comando(s)", saida)
        self.assertEqual(saida.count("[matriz"), 1)


class _Manipulador(BaseHTTPRequestHandler):
    pedidos: list = []

    def do_POST(self):
        corpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        type(self).pedidos.append((dict(self.headers), corpo))
        dados = json.loads(corpo or b"{}")
        if "lote" in dados:
            resp = {"ok": True, "resultados": [{"ok": True}] * len(dados["lote"])}
        else:
            resp = {"ok": True}
        bruto = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(bruto)))
        self.end_headers()
        self.wfile.write(bruto)

    def log_message(self, *args):
        pass


class TesteClienteReal(unittest.TestCase):
    """Cliente HTTP contra um servidor falso local (token + lote = 1 pedido)."""

    @classmethod
    def setUpClass(cls):
        cls.servidor = HTTPServer(("127.0.0.1", 0), _Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def setUp(self):
        _Manipulador.pedidos.clear()
        mod_iot.desconectar()

    def tearDown(self):
        mod_iot.desconectar()

    def test_token_vai_no_cabecalho_e_no_json(self):
        cliente = mod_iot.conectar(f"http://127.0.0.1:{self.porta}", token="s3cr3t")
        cliente.executar("status", {})
        cabecalhos, corpo = _Manipulador.pedidos[-1]
        self.assertEqual(cabecalhos.get("X-Token"), "s3cr3t")
        self.assertEqual(json.loads(corpo)["token"], "s3cr3t")

    def test_lote_e_uma_requisicao_so(self):
        cliente = mod_iot.conectar(f"http://127.0.0.1:{self.porta}", token="s3cr3t")
        cliente.iniciar_lote()
        cliente.coletar("cor_rgb", {"pixel": -1, "r": 255, "g": 0, "b": 0})
        cliente.coletar("desenhar_pixel", {"x": 1, "y": 1, "r": 0, "g": 255, "b": 0})
        res = cliente.enviar_lote()
        self.assertEqual(len(_Manipulador.pedidos), 1)
        self.assertEqual(len(res["resultados"]), 2)
        dados = json.loads(_Manipulador.pedidos[0][1])
        self.assertEqual(len(dados["lote"]), 2)


class TesteESP32Virtual(unittest.TestCase):
    """O servidor do TeoESP32 virtual (esp32_virtual.py) de verdade, via HTTP."""

    @classmethod
    def setUpClass(cls):
        import esp32_virtual
        cls.mod = esp32_virtual
        cls.servidor = esp32_virtual.criar_servidor("127.0.0.1", 0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def setUp(self):
        self.mod.PLACA = mod_iot.SimuladorPlaca()
        self.addCleanup(setattr, self.mod, "TOKEN", "")

    def test_status_e_pixel(self):
        cliente = mod_iot.ClienteReal(f"http://127.0.0.1:{self.porta}")
        res = cliente.executar("status", {})
        self.assertTrue(res["ok"])
        res2 = cliente.executar("desenhar_pixel",
                                {"x": 1, "y": 1, "r": 255, "g": 0, "b": 0})
        self.assertTrue(res2["ok"])

    def test_token_exigido(self):
        self.mod.TOKEN = "segredo"
        sem_token = mod_iot.ClienteReal(f"http://127.0.0.1:{self.porta}")
        with self.assertRaises(mod_iot.ErroIoT):
            sem_token.executar("status", {})
        com_token = mod_iot.ClienteReal(f"http://127.0.0.1:{self.porta}", token="segredo")
        self.assertTrue(com_token.executar("status", {})["ok"])


if __name__ == "__main__":
    unittest.main()
