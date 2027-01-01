// robo-pernas-rodas: ESP32 + PCA9685 (8 servos) + TB6612FNG (2 motores com encoder).
// Ao ligar fica DESARMADO: servos sem sinal e motores soltos, até o comando "a".
// Serial 115200:  a armar · d desarmar · c centro (montagem) · p <v> <w> andar (mm/s, rad/s) · r modo RODA · e modo PASSO
//                 j <lado 0|1> <junta 0..3> <graus> ajuste · g grava ajustes · z testa motores com as rodas no ar · ? estado
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include "config.h"
#include "nucleo.h"

using namespace robo;
static Robo bot;
static ControlePI pi_[2];
static Bateria bat;
static Travada trava;
static Preferences mem;
static WebServer web(80);
static float ajuste[2][4];
static volatile long enc[2];
static float med[2];
static uint32_t ultimo_cmd = 0;
static bool centro = false;
static bool pca_ok = false;

// ---------------- PCA9685 direto pelo I2C -------------------------------------------------------------------------
static const uint8_t PCA = 0x40;
static bool pca_reg(uint8_t r, uint8_t v) { Wire.beginTransmission(PCA); Wire.write(r); Wire.write(v); return Wire.endTransmission() == 0; }
static bool pca_inicia() {
  bool ok = pca_reg(0x00, 0x10);             // dorme para mudar a frequência
  ok &= pca_reg(0xFE, 121);                  // 25 MHz / (4096 x 50 Hz) - 1
  ok &= pca_reg(0x00, 0x20);                 // acorda, endereço automático
  delay(1);
  ok &= pca_reg(0x01, 0x04);                 // saída em totem
  return ok;
}
static bool pca_us(uint8_t ch, float us) {
  uint16_t t = (uint16_t)(us * 4096.0f / 20000.0f + 0.5f);
  Wire.beginTransmission(PCA); Wire.write(0x06 + 4 * ch);
  Wire.write(0); Wire.write(0); Wire.write(t & 0xFF); Wire.write(t >> 8);
  return Wire.endTransmission() == 0;
}

// ---------------- motores -------------------------------------------------------------------------------------------
static void motor(int s, float u) {
  u *= SINAL_MOTOR[s];
  const int pwm[2] = {PIN_PWMA, PIN_PWMB}, i1[2] = {PIN_AIN1, PIN_BIN1}, i2[2] = {PIN_AIN2, PIN_BIN2};
  digitalWrite(i1[s], u > 0); digitalWrite(i2[s], u < 0);
  ledcWrite(pwm[s], (uint32_t)(fabsf(u) * 1023));
}
static void IRAM_ATTR isr_e() { enc[0] += digitalRead(PIN_ENC_EA) == digitalRead(PIN_ENC_EB) ? 1 : -1; }
static void IRAM_ATTR isr_d() { enc[1] += digitalRead(PIN_ENC_DA) == digitalRead(PIN_ENC_DB) ? 1 : -1; }

static void solta() { digitalWrite(PIN_OE, HIGH); digitalWrite(PIN_STBY, LOW); motor(0, 0); motor(1, 0); pi_[0].soma = pi_[1].soma = 0; trava.zera(); }
static void desarma(const char* por) { bot.desarmar(); centro = false; solta(); Serial.printf("DESARMADO: %s\n", por); }

static bool escreve_servos() {
  bool ok = true;
  for (int s = 0; s < 2; s++) for (int j = 0; j < 4; j++)
    ok &= pca_us(CANAL[s][j], pulso(s, j, centro ? CENTRO[j] : bot.alvo.j[s][j], ajuste[s][j]));
  return ok;
}

// nada recebe força (armar, centro, teste de motor) com bateria baixa ou sem bateria
static float le_bateria() { return analogReadMilliVolts(PIN_VBAT) * 1e-3f * VBAT_FATOR; }
static bool bateria_ok() {
  if (bat.estado != Bateria::CORTE && bat.v >= 10.5f) return true;
  Serial.printf("bateria em %.1f V: ligue ou carregue antes\n", bat.v);
  return false;
}

static void arma() {
  if (!pca_ok) { Serial.println("PCA9685 nao respondeu no I2C: confira SDA, SCL e 3V3"); return; }
  if (!bateria_ok()) return;
  centro = false; bot.v_cmd = bot.w_cmd = 0;
  if (bot.modo != DESARMADO) bot.desarmar();
  bot.armar();
  if (!escreve_servos()) { desarma("I2C"); return; }
  digitalWrite(PIN_OE, LOW); digitalWrite(PIN_STBY, HIGH);
  ultimo_cmd = millis();
  Serial.println("ARMADO em modo PASSO. Segure o robo no suporte na primeira vez.");
}

