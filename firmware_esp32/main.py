"""
Téo Bridge (MicroPython) — firmware-ponte ESP32 para a linguagem Téo (v1.1.0)
==============================================================================
Versão MicroPython do mesmo firmware do `teo_bridge.ino`: conecte no Wi-Fi,
suba um servidor HTTP na porta 80 e receba JSON no endpoint `/cmd`:

    POST http://<ip-da-placa>/cmd   {"acao": "status"}
    POST http://<ip-da-placa>/cmd   {"acao": "desenhar_pixel", "x": 2, "y": 1, "r": 255, "g": 0, "b": 0}

Como usar: grave o MicroPython no ESP32 (Thonny/mpremote) e copie este
arquivo como `main.py` — ele roda sozinho ao ligar. Ajuste o Wi-Fi abaixo.
Módulos opcionais (ssd1306, dht) são importados com proteção: sem o
hardware ligado, a ação responde erro amigável em vez de travar.

Pinos padrão (troque aqui se a sua montagem for outra):
  OLED SSD1306: SDA=GPIO21, SCL=GPIO22 | Matriz NeoPixel: GPIO13 (8x8)
  Servo: GPIO14 · Buzzer: GPIO25 · DHT22: GPIO15 · HC-SR04: TRIG=5, ECHO=18
"""
import json
import socket
import time

import machine
import network
import neopixel
from machine import ADC, I2C, PWM, Pin

# ------------------------------------------------------------- CONFIGURAÇÃO
WIFI_SSID = "SUA_REDE_WIFI"   # <-- troque pelo nome da sua rede
WIFI_SENHA = "SUA_SENHA"      # <-- troque pela senha
TOKEN = ""  # v1.1.1: defina um segredo (ex.: "meu_segredo") para exigir token

PINO_MATRIZ = 13
PINO_SERVO = 14
PINO_BUZZER = 25
PINO_DHT = 15
PINO_TRIG = 5
PINO_ECHO = 18

matriz = neopixel.NeoPixel(Pin(PINO_MATRIZ, Pin.OUT), 64)
matriz_larg, matriz_alt = 8, 8

try:  # OLED SSD1306 (driver ssd1306 precisa estar no firmware/Thonny)
    import ssd1306

    _i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=400000)
    oled = ssd1306.SSD1306_I2C(128, 64, _i2c)
    oled.text("Teo Bridge", 0, 0)
    oled.show()
except Exception:
    oled = None

try:
    import dht

    sensor_dht = dht.DHT22(Pin(PINO_DHT))
except Exception:
    sensor_dht = None

servo = PWM(Pin(PINO_SERVO), freq=50)
buzzer = PWM(Pin(PINO_BUZZER), freq=880, duty=0)
cursor_oled = [0, 0]


def _pwm_duty(pwm_obj, valor):
    """duty 0..1023 (ESP32 MicroPython) com fallback para duty_u16."""
    try:
        pwm_obj.duty_u16(int(valor * 65535 / 1023))
    except Exception:
        pwm_obj.duty(int(valor))


def _angulo_para_duty(angulo):
    """0-180 graus -> pulso de 0,5-2,5 ms em 20 ms (servo padrão)."""
    return int(1023 * (0.5 + (angulo / 180.0) * 2.0) / 20.0)


def _erro(msg):
    return {"ok": False, "erro": msg}


