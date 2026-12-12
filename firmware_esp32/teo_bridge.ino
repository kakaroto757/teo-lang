/*
 * Téo Bridge — firmware-ponte ESP32 para a linguagem Téo (v1.1.0)
 * =================================================================
 * Grave UMA vez neste arquivo no seu ESP32 (Arduino IDE, placa "ESP32 Dev
 * Module") e a Téo passa a controlar a placa pela rede:
 *
 *     POST http://<ip-da-placa>/cmd   {"acao": "status"}
 *     POST http://<ip-da-placa>/cmd   {"acao": "desenhar_pixel", "x": 2, "y": 1, "r": 255, "g": 0, "b": 0}
 *
 * Bibliotecas (instalar pela IDE: Sketch > Include Library > Manage):
 *   - Adafruit SSD1306 + Adafruit GFX (display OLED I2C)
 *   - Adafruit NeoPixel (matriz/LEDs WS2812)
 *   - ESP32Servo (servo motor)
 *   - DHT sensor library (temperatura/umidade) — opcional
 * Desligue um módulo com a flag dele = 0 aqui embaixo se não tiver o
 * hardware ligado (aí ele responde erro amigável em vez de travar).
 *
 * Pinos padrão (troque aqui se a sua montagem for outra):
 *   OLED SSD1306: SDA=GPIO21, SCL=GPIO22, endereço 0x3C
 *   Matriz NeoPixel: GPIO13 (8x8 = 64 LEDs)
 *   Servo: GPIO14 · Buzzer: GPIO25 · DHT22: GPIO15
 *   Ultrassônico HC-SR04: TRIG=GPIO5, ECHO=GPIO18
 */

#include <WiFi.h>
#include <WebServer.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_NeoPixel.h>
#include <ESP32Servo.h>

// ------------------------------------------------------------- CONFIGURAÇÃO
const char *WIFI_SSID = "SUA_REDE_WIFI";   // <-- troque pelo nome da sua rede
const char *WIFI_SENHA = "SUA_SENHA";      // <-- troque pela senha
const char *TOKEN_SECRETO = "";  // v1.1.1: defina um segredo (ex.: "meu_segredo")
                                 // para exigir token em todo /cmd. Vazio = aceita tudo.

const int PINO_OLED_SDA = 21, PINO_OLED_SCL = 22;
const uint8_t ENDERECO_OLED = 0x3C;
const int PINO_MATRIZ = 13;
const int PINO_SERVO = 14, PINO_BUZZER = 25, PINO_DHT = 15;
const int PINO_TRIG = 5, PINO_ECHO = 18;

#define USAR_OLED 1
#define USAR_MATRIZ 1
#define USAR_SERVO 1
#define USAR_DHT 1

// ------------------------------------------------------------------- objetos
WebServer servidor(80);
#if USAR_OLED
Adafruit_SSD1306 display(128, 64, &Wire, -1);
#endif
#if USAR_MATRIZ
Adafruit_NeoPixel matriz(64, PINO_MATRIZ, NEO_GRB + NEO_KHZ800);
int matrizLarg = 8, matrizAlt = 8;
#endif
#if USAR_SERVO
Servo servo;
#endif
#if USAR_DHT
#include <DHT.h>
DHT dht(PINO_DHT, DHT22);
#endif

int cursorOledX = 0, cursorOledY = 0;
bool reiniciarDepois = false;

// ------------------------------------------------------------ leitura do JSON
// (parser mínimo de propósito: a Téo manda JSON simples e nós lemos os campos)
String lerTexto(const String &corpo, const String &chave, const String &padrao = "") {
  int p = corpo.indexOf("\"" + chave + "\"");
  if (p < 0) return padrao;
  int dois = corpo.indexOf(':', p);
  if (dois < 0) return padrao;
  int i = dois + 1;
  while (i < (int)corpo.length() && (corpo[i] == ' ' || corpo[i] == '\t')) i++;
  if (i >= (int)corpo.length() || corpo[i] != '"') return padrao;
  int fim = corpo.indexOf('"', i + 1);
  if (fim < 0) return padrao;
  return corpo.substring(i + 1, fim);
}

