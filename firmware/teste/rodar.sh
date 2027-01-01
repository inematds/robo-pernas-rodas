#!/usr/bin/env bash
# Compila e roda os testes do núcleo no PC; grava a trajetória em firmware/build/trajetoria.csv
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
g++ -std=c++17 -O1 -Wall -Wextra -o build/teste teste/teste.cpp
./build/teste --csv build/trajetoria.csv