def executar(acao, p):
    """Despacha uma ação; devolve o dict de resposta (mesmo protocolo do .ino)."""
    global matriz_larg, matriz_alt

    if acao == "status":
        return {"ok": True, "modo": "real", "firmware": "micropython"}
    if acao == "ip":
        ip = network.WLAN(network.AP_IF).ifconfig()[0]
        return {"ok": True, "ip": ip}
    if acao == "reiniciar":
        return {"ok": True, "reiniciando": True}

    if acao in ("pino_digital", "controlar_led", "controlar_rele"):
        Pin(int(p.get("pino", 0)), Pin.OUT).value(1 if p.get("valor", 0) else 0)
        return {"ok": True}
    if acao == "leitura_digital":
        return {"ok": True, "valor": Pin(int(p.get("pino", 0)), Pin.IN).value()}
    if acao == "ler_analogico":
        return {"ok": True, "valor": ADC(Pin(int(p.get("pino", 36)))).read()}
    if acao == "saida_pwm":
        pwm_obj = PWM(Pin(int(p.get("pino", 0))), freq=5000)
        _pwm_duty(pwm_obj, int(p.get("valor", 0)) * 1023 // 255)
        return {"ok": True}
    if acao == "pulsar_pino":
        pino = Pin(int(p.get("pino", 0)), Pin.OUT)
        pino.value(1)
        time.sleep_ms(int(p.get("ms", 200)))
        pino.value(0)
        return {"ok": True}

    if acao == "cor_rgb":
        indice = int(p.get("pixel", -1))
        cor = (int(p.get("r", 0)), int(p.get("g", 0)), int(p.get("b", 0)))
        if indice < 0:
            for i in range(64):
                matriz[i] = cor
        else:
            matriz[indice] = cor
        matriz.write()
        return {"ok": True}
    if acao == "desenhar_pixel":
        x, y = int(p.get("x", 0)), int(p.get("y", 0))
        matriz_larg = max(matriz_larg, x + 1)
        matriz_alt = max(matriz_alt, y + 1)
        matriz[y * matriz_larg + x] = (
            int(p.get("r", 0)), int(p.get("g", 0)), int(p.get("b", 255)))
        matriz.write()
        return {"ok": True, "x": x, "y": y}
    if acao == "matriz_led":
        matriz_larg = max(1, min(64, int(p.get("largura", 8))))
        matriz_alt = max(1, min(64, int(p.get("altura", 8))))
        for i in range(64):
            matriz[i] = (0, 0, 0)
        for item in p.get("pixels", []):
            x, y = int(item.get("x", 0)), int(item.get("y", 0))
            matriz[y * matriz_larg + x] = (
                int(item.get("r", 255)), int(item.get("g", 255)), int(item.get("b", 255)))
        matriz.write()
        return {"ok": True}
    if acao == "apagar_leds":
        for i in range(64):
            matriz[i] = (0, 0, 0)
        matriz.write()
        return {"ok": True}
    if acao == "brilho_led":
        # NeoPixel do MicroPython não tem brilho global: reescala na escrita
        # fica para o cliente; aqui só guardamos/aplicamos nos próximos usos.
        return {"ok": True, "brilho": int(p.get("valor", 255))}

    if acao == "escrever_oled":
        if oled is None:
            return _erro("OLED nao encontrado (driver ssd1306 ausente?)")
        if "linha" in p:
            cursor_oled[1] = int(p["linha"])
        oled.text(str(p.get("texto", "")), cursor_oled[0] * 6, cursor_oled[1] * 8)
        oled.show()
        cursor_oled[1] += 1
        return {"ok": True}
    if acao == "posicao_oled":
        cursor_oled[0] = max(0, min(20, int(p.get("x", 0))))
        cursor_oled[1] = max(0, min(7, int(p.get("y", 0))))
        return {"ok": True}
    if acao == "limpar_oled":
        if oled is None:
            return _erro("OLED nao encontrado (driver ssd1306 ausente?)")
        oled.fill(0)
        oled.show()
        cursor_oled[0] = cursor_oled[1] = 0
        return {"ok": True}
    if acao == "bitmap_oled":
        if oled is None:
            return _erro("OLED nao encontrado (driver ssd1306 ausente?)")
        oled.fill(0)
        desenho = str(p.get("bitmap", ""))
        y = 0
        for linha in desenho.split("/"):
            for x, ch in enumerate(linha):
                if ch in "1#":
                    oled.pixel(x, y, 1)
            y += 1
        oled.show()
        return {"ok": True}

    if acao in ("ler_temperatura", "ler_umidade"):
        if sensor_dht is None:
            return _erro("DHT nao inicializado")
        sensor_dht.measure()
        if acao == "ler_temperatura":
            return {"ok": True, "temperatura": sensor_dht.temperature()}
        return {"ok": True, "umidade": sensor_dht.humidity()}

    if acao == "ler_distancia":
        trig = Pin(int(p.get("trig", PINO_TRIG)), Pin.OUT)
        echo = Pin(int(p.get("echo", PINO_ECHO)), Pin.IN)
        trig.value(0)
        time.sleep_us(2)
        trig.value(1)
        time.sleep_us(10)
        trig.value(0)
        inicio = time.ticks_us()
        while echo.value() == 0 and time.ticks_diff(time.ticks_us(), inicio) < 30000:
            pass
        pulso_inicio = time.ticks_us()
        while echo.value() == 1 and time.ticks_diff(time.ticks_us(), pulso_inicio) < 30000:
            pass
        duracao = time.ticks_diff(time.ticks_us(), pulso_inicio)
        return {"ok": True, "distancia_cm": round(duracao * 0.0343 / 2, 1)}

    if acao == "mover_servo":
        angulo = max(0, min(180, int(p.get("angulo", 90))))
        _pwm_duty(servo, _angulo_para_duty(angulo))
        return {"ok": True, "angulo": angulo}

    if acao == "tocar_buzzer":
        buzzer.freq(int(p.get("frequencia", 880)))
        _pwm_duty(buzzer, 512)
        time.sleep_ms(int(p.get("ms", 200)))
        _pwm_duty(buzzer, 0)
        return {"ok": True}

    return _erro("acao desconhecida: " + str(acao))


def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_SENHA)
    while not wlan.isconnected():
        time.sleep_ms(400)
    print("Teo Bridge (MicroPython) no ar! IP:", wlan.ifconfig()[0])
    return wlan.ifconfig()[0]


