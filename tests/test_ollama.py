import json
import unittest
from unittest import mock

import mod_ollama
from tests.util import rodar


class _RespFalsa:
    def __init__(self, dados):
        self._bruto = json.dumps(dados).encode("utf-8")

    def read(self):
        return self._bruto

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TesteOllamaMock(unittest.TestCase):
    """Cliente Ollama contra um urlopen falso (sem rede, sem servidor)."""

    def setUp(self):
        self.chamadas = []

        def fake_urlopen(pedido, timeout=None):
            self.chamadas.append(pedido)
            url = pedido.full_url
            corpo = json.loads(pedido.data or b"{}")
            if url.endswith("/api/tags"):
                return _RespFalsa({"models": [{"name": "llama3.1:8b"},
                                              {"name": "qwen2.5:3b"}]})
            if url.endswith("/api/generate"):
                return _RespFalsa({"response": " olá do modelo "})
            if url.endswith("/api/chat"):
                return _RespFalsa({"message": {"role": "assistant",
                                                "content": "entendi"}})
            if url.endswith("/api/show"):
                return _RespFalsa({"model": corpo.get("model"),
                                   "details": {"family": "llama"}})
            if url.endswith("/api/pull"):
                return _RespFalsa({"status": "success"})
            raise AssertionError(url)

        self.patch = mock.patch("mod_ollama.urllib.request.urlopen",
                                side_effect=fake_urlopen)
        self.patch.start()
        mod_ollama.configurar("http://localhost:11434", None)
        mod_ollama._modelo_padrao = None
        mod_ollama.limpar_historico()

    def tearDown(self):
        self.patch.stop()
        mod_ollama.configurar("http://localhost:11434", None)
        mod_ollama._modelo_padrao = None
        mod_ollama.limpar_historico()

    def test_listar_modelos(self):
        self.assertEqual(mod_ollama.listar_modelos(),
                         ["llama3.1:8b", "qwen2.5:3b"])

    def test_perguntar_usa_primeiro_modelo_se_nada_configurado(self):
        self.assertEqual(mod_ollama.perguntar("oi"), "olá do modelo")
        corpo = json.loads(self.chamadas[-1].data)
        self.assertEqual(corpo["model"], "llama3.1:8b")

    def test_modelo_padrao_configurado(self):
        mod_ollama.configurar(modelo="qwen2.5:3b")
        mod_ollama.perguntar("oi")
        corpo = json.loads(self.chamadas[-1].data)
        self.assertEqual(corpo["model"], "qwen2.5:3b")

    def test_chat_mantem_historico(self):
        mod_ollama.conversar("meu nome é Davi")
        mod_ollama.conversar("qual meu nome?")
        corpo = json.loads(self.chamadas[-1].data)
        self.assertEqual(len(corpo["messages"]), 3)
        mod_ollama.limpar_historico()
        mod_ollama.conversar("de novo")
        corpo2 = json.loads(self.chamadas[-1].data)
        self.assertEqual(len(corpo2["messages"]), 1)

    def test_erro_http_mostra_mensagem_do_servidor(self):
        import io
        import urllib.error
        erro_http = urllib.error.HTTPError(
            "http://localhost:11434/api/pull", 404, "Not Found", {},
            fp=io.BytesIO(json.dumps(
                {"error": "model 'x:9' not found"}).encode("utf-8")))
        with mock.patch("mod_ollama.urllib.request.urlopen",
                        side_effect=erro_http):
            with self.assertRaises(mod_ollama.ErroOllama) as ctx:
                mod_ollama.baixar_modelo("x:9")
        self.assertIn("not found", str(ctx.exception))
        self.assertNotIn("não respondeu", str(ctx.exception))

    def test_programa_teo_completo(self):
        saida = rodar(
            'ollama: "qwen2.5:3b"\n'
            'modelos: -> lista\n'
            'esc: lista\n'
            'perguntar: "oi" -> r\n'
            'esc: r')
        self.assertIn("llama3.1:8b", saida)
        self.assertIn("olá do modelo", saida)


class TesteOllamaServidor(unittest.TestCase):
    def tearDown(self):
        mod_ollama.configurar("http://localhost:11434", None)
        mod_ollama._modelo_padrao = None
        mod_ollama.limpar_historico()

    def test_sem_servidor_erro_claro(self):
        mod_ollama.configurar("http://127.0.0.1:1", "x")
        with self.assertRaises(mod_ollama.ErroOllama) as ctx:
            mod_ollama.listar_modelos()
        self.assertIn("não respondeu", str(ctx.exception))

    def test_servidor_real_se_estiver_no_ar(self):
        try:
            modelos = mod_ollama.listar_modelos()
        except mod_ollama.ErroOllama:
            self.skipTest("servidor Ollama não está rodando nesta máquina")
        self.assertIsInstance(modelos, list)


if __name__ == "__main__":
    unittest.main()
