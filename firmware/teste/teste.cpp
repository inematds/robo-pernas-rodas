// Testes do núcleo no PC, sem hardware. Compilar e rodar: bash firmware/teste/rodar.sh
// Com "--csv arquivo" grava a trajetória completa das juntas; cad/conferir_firmware.py a confronta com o CAD.
#include <cstdio>
#include <cstring>
#include "../robo_pernas_rodas/nucleo.h"
using namespace robo;
static int falhas = 0;
#define TESTE(nome, c) do { bool ok_ = (c); printf("%s %s\n", ok_ ? "PASSOU" : "FALHOU", nome); falhas += !ok_; } while (0)

int main(int n, char** a) {
  const float dt = 0.02f;
  FILE* f = n > 2 && !strcmp(a[1], "--csv") ? fopen(a[2], "w") : nullptr;
  if (f) fprintf(f, "t,modo,ge,ce,je,qe,gd,cd,jd,qd,re,rd,apoio_e,apoio_d\n");
  Robo r;
  float t = 0, vmax_junta = 0;
  Alvo ant = r.alvo;
  bool curso = true, duas_no_ar = false;
  auto anda = [&](float seg) {
    for (int i = 0; i < (int)(seg / dt + .5f); i++) {
      r.tick(dt); t += dt;
      for (int s = 0; s < 2; s++) for (int j = 0; j < 4; j++) {
        float v = fabsf(r.alvo.j[s][j] - ant.j[s][j]) / dt;
        if (v > vmax_junta) vmax_junta = v;
        curso &= r.alvo.j[s][j] >= G_LIM[j][0] - .01f && r.alvo.j[s][j] <= G_LIM[j][1] + .01f;
      }
      if (r.modo == PASSO && !r.no_chao[0] && !r.no_chao[1]) duas_no_ar = true;
      ant = r.alvo;
      if (f && i % 2 == 0) {
        fprintf(f, "%.2f,%d", t, (int)r.modo);
        for (int s = 0; s < 2; s++) for (int j = 0; j < 4; j++) fprintf(f, ",%.3f", r.alvo.j[s][j]);
        fprintf(f, ",%.3f,%.3f,%d,%d\n", r.alvo.roda[0], r.alvo.roda[1], r.no_chao[0], r.no_chao[1]);
      }
    }
  };
  r.v_cmd = 99; anda(1);
  TESTE("desarmado ignora comando", r.modo == DESARMADO && r.alvo.roda[0] == 0);
  r.armar(); r.v_cmd = 0; anda(1);
  r.v_cmd = 40; anda(8);
  TESTE("anda para a frente na velocidade pedida", fabsf(r.velocidade() - 40) < .1f && fabsf(r.alvo.roda[0] * G_RODA - 40) < .5f);
  TESTE("nao troca de modo com a ponta no ar", !r.pedir_roda());
  r.v_cmd = -40; anda(8);
  r.v_cmd = 0; r.w_cmd = 0.16f; anda(8);
  TESTE("gira no lugar: rodas opostas", r.alvo.roda[0] < 0 && r.alvo.roda[1] > 0);
  r.v_cmd = 30; r.w_cmd = -0.1f; anda(8);
  r.v_cmd = r.w_cmd = 0; anda(5);
  TESTE("para com as duas pontas no chao", !r.em_passada() && r.no_chao[0] && r.no_chao[1]);
  TESTE("nunca levanta as duas pontas", !duas_no_ar);
  TESTE("aceita ir para o modo RODA parado", r.pedir_roda());
  // integra a roda na descida: contato tem de recuar o mesmo que a geometria manda
  float s0 = 0, q0 = r.alvo.j[0][QUADRIL], x0 = x_roda(q0) - G_XPE;
  while (r.modo == DESCENDO) { anda(dt); s0 += r.alvo.roda[0] * dt; }
  float q1 = r.alvo.j[0][QUADRIL], x1 = x_roda(q1) - Robo::X_LONGE;
  float esperado = (x1 - x0) / G_RODA + (q1 - q0) / GR;
  printf("       descida: roda girou %.3f rad, geometria pede %.3f\n", s0, esperado);
  TESTE("roda compensa o giro do quadril", fabsf(s0 - esperado) < .03f);
  anda(3);
  TESTE("chega ao modo RODA", r.modo == RODA);
  r.v_cmd = 220; anda(3); r.w_cmd = 1; anda(2);
  TESTE("modo RODA anda e vira", r.velocidade() > 219 && r.alvo.roda[1] > r.alvo.roda[0]);
  TESTE("roda fica abaixo de 80% do giro livre (120 rpm)", fabsf(r.alvo.roda[1]) < 0.8f * 12.57f);
  TESTE("nao levanta em movimento", !r.pedir_passo());
  r.v_cmd = r.w_cmd = 0; anda(2);
  TESTE("aceita voltar", r.pedir_passo());
  anda(6);
  TESTE("volta ao modo PASSO", r.modo == PASSO);
  TESTE("nenhum alvo fora do curso", curso && r.erros_ik == 0);
  printf("       ik recusada: %d; junta mais rapida: %.0f graus/s\n", r.erros_ik, vmax_junta);
  TESTE("junta ate 40% da velocidade do servo (500 graus/s)", vmax_junta < 200);
  float g, c, j;
  TESTE("ik recusa ponto impossivel", !ik(600, 72, -120, &g, &c, &j) && !ik(150, 60, -60, &g, &c, &j));
  bool usa = true;
  for (int s = 0; s < 2; s++) for (int k = 0; k < 4; k++) for (int e = 0; e < 2; e++) { float p = pulso(s, k, G_LIM[k][e], 0); usa &= p > 620 && p < 2380; }
  TESTE("curso inteiro cabe no servo com 10 graus de sobra para ajuste", usa);
  Bateria b; for (int i = 0; i < 100; i++) b.passo(11.4f, .02f);
  bool ok = b.estado == Bateria::OK; for (int i = 0; i < 25; i++) b.passo(9.5f, .02f);
  ok &= b.estado != Bateria::CORTE; for (int i = 0; i < 250; i++) b.passo(9.5f, .02f);
  TESTE("bateria: pico curto nao corta, queda longa corta", ok && b.estado == Bateria::CORTE);
  for (int i = 0; i < 400; i++) b.passo(10.2f, .02f);
  ok = b.estado == Bateria::CORTE; for (int i = 0; i < 400; i++) b.passo(12.3f, .02f);
  TESTE("bateria: corte so sai com bateria carregada", ok && b.estado == Bateria::OK);
  auto presa_em = [](float pedido, bool presa) {           // roda com o PI de verdade; devolve em quantos segundos desarma
    ControlePI c; Travada tv; float w = 0;
    for (int i = 0; i < 1000; i++) {
      float u = c.passo(pedido, w, .02f, 12.57f), uu[2] = {u, u}, al[2] = {pedido, pedido};
      if (!presa) w += ((u * 12.57f * .8f) - w) * .02f / .08f;
      float md[2] = {pedido, w};
      if (tv.passo(uu, al, md, .02f)) return (i + 1) * .02f;
    }
    return 99.f;
  };
  printf("       roda presa: desarma em %.1f s a 40 mm/s, %.1f s a 14 mm/s, %.1f s a 200 mm/s\n", presa_em(1, true), presa_em(.35f, true), presa_em(5, true));
  TESTE("roda travada: desarma em ate 3,1 s", presa_em(1, true) < 3.1f && presa_em(.35f, true) < 3.1f && presa_em(5, true) < 3.1f);
  TESTE("roda livre nunca desarma", presa_em(1, false) > 90 && presa_em(.35f, false) > 90 && presa_em(5, false) > 90);
  auto inicio_ = [](float v) { PulsoTeste q; return q.passo(v, 0, 0); };
  TESTE("teste de motor: entre 9,9 e 10,5 V nao liga o motor seguinte", inicio_(10.2f) == PulsoTeste::BATERIA && inicio_(10.6f) == PulsoTeste::SEGUE);
  PulsoTeste dur; int ticks = 0; dur.passo(12, 0, 0); do ticks++; while (dur.passo(12, ticks * 5, .02f) == PulsoTeste::SEGUE);
  printf("       pulso de teste: %.2f s\n", ticks * .02f);
  TESTE("teste de motor: pulso nao passa de 0,7 s", ticks * .02f <= .7f);
  auto pulso_ = [](float v0, float v1, long por_tick) {       // tensão cai de v0 para v1 no meio do pulso
    PulsoTeste q; PulsoTeste::Fim f_ = q.passo(v0, 0, 0); int k = 0;
    while (f_ == PulsoTeste::SEGUE) { k++; f_ = q.passo(k < 10 ? v0 : v1, k * por_tick, .02f); }
    return f_;
  };
  TESTE("teste de motor: normal, queda de tensao, bateria baixa antes, roda presa",
        pulso_(12, 11.5f, 5) == PulsoTeste::OK && pulso_(12, 9, 5) == PulsoTeste::BATERIA && pulso_(9, 9, 5) == PulsoTeste::BATERIA && pulso_(12, 12, 0) == PulsoTeste::PRESA);
  ControlePI p; float w = 0; for (int i = 0; i < 300; i++) { float u = p.passo(1.0f, w, .02f, 12.57f); w += ((u * 12.57f * .8f) - w) * .02f / .08f; }
  printf("       PI: pediu 1,00 rad/s, ficou em %.3f\n", w);
  TESTE("PI segura 1 rad/s com motor 20% mais fraco", fabsf(w - 1) < .05f);
  if (f) fclose(f);
  printf(falhas ? "HA %d FALHAS\n" : "TUDO PASSOU\n", falhas);
  return falhas != 0;
}
