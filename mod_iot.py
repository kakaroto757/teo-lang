"""
IoT / ESP32 para a linguagem Téo (v1.1.0) — só biblioteca padrão.

O programa Téo fala com a placa por HTTP (JSON no endpoint `/cmd` do
firmware-ponte em `firmware_esp32/`), usando `urllib.request`:

    placa: "192.168.0.42"        ' ou "simulador" / "local" (sem placa física)
    pino: "D13", 1
    temperatura: -> t
    oled: "CHURRASCO!"

Sem placa física, o modo simulador imprime o estado no terminal —
inclusive a tela OLED e a matriz de LEDs em ASCII.

Este módulo é usado pelo `teo.py` (comandos placa:, pino:, oled:...).
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

__all__ = [
    "ErroIoT", "conectar", "desconectar", "placa_atual", "normalizar_pino",
]


class ErroIoT(Exception):
    """Erro de conexão/comunicação com a placa (vira ErroTeo no interpretador)."""


# --------------------------------------------------------------------- pinos
_MAPA_ANALOGICO = {"A0": 36, "A1": 39, "A2": 34, "A3": 35, "A4": 32, "A5": 33}


def normalizar_pino(pino) -> int:
    """Aceita número (13), rótulo Arduino ('D13') ou analógico ('A0')."""
    if isinstance(pino, (int, float)):
        return int(pino)
    texto = str(pino).strip().upper()
    if texto in _MAPA_ANALOGICO:
        return _MAPA_ANALOGICO[texto]
    if texto.startswith("GPIO") and texto[4:].isdigit():
        return int(texto[4:])
    if texto.startswith("D") and texto[1:].isdigit():
        return int(texto[1:])
    try:
        return int(texto)
    except ValueError:
        raise ErroIoT(
            f"pino inválido: {pino!r} (use número, 'D13' ou 'A0')") from None


def _num(valor, padrao=0):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return float(padrao)


class ClienteBase:
    """Interface comum do cliente real e do simulador (com lote/batch)."""

    def __init__(self):
        self._lote: list | None = None

    def executar(self, acao: str, params: dict) -> dict:
        raise NotImplementedError

    def info(self) -> dict:
        return {"modo": "desconhecido"}

    # -- lote: junta vários comandos e manda numa requisição só (v1.1.1)
    def esta_em_lote(self) -> bool:
        return self._lote is not None

    def iniciar_lote(self) -> None:
        self._lote = []

    def coletar(self, acao: str, params: dict) -> dict:
        if self._lote is None:
            self._lote = []
        self._lote.append({"acao": acao, **params})
        return {"ok": True, "coletado": True}

    def enviar_lote(self) -> dict:
        if self._lote is None:
            raise ErroIoT("nenhum lote iniciado (use iniciar_lote: antes)")
        itens, self._lote = self._lote, None
        return self._enviar_lote(itens)

    def _enviar_lote(self, itens: list) -> dict:
        raise NotImplementedError


# ---------------------------------------------------------------- cliente real
class ClienteReal(ClienteBase):
    """Fala com o firmware-ponte do ESP32 via HTTP/JSON (`POST /cmd`)."""

    def __init__(self, endereco: str, timeout: float = 5.0, token: str | None = None):
        super().__init__()
        base = endereco.strip()
        if "://" not in base:
            base = "http://" + base
        self.base_url = base.rstrip("/")
        self.timeout = timeout
        self.token = token or None

    def info(self):
        return {"modo": "real", "base": self.base_url}

    def executar(self, acao: str, params: dict) -> dict:
        return self._post({"acao": acao, **params}, acao)

    def _enviar_lote(self, itens: list) -> dict:
        return self._post({"lote": itens}, "lote")

    def _post(self, payload: dict, acao: str) -> dict:
        if self.token:
            payload = {"token": self.token, **payload}
        corpo = json.dumps(payload).encode("utf-8")
        cabecalhos = {"Content-Type": "application/json"}
        if self.token:
            cabecalhos["X-Token"] = self.token
        pedido = urllib.request.Request(
            self.base_url + "/cmd", data=corpo,
            headers=cabecalhos, method="POST")
        try:
            with urllib.request.urlopen(pedido, timeout=self.timeout) as resp:
                dados = json.loads(resp.read().decode("utf-8") or "{}")
        except urllib.error.URLError as exc:
            if acao == "reiniciar":
                # A placa cai de propósito ao reiniciar: conexão cortada = sucesso.
                return {"ok": True, "reiniciando": True}
            raise ErroIoT(
                f"sem resposta da placa em {self.base_url} "
                f"(confira o IP e se o Wi-Fi está ligado): {exc.reason}") from exc
        except (ValueError, TimeoutError) as exc:
            raise ErroIoT(f"resposta inválida da placa: {exc}") from exc
        if isinstance(dados, dict) and dados.get("erro"):
            raise ErroIoT(f"a placa respondeu erro: {dados['erro']}")
        return dados if isinstance(dados, dict) else {"valor": dados}


# ------------------------------------------------------------------- simulador
class SimuladorPlaca(ClienteBase):
    """Placa virtual: guarda o estado e desenha OLED/matriz ASCII no terminal."""

    def __init__(self):
        super().__init__()
        self._silencio = 0
        self.pinos: dict[int, float] = {}
        self.pwm: dict[int, float] = {}
        self.pixels: dict[tuple[int, int], tuple[int, int, int]] = {}
        self.matriz_larg, self.matriz_alt = 8, 8
        self.brilho = 255
        self.oled_linhas: list[str] = []
        self.oled_cursor = (0, 0)
        self.oled_bitmap: list[str] | None = None
        self.servo_angulo = 90
        self._chamadas = 0

    def info(self):
        return {"modo": "simulador", "base": "simulador"}

    # -- desenho ASCII ------------------------------------------------------
    def _desenhar_oled(self):
        if getattr(self, "_silencio", 0):
            return
        linhas = list(self.oled_bitmap) if self.oled_bitmap else list(self.oled_linhas)
        larg = max([len(l) for l in linhas] + [12]) + 2
        borda = "+" + "-" * larg + "+"
        print(borda, flush=True)
        for linha in linhas:
            print("| " + linha.ljust(larg - 2)[:larg - 2] + " |", flush=True)
        print(borda, flush=True)

    def _desenhar_matriz(self):
        if getattr(self, "_silencio", 0):
            return
        escada = " .:-#"  # escuro -> brilho máximo (com brilho aplicado)
        print("[matriz " + str(self.matriz_larg) + "x" + str(self.matriz_alt) + "]", flush=True)
        for y in range(self.matriz_alt):
            linha = ""
            for x in range(self.matriz_larg):
                r, g, b = self.pixels.get((x, y), (0, 0, 0))
                nivel = max(r, g, b) * self.brilho // 255
                linha += escada[min(4, nivel * 5 // 256)]
            print("  " + linha, flush=True)

    def _log(self, texto):
        if not getattr(self, "_silencio", 0):
            print("[placa-sim] " + texto, flush=True)

    def _enviar_lote(self, itens: list) -> dict:
        """Executa o lote em silêncio e desenha o resultado uma vez no fim."""
        self._silencio = getattr(self, "_silencio", 0) + 1
        resultados, dizer_matriz, dizer_oled = [], False, False
        try:
            for item in itens:
                item = dict(item)
                acao = item.pop("acao", "")
                resultados.append(self.executar(acao, item))
                if acao in ("desenhar_pixel", "cor_rgb", "matriz_led",
                            "apagar_leds", "brilho_led"):
                    dizer_matriz = True
                if acao in ("escrever_oled", "limpar_oled", "bitmap_oled"):
                    dizer_oled = True
        finally:
            self._silencio -= 1
        if dizer_oled:
            self._desenhar_oled()
        if dizer_matriz:
            self._desenhar_matriz()
        return {"ok": True, "resultados": resultados}

    # -- ações ---------------------------------------------------------------
    def executar(self, acao: str, params: dict) -> dict:
        self._chamadas += 1
        p = params

        if acao == "status":
            return {"ok": True, "modo": "simulador", "pinos": dict(self.pinos),
                    "pwm": dict(self.pwm), "servo": self.servo_angulo}
        if acao == "ip":
            return {"ok": True, "ip": "simulador"}
        if acao == "reiniciar":
            self.__init__()
            self._log("placa reiniciada (estado limpo)")
            return {"ok": True, "reiniciando": True}

        if acao in ("pino_digital", "controlar_led", "controlar_rele"):
            pino, valor_v = int(p["pino"]), _num(p.get("valor", 0))
            self.pinos[pino] = valor_v
            nome = {"pino_digital": "pino", "controlar_led": "LED",
                    "controlar_rele": "relé"}[acao]
            self._log(f"{nome} {pino} = {valor_v:g}")
            return {"ok": True, "pino": pino, "valor": valor_v}
        if acao == "leitura_digital":
            pino = int(p["pino"])
            return {"ok": True, "valor": self.pinos.get(pino, 0)}
        if acao == "ler_analogico":
            pino = int(p["pino"])
            return {"ok": True, "valor": self.pinos.get(pino, 1800)}
        if acao == "saida_pwm":
            pino, valor_v = int(p["pino"]), _num(p.get("valor", 0))
            self.pwm[pino] = valor_v
            self._log(f"PWM pino {pino} = {valor_v:g}")
            return {"ok": True, "pino": pino, "valor": valor_v}
        if acao == "pulsar_pino":
            pino, ms = int(p["pino"]), _num(p.get("ms", 200))
            self._log(f"pulso no pino {pino} por {ms:g} ms...")
            self.pinos[pino] = 1
            time.sleep(min(ms, 2000) / 1000)
            self.pinos[pino] = 0
            return {"ok": True, "pino": pino, "ms": ms}

        if acao == "cor_rgb":
            indice = int(_num(p.get("pixel", -1)))
            cor = (int(_num(p.get("r"))), int(_num(p.get("g"))), int(_num(p.get("b"))))
            if indice < 0:
                for x in range(self.matriz_larg):
                    for y in range(self.matriz_alt):
                        self.pixels[(x, y)] = cor
            else:
                self.pixels[(indice % self.matriz_larg, indice // self.matriz_larg)] = cor
            self._log(f"RGB pixel {indice} = {cor}")
            self._desenhar_matriz()
            return {"ok": True, "pixel": indice, "cor": list(cor)}
        if acao == "desenhar_pixel":
            x, y = int(_num(p.get("x"))), int(_num(p.get("y")))
            cor = (int(_num(p.get("r"))), int(_num(p.get("g"))), int(_num(p.get("b", 255))))
            self.matriz_larg = max(self.matriz_larg, x + 1)
            self.matriz_alt = max(self.matriz_alt, y + 1)
            self.pixels[(x, y)] = cor
            self._desenhar_matriz()
            return {"ok": True, "x": x, "y": y}
        if acao == "matriz_led":
            self.matriz_larg = int(_num(p.get("largura", self.matriz_larg)))
            self.matriz_alt = int(_num(p.get("altura", self.matriz_alt)))
            self.pixels.clear()
            for item in p.get("pixels", []):
                if isinstance(item, dict):
                    self.pixels[(int(item["x"]), int(item["y"]))] = (
                        int(item.get("r", 255)), int(item.get("g", 255)), int(item.get("b", 255)))
            self._desenhar_matriz()
            return {"ok": True, "largura": self.matriz_larg, "altura": self.matriz_alt}
        if acao == "apagar_leds":
            self.pixels.clear()
            self._desenhar_matriz()
            return {"ok": True}
        if acao == "brilho_led":
            self.brilho = max(0, min(255, int(_num(p.get("valor", 255)))))
            self._log(f"brilho da matriz = {self.brilho}")
            self._desenhar_matriz()
            return {"ok": True, "brilho": self.brilho}

        if acao == "escrever_oled":
            texto = str(p.get("texto", ""))
            linha = p.get("linha")
            if linha is None:
                linha = self.oled_cursor[1]
            linha = int(_num(linha))
            while len(self.oled_linhas) <= linha:
                self.oled_linhas.append("")
            self.oled_linhas[linha] = texto
            self.oled_bitmap = None
            self.oled_cursor = (0, linha + 1)
            self._desenhar_oled()
            return {"ok": True, "texto": texto}
        if acao == "posicao_oled":
            self.oled_cursor = (int(_num(p.get("x"))), int(_num(p.get("y"))))
            return {"ok": True, "x": self.oled_cursor[0], "y": self.oled_cursor[1]}
        if acao == "limpar_oled":
            self.oled_linhas = []
            self.oled_bitmap = None
            self.oled_cursor = (0, 0)
            self._desenhar_oled()
            return {"ok": True}
        if acao == "bitmap_oled":
            self.oled_bitmap = str(p.get("bitmap", "")).split("/")
            self.oled_linhas = []
            self._desenhar_oled()
            return {"ok": True}

        if acao == "ler_temperatura":
            valor_t = 24.5 + (self._chamadas % 5) * 0.4
            return {"ok": True, "temperatura": valor_t}
        if acao == "ler_umidade":
            return {"ok": True, "umidade": 48 + (self._chamadas % 4)}
        if acao == "ler_distancia":
            return {"ok": True, "distancia_cm": 137 - (self._chamadas % 3) * 7}
        if acao == "mover_servo":
            pino, angulo = int(p["pino"]), _num(p.get("angulo", 90))
            self.servo_angulo = angulo
            self._log(f"servo pino {pino} -> {angulo:g} graus")
            return {"ok": True, "angulo": angulo}
        if acao == "tocar_buzzer":
            pino = int(p["pino"])
            freq, ms = _num(p.get("frequencia", 880)), _num(p.get("ms", 200))
            self._log(f"buzzer pino {pino}: {freq:g} Hz por {ms:g} ms (♪)")
            return {"ok": True, "frequencia": freq}
        raise ErroIoT(f"ação desconhecida no simulador: {acao!r}")


# ------------------------------------------------------------------- conexão
_placa: ClienteBase | None = None


def conectar(endereco: str, token: str | None = None) -> ClienteBase:
    """Conecta na placa (real ou simulador) e guarda como placa atual.

    Token (v1.1.1): se o firmware exigir senha, passe `token` — ele vai no
    cabeçalho X-Token e no campo JSON "token" de cada pedido.
    """
    global _placa
    texto = str(endereco).strip()
    if texto.lower() in ("simulador", "local"):
        _placa = SimuladorPlaca()
        print("[placa-sim] modo simulador ativo — sem ESP32 físico, "
              "o estado sai no terminal.", flush=True)
    else:
        _placa = ClienteReal(texto, token=token)
        print(f"[placa] conectando em {_placa.base_url} ...", flush=True)
    return _placa


def desconectar() -> None:
    global _placa
    _placa = None


def placa_atual() -> ClienteBase:
    if _placa is None:
        raise ErroIoT(
            "nenhuma placa conectada — use primeiro: placa: \"192.168.0.42\" "
            "ou placa: \"simulador\"")
    return _placa