static void estado(char* b, size_t n) {
  static const char* M[] = {"DESARMADO", "PASSO", "DESCENDO", "RECOLHENDO", "RODA", "ABRINDO", "SUBINDO"};
  snprintf(b, n, "{\"modo\":\"%s\",\"bat\":%.2f,\"v\":%.0f,\"w\":%.2f,\"rodas\":[%.2f,%.2f],\"ik\":%d}", M[bot.modo], bat.v, bot.velocidade(), bot.giro(), med[0], med[1], bot.erros_ik);
}

// ---------------- testa um motor por vez, com as rodas no ar -----------------------------------------------------------
static void testa_motores() {
  if (bot.modo != DESARMADO) { Serial.println("desarme antes (d)"); return; }
  if (!bateria_ok()) return;
  for (int s = 0; s < 2; s++) {
    const char* nome = s ? "DIREITO" : "ESQUERDO";
    long a = enc[s];
    PulsoTeste pulso;
    PulsoTeste::Fim fim = pulso.passo(le_bateria(), 0, 0);       // confere a bateria antes de dar força a CADA motor
    if (fim == PulsoTeste::SEGUE) { digitalWrite(PIN_STBY, HIGH); motor(s, 0.35f); }
    while (fim == PulsoTeste::SEGUE) { delay(20); fim = pulso.passo(le_bateria(), enc[s] - a, 0.02f); }
    motor(s, 0); digitalWrite(PIN_STBY, LOW);
    if (fim == PulsoTeste::BATERIA) { Serial.printf("motor %s: parei, bateria caiu para %.1f V\n", nome, le_bateria()); return; }
    if (fim == PulsoTeste::PRESA) { Serial.printf("motor %s: parei, sem contagem. Roda presa, encoder ou divisor\n", nome); continue; }
    delay(200);
    long d = (enc[s] - a) * SINAL_ENC[s];
    Serial.printf("motor %s: %ld contagens. %s\n", nome, d, d > 0 ? "ok: confira se girou para a FRENTE" : "encoder invertido: troque SINAL_ENC");
  }
  digitalWrite(PIN_STBY, LOW);
}

static void comando(const String& l) {
  char c = l.length() ? l[0] : 0;
  float x = 0, y = 0; int s, j;
  switch (c) {
    case 'a': arma(); break;
    case 'd': desarma("pedido"); break;
    case 'c':
      if (!pca_ok) { Serial.println("PCA9685 nao respondeu"); break; }
      if (!bateria_ok()) break;
      bot.desarmar(); digitalWrite(PIN_STBY, LOW); centro = true; escreve_servos(); digitalWrite(PIN_OE, LOW);
      Serial.println("CENTRO: giro 30, coxa +30, joelho 69, quadril 40 graus. Monte os discos assim."); break;
    case 'p': if (sscanf(l.c_str() + 1, "%f %f", &x, &y) >= 1) { bot.v_cmd = x; bot.w_cmd = y; ultimo_cmd = millis(); } break;
    case 'r': Serial.println(bot.pedir_roda() ? "descendo" : "pare primeiro"); break;
    case 'e': Serial.println(bot.pedir_passo() ? "subindo" : "so a partir do modo RODA, parado"); break;
    case 'j': if (sscanf(l.c_str() + 1, "%d %d %f", &s, &j, &x) == 3 && s >= 0 && s < 2 && j >= 0 && j < 4) {
        ajuste[s][j] = lim(x, -12, 12); if (centro) escreve_servos(); Serial.printf("ajuste[%d][%d] = %.1f\n", s, j, ajuste[s][j]); } break;
    case 'g': mem.putBytes("aj", ajuste, sizeof ajuste); Serial.println("ajustes gravados"); break;
    case 'z': testa_motores(); break;
    case '?': { char b[200]; estado(b, sizeof b); Serial.println(b); } break;
  }
}

