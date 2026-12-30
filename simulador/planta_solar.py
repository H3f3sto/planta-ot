"""Simulador de una planta solar de 100 kW que publica telemetria por MQTT."""
import json
import math
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# --- Ajustes ---
BROKER = "localhost"                      # donde esta el broker MQTT
PORT = 1883                               # puerto de Mosquitto
TOPIC = "planta/solar/inversor1/telemetria"  # "direccion" donde se publica
P_NOMINAL_KW = 100.0                      # potencia maxima de la planta
DIA_SIMULADO_S = 120                      # un dia de 24 h dura 2 minutos reales


def luz_solar(hora):
    """Devuelve de 0 a 1 cuanto sol hay: 0 de noche, curva de campana de dia."""
    if 6 <= hora <= 18:
        return math.sin(math.pi * (hora - 6) / 12)
    return 0.0


def main():
    # Conexion al broker (en paho 2.x hay que indicar la version de la API)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(BROKER, PORT)
    client.loop_start()  # gestiona la comunicacion en segundo plano

    nubes = 0.0  # 0 = despejado, 0.8 = muy nublado
    inicio = time.time()
    print(f"Publicando en {TOPIC}. Ctrl+C para parar.")

    while True:
        # 1. Hora simulada: segundos reales transcurridos -> hora de 0 a 24
        t = time.time() - inicio
        hora = 24 * (t % DIA_SIMULADO_S) / DIA_SIMULADO_S
        sol = luz_solar(hora)

        # 2. Nubes: cambian poco a poco, siempre entre 0 y 0.8
        nubes = min(0.8, max(0.0, nubes + random.uniform(-0.05, 0.05)))

        # 3. Luz y temperaturas
        irradiancia = 1000 * sol * (1 - nubes)       # W/m2
        t_ambiente = 15 + 10 * sol                   # grados C
        t_modulo = t_ambiente + 25 * irradiancia / 1000

        # 4. Potencia: depende de la luz y pierde 0.4 % por cada grado sobre 25
        potencia = P_NOMINAL_KW * (irradiancia / 1000) * (1 - 0.004 * (t_modulo - 25))
        if potencia > 0:
            potencia += random.gauss(0, 0.3)         # pequeno ruido de medida
        potencia = max(0.0, potencia)

        # 5. Mensaje con hora real (UTC) y publicacion
        mensaje = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "hora_simulada": round(hora, 2),
            "irradiancia_wm2": round(irradiancia, 1),
            "temp_modulo_c": round(t_modulo, 1),
            "potencia_kw": round(potencia, 2),
        }
        client.publish(TOPIC, json.dumps(mensaje))
        print(mensaje)
        time.sleep(1)


if __name__ == "__main__":
    main()
