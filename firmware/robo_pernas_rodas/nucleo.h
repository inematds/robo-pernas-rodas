// Lógica do robô em C++ puro: cinemática, passada, troca de modo e controle das rodas.
// Não usa nada do Arduino: o mesmo arquivo roda no ESP32 e no teste do PC (firmware/teste/teste.cpp).
#pragma once
#include <math.h>
#include <stdlib.h>
#include "geometria.h"

namespace robo {

static const float GR = 57.29577951f;
enum Junta { GIRO = 0, COXA = 1, JOELHO = 2, QUADRIL = 3 };
enum Lado { ESQ = 0, DIR = 1 };
enum Modo { DESARMADO, PASSO, DESCENDO, RECOLHENDO, RODA, ABRINDO, SUBINDO };

struct Alvo {
  float j[2][4];     // graus: [lado][junta]
  float roda[2];     // rad/s no eixo do motor, + = para a frente
};

inline float lim(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }
inline float suave(float u) { u = lim(u, 0, 1); return u * u * (3 - 2 * u); }

// Ponta (x, y, z) no corpo, com y já positivo para fora. false = fora do alcance ou do curso.
inline bool ik(float x, float y, float z, float* g, float* c, float* j) {
  float dx = x - G_XG, dy = y - G_YG, r = sqrtf(dx * dx + dy * dy);
  if (r < 1) return false;
  *g = (atan2f(dy, dx) - asinf(G_EPE / r)) * GR;
  float rr = sqrtf(r * r - G_EPE * G_EPE) - G_COXA, zz = z - G_ZFEMUR;
  float cj = (rr * rr + zz * zz - G_FEMUR * G_FEMUR - G_CANELA * G_CANELA) / (2 * G_FEMUR * G_CANELA);
  if (cj > 1 || cj < -1) return false;
  float a = acosf(cj);
  *j = a * GR;
  *c = (atan2f(zz, rr) + atan2f(G_CANELA * sinf(a), G_FEMUR + G_CANELA * cosf(a))) * GR;
  const float q[3] = {*g, *c, *j};
  for (int i = 0; i < 3; i++) if (q[i] < G_LIM[i][0] || q[i] > G_LIM[i][1]) return false;
  return true;
}

inline float quadril_de_altura(float h) { return asinf(lim((h - G_RODA) / G_LTRAS, -1, 1)) * GR; }
inline float x_roda(float q) { return -G_LTRAS * cosf(q / GR); }

class Robo {
 public:
  // comandos: v em mm/s (+ frente), w em rad/s (+ gira para a esquerda)
  float v_cmd = 0, w_cmd = 0;
  Modo modo = DESARMADO;
  Alvo alvo;
  int erros_ik = 0;

  static constexpr float T = 1.6f;          // período da passada (s)
  static constexpr float D = 0.62f;         // fração do tempo com a ponta no chão (> 0,5: nunca as duas no ar)
  static constexpr float X_LONGE = 285;     // onde as pontas apoiam com o corpo baixo
  static constexpr float V_RODA = 220;      // mm/s no modo RODA
  float v_passo_max() const { return G_PASSO / (D * T); }

  Robo() { parado(); }

  void parado() { pes(G_ALT_PASSO, G_XPE, 0, 0, 0, 0); alvo.roda[0] = alvo.roda[1] = 0; q_ant_ = alvo.j[ESQ][QUADRIL]; }

  void armar() { if (modo == DESARMADO) { parado(); modo = PASSO; t_ = 0; amp_ = 0; v_ = w_ = 0; } }
  void desarmar() { modo = DESARMADO; v_ = w_ = 0; alvo.roda[0] = alvo.roda[1] = 0; }
  // pede a troca; só começa quando a passada parou com as duas pontas no chão
  bool pedir_roda() { if (modo != PASSO || amp_ > 0.02f) return false; modo = DESCENDO; t_ = 0; return true; }
  bool pedir_passo() { if (modo != RODA || fabsf(v_) + fabsf(w_) > 0.5f) return false; modo = ABRINDO; t_ = 0; return true; }
  bool em_passada() const { return amp_ > 0.02f; }

