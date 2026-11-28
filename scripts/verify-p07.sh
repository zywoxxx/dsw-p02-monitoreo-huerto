#!/usr/bin/env bash
# ============================================================================
#  verify-p07.sh  -  Verificacion reproducible de P07 (seguridad basica, pruebas y despliegue)
#
#  Lo invoca  ./scripts/verify-module.sh P07
#  Envoltorio de scripts/verify-m04.sh con MODULO=P07: todos los pasos de P06 (compilacion y pruebas del
#  backend y del cliente, contrato, migraciones, broker, simulador, 84+ casos del contrato, recorrido en
#  navegador) mas la lista de comprobacion de seguridad (scripts/revisar_seguridad.sh) contra el
#  repositorio y contra la API en marcha. Evidencia en docs/p07/evidencia/{txt,img}.
# ============================================================================
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODULO=P07 EVID="$ROOT/docs/p07/evidencia/txt" IMG="$ROOT/docs/p07/evidencia/img" exec bash "$ROOT/scripts/verify-m04.sh"
