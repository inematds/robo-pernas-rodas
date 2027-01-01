// Pinos e ajustes da SUA montagem. O resto do programa não precisa mudar.
#pragma once
// ESP32 DevKit (ESP32-WROOM-32, 30 ou 38 pinos)
#define PIN_SDA 21
#define PIN_SCL 22
#define PIN_OE 4          // PCA9685 OE: ALTO = servos sem sinal
#define PIN_STBY 13       // TB6612 STBY: BAIXO = motores soltos
#define PIN_PWMA 25       // motor ESQUERDO
#define PIN_AIN1 26
#define PIN_AIN2 27
#define PIN_PWMB 33       // motor DIREITO
#define PIN_BIN1 32
#define PIN_BIN2 14
#define PIN_ENC_EA 34     // encoder esquerdo, pelo divisor 10k/20k (5 V -> 3,3 V)
#define PIN_ENC_EB 35
#define PIN_ENC_DA 18     // encoder direito, pelo divisor 10k/20k
#define PIN_ENC_DB 19
#define PIN_VBAT 36       // divisor 100k/22k no fio da bateria

#define VBAT_FATOR ((100.0f + 22.0f) / 22.0f)
#define CONTAGENS_POR_VOLTA (24.0f * 46.85f)   // só o canal A, subida e descida: 24 por volta do motor x redução 46,85:1
#define MOTOR_RAD_S_MAX 12.57f                 // 120 rpm sem carga a 12 V

// Canal do PCA9685 de cada junta: giro, coxa, joelho, quadril
static const int CANAL[2][4] = {{0, 1, 2, 3}, {4, 5, 6, 7}};
// Se um motor ou encoder girar ao contrário, troque o sinal aqui (ou inverta os dois fios do motor)
static const int SINAL_MOTOR[2] = {+1, -1};
static const int SINAL_ENC[2] = {+1, -1};

// Rede do próprio robô. TROQUE a senha antes de ligar (8 letras ou mais).
#define WIFI_NOME "robo-pernas-rodas"
#define WIFI_SENHA "troque-esta-senha"
#define PARADA_SEM_COMANDO_MS 600              // perdeu o controle remoto: para sozinho