  void tick(float dt) {
    if (modo == DESARMADO) return;
    float vmax = modo == RODA ? V_RODA : v_passo_max(), wmax = modo == RODA ? 1.5f : 0.14f;
    bool anda = modo == PASSO || modo == RODA;
    rampa(v_, anda ? lim(v_cmd, -vmax, vmax) : 0, (modo == RODA ? 300 : 40) * dt);
    rampa(w_, anda ? lim(w_cmd, -wmax, wmax) : 0, (modo == RODA ? 3.0f : 0.25f) * dt);
    float ds = 0;                                   // rolagem extra da roda no chão durante a troca de modo (mm/s)
    switch (modo) {
      case PASSO: passada(dt); break;
      case DESCENDO: {                              // corpo desce até a esfera, pontas firmes no chão
        t_ += dt; float u = suave(t_ / 2.5f);
        ds = baixar(u, dt); if (t_ >= 2.5f) { modo = RECOLHENDO; t_ = 0; guarda(); } break; }
      case RECOLHENDO: {                            // peso já na esfera: recolhe as pernas da frente
        t_ += dt; recolher(suave(t_ / 1.8f)); if (t_ >= 1.8f) { modo = RODA; t_ = 0; } break; }
      case ABRINDO: {
        t_ += dt; recolher(1 - suave(t_ / 1.8f)); if (t_ >= 1.8f) { modo = SUBINDO; t_ = 0; } break; }
      case SUBINDO: {
        t_ += dt; ds = baixar(1 - suave(t_ / 2.5f), dt); if (t_ >= 2.5f) { modo = PASSO; t_ = 0; amp_ = 0; parado_ = true; } break; }
      default: break;
    }
    // motor preso na perna: se o quadril gira, a roda precisa compensar para o contato não patinar
    float q = alvo.j[ESQ][QUADRIL], dq = (q - q_ant_) / GR / dt;
    q_ant_ = q;
    for (int s = 0; s < 2; s++) {
      float y = s == ESQ ? G_YRODA : -G_YRODA;
      alvo.roda[s] = (v_ - w_ * y + ds) / G_RODA + dq;
    }
  }

  float velocidade() const { return v_; }
  float giro() const { return w_; }
  float fase() const { return fase_; }
  bool no_chao[2] = {true, true};
  float pe_x[2], pe_y[2], pe_z[2];

 private:
  float t_ = 0, fase_ = 0, amp_ = 0, v_ = 0, w_ = 0, q_ant_ = 0, x_ant_ = 0;
  bool parado_ = true;
  float ini_[2][3];

  static void rampa(float& a, float b, float p) { a = a < b ? fminf(a + p, b) : fmaxf(a - p, b); }

  void poe(int s, float x, float y, float z) {
    float g, c, j;
    pe_x[s] = x; pe_y[s] = y; pe_z[s] = z;
    if (ik(x, y, z, &g, &c, &j)) { alvo.j[s][0] = g; alvo.j[s][1] = c; alvo.j[s][2] = j; }
    else erros_ik++;                               // fora do curso: mantém o último alvo bom
  }

  void pes(float h, float x, float dxe, float dxd, float ze, float zd) {
    poe(ESQ, x + dxe, G_YPE, -h + ze); poe(DIR, x + dxd, G_YPE, -h + zd);
    alvo.j[ESQ][QUADRIL] = alvo.j[DIR][QUADRIL] = quadril_de_altura(h);
  }

  void passada(float dt) {
    bool quer = fabsf(v_) > 1 || fabsf(w_) > 0.005f;
    // começa e termina devagar: a amplitude sobe e desce em um período
    rampa(amp_, quer ? 1 : 0, dt / T);
    if (amp_ <= 0) { fase_ = D * 0.25f; no_chao[0] = no_chao[1] = true; pes(G_ALT_PASSO, G_XPE, 0, 0, 0, 0); return; }
    fase_ += dt / T; if (fase_ >= 1) fase_ -= 1;
    float xr = x_roda(alvo.j[ESQ][QUADRIL]);       // o robô gira em torno do eixo das rodas
    for (int s = 0; s < 2; s++) {
      float f = fase_ + (s == DIR ? 0.5f : 0); if (f >= 1) f -= 1;
      float yc = s == ESQ ? G_YPE : -G_YPE;
      float sx = -(v_ - w_ * yc) * D * T, sy = -(w_ * (G_XPE - xr)) * D * T;   // quanto a ponta anda para trás no corpo, em um apoio
      float k = 1, m = sqrtf(sx * sx + sy * sy);
      if (m > G_PASSO * 1.05f) k = G_PASSO * 1.05f / m;
      float u, z = 0;
      if (f < D) { u = f / D - 0.5f; no_chao[s] = true; }
      else { float a = (f - D) / (1 - D); u = 0.5f - suave(a); z = G_LEVANTA * amp_ * sinf(a * 3.14159265f); no_chao[s] = false; }
      float x = G_XPE + k * sx * u * amp_, y = yc + k * sy * u * amp_;
      poe(s, x, s == ESQ ? y : -y, -G_ALT_PASSO + z);
    }
  }

  float baixar(float u, float dt) {
    float h = G_ALT_PASSO + (G_ALT_RODA - G_ALT_PASSO) * u, x = G_XPE + (X_LONGE - G_XPE) * u;
    pes(h, x, 0, 0, 0, 0);
    no_chao[0] = no_chao[1] = true;
    float xr = x_roda(alvo.j[ESQ][QUADRIL]) - x;   // contato da roda em relação às pontas, que não saem do lugar
    if (t_ <= dt * 1.5f) x_ant_ = xr;
    float ds = (xr - x_ant_) / dt;
    x_ant_ = xr;
    return ds;
  }

