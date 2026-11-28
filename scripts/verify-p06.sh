#!/usr/bin/env bash
# ============================================================================
#  verify-p06.sh  -  Verificacion reproducible de P06 (Web 4.0: fuente IoT simulada, MQTT, dashboard)
#
#  Lo invoca  ./scripts/verify-module.sh P06
#  Envoltorio de scripts/verify-m04.sh con MODULO=P06: a los pasos de P05 agrega la migracion sql/05,
#  el broker Mosquitto (docker compose --profile iot), el simulador por MQTT con corte brusco (ultima
#  voluntad), la captura de los mensajes reales del broker, los casos de telemetria de pruebas_api.py y
#  el dashboard en el recorrido de navegador. Evidencia en docs/p06/evidencia/{txt,img}.
#  La guia de la EE llama M05 al modulo que agrupa P06 y P07; en este repositorio M05 ya era la etiqueta
#  de la verificacion de P05, por eso aqui se usan P06 y P07.
# ============================================================================
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODULO=P06 EVID="$ROOT/docs/p06/evidencia/txt" IMG="$ROOT/docs/p06/evidencia/img" exec bash "$ROOT/scripts/verify-m04.sh"
