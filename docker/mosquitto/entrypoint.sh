#!/bin/sh
# Genera el archivo de contrasenas de Mosquitto a partir de las variables de entorno y arranca el broker.
# Asi el repositorio no guarda ni la contrasena ni su hash; cada despliegue la fija en docker/.env.
set -e
: "${MQTT_USER:?Define MQTT_USER en docker/.env}"
: "${MQTT_PASSWORD:?Define MQTT_PASSWORD en docker/.env}"
mosquitto_passwd -c -b /mosquitto/config/passwd "$MQTT_USER" "$MQTT_PASSWORD"
chmod 600 /mosquitto/config/passwd
chown mosquitto:mosquitto /mosquitto/config/passwd
exec mosquitto -c /mosquitto/config/mosquitto.conf