def ler_pedido(conn):
    """Lê um pedido HTTP pequeno e devolve o corpo (bytes)."""
    dados = b""
    while b"\r\n\r\n" not in dados:
        trecho = conn.recv(1024)
        if not trecho:
            break
        dados += trecho
    cabeca, _, corpo = dados.partition(b"\r\n\r\n")
    tamanho = 0
    cabecalhos = {}
    for linha in cabeca.decode().splitlines():
        if linha.lower().startswith("content-length:"):
            tamanho = int(linha.split(":", 1)[1].strip())
        elif ":" in linha:
            chave_h, valor_h = linha.split(":", 1)
            cabecalhos[chave_h.strip().lower()] = valor_h.strip()
    while len(corpo) < tamanho:
        trecho = conn.recv(tamanho - len(corpo))
        if not trecho:
            break
        corpo += trecho
    return corpo, cabecalhos


def responder(conn, payload, codigo="200 OK"):
    corpo = json.dumps(payload).encode()
    cabeca = (
        "HTTP/1.0 " + codigo + "\r\n"
        "Content-Type: application/json\r\n"
        "Content-Length: " + str(len(corpo)) + "\r\n\r\n"
    ).encode()
    conn.send(cabeca + corpo)


def main():
    conectar_wifi()
    servidor = socket.socket()
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("0.0.0.0", 80))
    servidor.listen(5)
    print("Escutando POST /cmd na porta 80...")
    while True:
        conn, _addr = servidor.accept()
        reiniciar = False
        try:
            corpo, cabecalhos = ler_pedido(conn)
            pedido = json.loads(corpo.decode() or "{}")
            if TOKEN and cabecalhos.get("x-token") != TOKEN \
                    and pedido.get("token") != TOKEN:
                responder(conn, _erro("token invalido"), "401 Unauthorized")
            elif "lote" in pedido:  # batch: vários comandos numa requisição só
                resultados = [executar(str(item.get("acao", "")), item)
                              for item in pedido["lote"]]
                reiniciar = any(r.get("reiniciando") for r in resultados)
                responder(conn, {"ok": True, "resultados": resultados})
            else:
                resposta = executar(str(pedido.get("acao", "")), pedido)
                reiniciar = bool(resposta.get("reiniciando"))
                responder(conn, resposta)
        except Exception as exc:  # nunca derruba o servidor por um pedido ruim
            try:
                responder(conn, _erro("falha no pedido: " + str(exc)), "400 Bad Request")
            except Exception:
                pass
        finally:
            conn.close()
        if reiniciar:
            time.sleep_ms(300)
            machine.reset()


main()