  void guarda() { for (int s = 0; s < 2; s++) for (int i = 0; i < 3; i++) ini_[s][i] = alvo.j[s][i]; }
  void recolher(float u) {
    static const float fim[3] = {10, 72, 112};
    for (int s = 0; s < 2; s++) {
      // primeiro sobe a coxa, depois dobra o joelho
      float a = lim(u * 1.4f, 0, 1), b = lim(u * 1.4f - 0.4f, 0, 1);
      alvo.j[s][GIRO] = ini_[s][0] + (fim[0] - ini_[s][0]) * b;
      alvo.j[s][COXA] = ini_[s][1] + (fim[1] - ini_[s][1]) * a;
      alvo.j[s][JOELHO] = ini_[s][2] + (fim[2] - ini_[s][2]) * b;
      no_chao[s] = u < 0.01f;
    }
  }
};

// ---- servos: junta (graus) -> pulso (µs) --------------------------------------------------------------------------
// Servo de 180° com 500–2500 µs (ficha DS3235). Monta-se o disco com o servo no centro (1500 µs) e a junta em CENTRO.
static const float CENTRO[4] = {30, 30, 69, 40};
static const int SINAL[2][4] = {{+1, -1, -1, -1}, {-1, +1, +1, +1}};
inline float pulso(int lado, int junta, float graus, float ajuste) {
  graus = lim(graus, G_LIM[junta][0], G_LIM[junta][1]);
  return lim(1500.0f + SINAL[lado][junta] * (graus - CENTRO[junta] + ajuste) * (2000.0f / 180.0f), 500, 2500);
}

// ---- velocidade da roda: PI com limite -----------------------------------------------------------------------------
struct ControlePI {
  float kp = 0.035f, ki = 0.25f, soma = 0;
  float passo(float alvo, float medido, float dt, float vmax) {   // rad/s -> fração de PWM (-1..1)
    if (fabsf(alvo) < 0.02f) { soma = 0; return 0; }
    float e = alvo - medido, u = alvo / vmax + kp * e + ki * (soma + e * dt);
    if (fabsf(u) < 1) soma += e * dt;
    return lim(u, -1, 1);
  }
};

// ---- bateria 3S: avisa e desliga antes de estragar a célula ---------------------------------------------------------
struct Bateria {
  float v = 0, baixo_ = 0;
  enum Estado { OK, AVISO, CORTE } estado = OK;
  void passo(float medida, float dt) {
    v = v == 0 ? medida : v + (medida - v) * lim(dt / 0.5f, 0, 1);
    baixo_ = v < 9.9f ? baixo_ + dt : 0;            // 3,3 V por célula, por 2 s: queda rápida de partida não conta
    if (baixo_ > 2) estado = CORTE;
    else if (estado == CORTE) { if (v > 10.8f) estado = OK; }        // só sai do corte com bateria trocada ou carregada
    else estado = v < 10.5f ? AVISO : OK;
  }
};

// ---- roda travada: manda girar e o encoder não conta --------------------------------------------------------------
struct Travada {
  float forte_[2] = {0, 0}, lenta_[2] = {0, 0};
  // true = quem chama desarma. Duas regras, só com o robô armado:
  //  força acima de 35% e roda parada por 1 s; ou pedido acima de 12 mm/s e roda parada por 3 s, com qualquer força.
  bool passo(const float pwm[2], const float alvo[2], const float medido[2], float dt) {
    bool r = false;
    for (int s = 0; s < 2; s++) {
      bool parada = fabsf(medido[s]) < 0.1f;
      forte_[s] = parada && fabsf(pwm[s]) > 0.35f ? forte_[s] + dt : 0;
      lenta_[s] = parada && fabsf(alvo[s]) > 0.3f ? lenta_[s] + dt : 0;
      r |= forte_[s] > 1.0f || lenta_[s] > 3.0f;
    }
    return r;
  }
  void zera() { for (int s = 0; s < 2; s++) forte_[s] = lenta_[s] = 0; }
};

// ---- teste de bancada do motor: pulso curto que se interrompe sozinho ------------------------------------------------
struct PulsoTeste {
  float t = 0;
  enum Fim { SEGUE, OK, PRESA, BATERIA };
  // chamada a cada 20 ms com a tensão lida agora e as contagens desde o começo
  Fim passo(float volts, long contagens, float dt) {
    if (volts < (t == 0 ? 10.5f : 9.9f)) return BATERIA;          // para começar cada motor: 10,5 V; já girando: 9,9 V
    t += dt;
    if (t > 0.3f && labs(contagens) < 10) return PRESA;
    return t > 0.67f ? OK : SEGUE;                                // 0,68 s: nunca passa de 0,7
  }
};

}  // namespace robo