static const char PAGINA[] PROGMEM = R"HTML(<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>robo-pernas-rodas</title>
<style>body{font:18px sans-serif;background:#0c0c10;color:#eee;text-align:center;margin:16px;touch-action:none}button{font-size:22px;padding:18px;margin:5px;border:0;border-radius:12px;background:#FACC15;min-width:90px;user-select:none}.s{background:#555;color:#fff}#d{background:#e11;color:#fff;width:95%}</style>
<p id=e>...</p><button id=d onclick=f('d')>DESARMAR</button><p><button class=s onclick=f('a')>armar</button><button class=s onclick=f('r')>modo RODA</button><button class=s onclick=f('e')>modo PASSO</button></p>
<p><button data-v=1 data-w=0>frente</button></p><p><button data-v=0 data-w=1>esq</button><button data-v=0 data-w=-1>dir</button></p><p><button data-v=-1 data-w=0>tras</button></p>
<script>let k=null,roda=false;const f=c=>fetch('/c?l='+encodeURIComponent(c),{method:'POST'}).catch(()=>{});
document.querySelectorAll('[data-v]').forEach(b=>{b.onpointerdown=()=>{k=[+b.dataset.v,+b.dataset.w]};b.onpointerup=b.onpointerleave=()=>{if(k){k=null;f('p 0 0')}}});
setInterval(()=>{if(k)f('p '+k[0]*(roda?150:40)+' '+k[1]*(roda?1:.14))},150);
setInterval(()=>fetch('/e').then(r=>r.json()).then(j=>{roda=j.modo=='RODA';e.textContent=j.modo+' · '+j.bat+' V'}).catch(()=>{e.textContent='sem sinal'}),500)</script>)HTML";

void setup() {
  pinMode(PIN_OE, OUTPUT); digitalWrite(PIN_OE, HIGH);
  pinMode(PIN_STBY, OUTPUT); digitalWrite(PIN_STBY, LOW);
  for (int p : {PIN_AIN1, PIN_AIN2, PIN_BIN1, PIN_BIN2}) pinMode(p, OUTPUT);
  ledcAttach(PIN_PWMA, 20000, 10); ledcAttach(PIN_PWMB, 20000, 10);
  for (int p : {PIN_ENC_EA, PIN_ENC_EB, PIN_ENC_DA, PIN_ENC_DB}) pinMode(p, INPUT);
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  Wire.setTimeOut(5);
  pca_ok = pca_inicia();
  solta();
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_EA), isr_e, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_DA), isr_d, CHANGE);
  mem.begin("robo", false);
  if (mem.getBytesLength("aj") == sizeof ajuste) mem.getBytes("aj", ajuste, sizeof ajuste);
  for (auto& l : ajuste) for (float& v : l) if (!(v >= -12 && v <= 12)) v = 0;
  WiFi.softAP(WIFI_NOME, WIFI_SENHA);
  web.on("/", [] { web.send_P(200, "text/html; charset=utf-8", PAGINA); });
  web.on("/e", [] { char b[200]; estado(b, sizeof b); web.send(200, "application/json", b); });
  web.on("/c", HTTP_POST, [] { comando(web.arg("l")); web.send(200, "text/plain", "ok"); });
  web.begin();
  Serial.printf("PCA9685 %s. Rede %s, http://%s. Desarmado.\n", pca_ok ? "ok" : "AUSENTE", WIFI_NOME, WiFi.softAPIP().toString().c_str());
}

void loop() {
  static uint32_t ant = micros();
  static long e_ant[2];
  static String linha;
  web.handleClient();
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') { if (linha.length()) comando(linha); linha = ""; }
    else if (linha.length() < 40) linha += c;
  }
  uint32_t agora = micros();
  if (agora - ant < 20000) return;
  float dt = lim((agora - ant) * 1e-6f, 0.015f, 0.04f);      // se a rede atrasar o laço, o passo não dá salto
  ant = agora;
  bat.passo(le_bateria(), dt);
  for (int s = 0; s < 2; s++) {
    long e = enc[s];
    float w = (e - e_ant[s]) * SINAL_ENC[s] * 6.2831853f / CONTAGENS_POR_VOLTA / dt;
    e_ant[s] = e;
    med[s] += (w - med[s]) * 0.35f;
  }
  if (bat.estado == Bateria::CORTE && (centro || bot.modo != DESARMADO)) { desarma("bateria baixa"); return; }
  if (bot.modo == DESARMADO) return;
  if (millis() - ultimo_cmd > PARADA_SEM_COMANDO_MS) bot.v_cmd = bot.w_cmd = 0;
  bot.tick(dt);
  if (!escreve_servos()) { desarma("I2C falhou"); return; }
  float u[2];
  for (int s = 0; s < 2; s++) { u[s] = pi_[s].passo(bot.alvo.roda[s], med[s], dt, MOTOR_RAD_S_MAX); motor(s, u[s]); }
  if (trava.passo(u, bot.alvo.roda, med, dt)) desarma("roda travada ou encoder sem sinal");
}