long lerLong(const String &corpo, const String &chave, long padrao = 0) {
  int p = corpo.indexOf("\"" + chave + "\"");
  if (p < 0) return padrao;
  int dois = corpo.indexOf(':', p);
  if (dois < 0) return padrao;
  int i = dois + 1;
  while (i < (int)corpo.length() && (corpo[i] == ' ' || corpo[i] == '\t')) i++;
  int inicio = i;
  if (i < (int)corpo.length() && corpo[i] == '-') i++;
  while (i < (int)corpo.length() && isDigit(corpo[i])) i++;
  if (i == inicio) return padrao;
  return corpo.substring(inicio, i).toInt();
}

bool temChave(const String &corpo, const String &chave) {
  return corpo.indexOf("\"" + chave + "\"") >= 0;
}

void responder(const String &json) {
  servidor.send(200, "application/json", json);
}

void responderErro(const String &msg) {
  responder("{\"ok\":false,\"erro\":\"" + msg + "\"}");
}

// -------------------------------------------------------------------- /cmd
bool tokenConfere(const String &corpo) {
  // Sem token configurado, aceita tudo (modo simples). Com token, exige o
  // cabeçalho X-Token ou o campo "token" do JSON batendo com TOKEN_SECRETO.
  if (String(TOKEN_SECRETO).length() == 0) return true;
  if (servidor.header("X-Token") == String(TOKEN_SECRETO)) return true;
  return lerTexto(corpo, "token", "") == String(TOKEN_SECRETO);
}

String executarAcao(const String &corpo) {
  String acao = lerTexto(corpo, "acao", "");

  if (acao == "status") {
    return "{\"ok\":true,\"modo\":\"real\",\"ip\":\"" + WiFi.localIP().toString() + "\"}");
  } else if (acao == "ip") {
    return "{\"ok\":true,\"ip\":\"" + WiFi.localIP().toString() + "\"}");
  } else if (acao == "reiniciar") {
    return "{\"ok\":true,\"reiniciando\":true}");
    reiniciarDepois = true;  // reinicia no loop, depois de responder
  } else if (acao == "pino_digital" || acao == "controlar_led" || acao == "controlar_rele") {
    int pino = (int)lerLong(corpo, "pino", 0);
    int valor = (int)lerLong(corpo, "valor", 0);
    pinMode(pino, OUTPUT);
    digitalWrite(pino, valor ? HIGH : LOW);
    return "{\"ok\":true,\"pino\":" + String(pino) + ",\"valor\":" + String(valor) + "}");
  } else if (acao == "leitura_digital") {
    int pino = (int)lerLong(corpo, "pino", 0);
    pinMode(pino, INPUT);
    return "{\"ok\":true,\"valor\":" + String(digitalRead(pino)) + "}");
  } else if (acao == "ler_analogico") {
    int pino = (int)lerLong(corpo, "pino", 36);
    return "{\"ok\":true,\"valor\":" + String(analogRead(pino)) + "}");
  } else if (acao == "saida_pwm") {
    int pino = (int)lerLong(corpo, "pino", 0);
    int valor = constrain((int)lerLong(corpo, "valor", 0), 0, 255);
    ledcAttach(pino, 5000, 10);                       // núcleo ESP32 3.x
    ledcWrite(pino, valor * 1023 / 255);
    return "{\"ok\":true,\"pino\":" + String(pino) + ",\"valor\":" + String(valor) + "}");
  } else if (acao == "pulsar_pino") {
    int pino = (int)lerLong(corpo, "pino", 0);
    long ms = lerLong(corpo, "ms", 200);
    pinMode(pino, OUTPUT);
    digitalWrite(pino, HIGH);
    delay(ms);
    digitalWrite(pino, LOW);
    return "{\"ok\":true,\"pino\":" + String(pino) + ",\"ms\":" + String(ms) + "}");
  }
