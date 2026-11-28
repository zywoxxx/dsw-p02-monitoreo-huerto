# Fuente IoT simulada del PR09 en su propio contenedor (perfil "iot" de docker-compose).
# Se construye desde la raiz del repositorio: docker build -f docker/simulador/Dockerfile -t huerto-simulador .
FROM python:3.12-alpine
RUN pip install --no-cache-dir paho-mqtt==2.1.0 && adduser -D -H simulador
WORKDIR /app
COPY scripts/simulador_iot.py .
USER simulador
ENTRYPOINT ["python", "-u", "simulador_iot.py"]