#if USAR_MATRIZ
  else if (acao == "cor_rgb") {
    int indice = (int)lerLong(corpo, "pixel", -1);
    uint32_t cor = matriz.Color((uint8_t)lerLong(corpo, "r", 0),
                                 (uint8_t)lerLong(corpo, "g", 0),
                                 (uint8_t)lerLong(corpo, "b", 0));
    if (indice < 0) matriz.fill(cor);
    else matriz.setPixelColor(indice, cor);
    matriz.show();
    return "{\"ok\":true}");
  } else if (acao == "desenhar_pixel") {
    int x = (int)lerLong(corpo, "x", 0), y = (int)lerLong(corpo, "y", 0);
    matrizLarg = max(matrizLarg, x + 1);
    matrizAlt = max(matrizAlt, y + 1);
    matriz.setPixelColor(y * matrizLarg + x,
                         matriz.Color((uint8_t)lerLong(corpo, "r", 0),
                                      (uint8_t)lerLong(corpo, "g", 0),
                                      (uint8_t)lerLong(corpo, "b", 255)));
    matriz.show();
    return "{\"ok\":true,\"x\":" + String(x) + ",\"y\":" + String(y) + "}");
  } else if (acao == "matriz_led") {
    matrizLarg = constrain((int)lerLong(corpo, "largura", 8), 1, 64);
    matrizAlt = constrain((int)lerLong(corpo, "altura", 8), 1, 64);
    matriz.clear();
    int ini = corpo.indexOf("\"pixels\"");
    int abre = corpo.indexOf('[', ini);
    while (true) {
      int obj = corpo.indexOf('{', abre);
      int fecha = corpo.indexOf('}', obj);
      if (obj < 0 || fecha < 0) break;
      String trecho = corpo.substring(obj, fecha + 1);
      if (temChave(trecho, "x")) {
        int x = (int)lerLong(trecho, "x", 0), y = (int)lerLong(trecho, "y", 0);
        matriz.setPixelColor(y * matrizLarg + x,
                             matriz.Color((uint8_t)lerLong(trecho, "r", 255),
                                          (uint8_t)lerLong(trecho, "g", 255),
                                          (uint8_t)lerLong(trecho, "b", 255)));
      }
      abre = fecha;
    }
    matriz.show();
    return "{\"ok\":true}");
  } else if (acao == "apagar_leds") {
    matriz.clear();
    matriz.show();
    return "{\"ok\":true}");
  } else if (acao == "brilho_led") {
    int brilho = constrain((int)lerLong(corpo, "valor", 255), 0, 255);
    matriz.setBrightness(brilho);
    matriz.show();
    return "{\"ok\":true,\"brilho\":" + String(brilho) + "}");
  }
#endif
#if USAR_OLED
  else if (acao == "escrever_oled") {
    String texto = lerTexto(corpo, "texto", "");
    if (temChave(corpo, "linha")) cursorOledY = (int)lerLong(corpo, "linha", cursorOledY);
    display.setCursor(cursorOledX * 6, cursorOledY * 8);
    display.print(texto);
    display.display();
    cursorOledY++;
    return "{\"ok\":true}");
  } else if (acao == "posicao_oled") {
    cursorOledX = constrain((int)lerLong(corpo, "x", 0), 0, 20);
    cursorOledY = constrain((int)lerLong(corpo, "y", 0), 0, 7);
    return "{\"ok\":true}");
  } else if (acao == "limpar_oled") {
    display.clearDisplay();
    display.display();
    cursorOledX = cursorOledY = 0;
    return "{\"ok\":true}");
  } else if (acao == "bitmap_oled") {
    display.clearDisplay();
    if (temChave(corpo, "bitmap")) {
      String desenho = lerTexto(corpo, "bitmap", "");
      int y = 0, x = 0;
      for (unsigned int i = 0; i < desenho.length(); i++) {
        char c = desenho[i];
        if (c == '/') { y++; x = 0; }
        else {
          if (c == '1' || c == '#') display.drawPixel(x, y, SSD1306_WHITE);
          x++;
        }
      }
    }
    display.display();
    return "{\"ok\":true}");
  }
#endif
#if USAR_DHT
  else if (acao == "ler_temperatura" || acao == "ler_umidade") {
    float t = dht.readTemperature();
    float u = dht.readHumidity();
    if (isnan(t) || isnan(u)) {
      return "{\"ok\":false,\"erro\":\"DHT sem leitura\"}";
    } else if (acao == "ler_temperatura") {
      return "{\"ok\":true,\"temperatura\":" + String(t, 1) + "}");
    } else {
      return "{\"ok\":true,\"umidade\":" + String(u, 0) + "}");
    }
  }
#endif
  else if (acao == "ler_distancia") {
    int trig = (int)lerLong(corpo, "trig", PINO_TRIG);
    int echo = (int)lerLong(corpo, "echo", PINO_ECHO);
    pinMode(trig, OUTPUT);
    pinMode(echo, INPUT);
    digitalWrite(trig, LOW);
    delayMicroseconds(2);
    digitalWrite(trig, HIGH);
    delayMicroseconds(10);
    digitalWrite(trig, LOW);
    long duracao = pulseIn(echo, HIGH, 30000);
    float cm = duracao * 0.0343f / 2.0f;
    return "{\"ok\":true,\"distancia_cm\":" + String(cm, 1) + "}");
  }
#if USAR_SERVO
  else if (acao == "mover_servo") {
    int pino = (int)lerLong(corpo, "pino", PINO_SERVO);
    int angulo = constrain((int)lerLong(corpo, "angulo", 90), 0, 180);
    servo.attach(pino);
    servo.write(angulo);
    return "{\"ok\":true,\"angulo\":" + String(angulo) + "}");
  }
#endif
  else if (acao == "tocar_buzzer") {
    int pino = (int)lerLong(corpo, "pino", PINO_BUZZER);
    int freq = (int)lerLong(corpo, "frequencia", 880);
    int ms = (int)lerLong(corpo, "ms", 200);
    tone(pino, freq, ms);
    return "{\"ok\":true,\"frequencia\":" + String(freq) + "}");
  } else {
    return "{\"ok\":false,\"erro\":\"acao desconhecida: " + acao + "\"}";
  }
}


void tratarCmd() {
  String corpo = servidor.arg("plain");
  if (!tokenConfere(corpo)) {
    responderErro("token invalido");
    return;
  }
  if (temChave(corpo, "lote")) {
    // Lote (batch): vários comandos num JSON só, uma requisição só.
    String resultados = "[";
    int i = corpo.indexOf('[', corpo.indexOf("\"lote\""));
    bool primeiro = true;
    while (i >= 0 && i < (int)corpo.length()) {
      if (corpo[i] == '{') {
        int prof = 0, j = i;
        while (j < (int)corpo.length()) {
          if (corpo[j] == '{') prof++;
          else if (corpo[j] == '}') { prof--; if (prof == 0) break; }
          j++;
        }
        if (!primeiro) resultados += ",";
        resultados += executarAcao(corpo.substring(i, j + 1));
        primeiro = false;
        i = j;
      }
      i++;
    }
    responder("{\"ok\":true,\"resultados\":" + resultados + "]}");
    return;
  }
  responder(executarAcao(corpo));
}

// ----------------------------------------------------------------------- setup
void setup() {
  Serial.begin(115200);
  pinMode(PINO_BUZZER, OUTPUT);

  Wire.begin(PINO_OLED_SDA, PINO_OLED_SCL);
#if USAR_OLED
  if (display.begin(SSD1306_SWITCHCAPVCC, ENDERECO_OLED)) {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("Teo Bridge");
    display.display();
  } else {
    Serial.println("[aviso] OLED nao encontrado (siga sem display)");
  }
#endif
#if USAR_MATRIZ
  matriz.begin();
  matriz.setBrightness(128);
  matriz.clear();
  matriz.show();
#endif
#if USAR_DHT
  dht.begin();
#endif

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  Serial.print("Conectando no Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(400);
    Serial.print(".");
  }
  Serial.println("\nTeo Bridge no ar! IP: " + WiFi.localIP().toString());

  servidor.on("/cmd", HTTP_POST, tratarCmd);
  servidor.on("/", HTTP_GET, []() {
    servidor.send(200, "text/plain", "Teo Bridge: POST /cmd com JSON {\"acao\": \"...\"}");
  });
  servidor.begin();
}

void loop() {
  servidor.handleClient();
  if (reiniciarDepois) {
    delay(300);
    ESP.restart();
  }
}
