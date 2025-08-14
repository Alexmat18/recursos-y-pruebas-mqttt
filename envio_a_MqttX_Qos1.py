# main.py - VERSIÓN LOCAL, SIN PANTALLA OLED

import machine
import network
import time
import _thread
import ubinascii
from umqtt.robust import MQTTClient  # usar robust para QoS 1
  # usar robust para QoS 1
from micropyGPS import MicropyGPS

# --- CONFIGURACIÓN GENERAL ---
WIFI_SSID = "TECZION"
WIFI_PASS = "T3221on*.@/"

# --- CONFIGURACIÓN MQTT LOCAL ---
# ¡IMPORTANTE! Reemplaza esto con la dirección IP de tu computadora.
MQTT_BROKER = "broker.hivemq.com" 
MQTT_TOPIC = "saf/alertas"
mac = ubinascii.hexlify(network.WLAN(network.STA_IF).config('mac')).decode()
MQTT_CLIENT_ID = f"nodo-saf-{mac}"
print(f"ID de Cliente MQTT: {MQTT_CLIENT_ID}")

# --- CONFIGURACIÓN DE SENSORES ---
pin_humo = machine.ADC(machine.Pin(1))
pin_humo.atten(machine.ADC.ATTN_11DB)
UMBRAL_HUMO = 800

pin_sonido = machine.ADC(machine.Pin(2))
pin_sonido.atten(machine.ADC.ATTN_11DB)
UMBRAL_SONIDO = 2000

uart_gps = machine.UART(2, baudrate=9600, tx=6, rx=5)
mi_gps = MicropyGPS(location_formatting='dd')
gps_lat = 0.0
gps_lon = 0.0

# --- TAREA EN SEGUNDO PLANO PARA EL GPS ---
def tarea_gps():
    global gps_lat, gps_lon
    while True:
        if uart_gps.any():
            for char in uart_gps.read():
                mi_gps.update(chr(char))
        gps_lat = mi_gps.latitude[0]
        gps_lon = mi_gps.longitude[0]
        time.sleep_ms(500)

_thread.start_new_thread(tarea_gps, ())

# --- FUNCIÓN DE CONEXIÓN WI-FI ---
def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print(f"Conectando a Wi-Fi: {WIFI_SSID}...")
        wlan.connect(WIFI_SSID, WIFI_PASS)
        timeout = 15
        while not wlan.isconnected() and timeout > 0:
            time.sleep(1); timeout -= 1
    
    if wlan.isconnected():
        print("Conexión Wi-Fi exitosa.")
        return wlan
    else:
        print("Error: No se pudo conectar a Wi-Fi.")
        return None

# --- FUNCIÓN PARA ENVIAR ALERTA ---
from umqtt.robust import MQTTClient  # usar robust para QoS 1

def enviar_alerta(tipo_alerta, valor):
    print(f"\n--- ALERTA: {tipo_alerta}! Intentando enviar a MQTT (QoS 1)... ---")
    wlan = conectar_wifi()
    if wlan:
        try:
            mensaje = f"ALERTA: {tipo_alerta}! Valor: {valor}. Ubicacion: {gps_lat}, {gps_lon}"
            cliente = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER)
            cliente.connect()
            cliente.publish(MQTT_TOPIC.encode(), mensaje.encode(), qos=1)
            cliente.disconnect()
            print(">>> Mensaje enviado con QoS 1 con éxito.")
        except Exception as e:
            print(f"Error al enviar a MQTT: {e}")
        finally:
            wlan.disconnect()
            wlan.active(False)

# --- BUCLE PRINCIPAL ---
print("Sistema de Vigilancia Local Iniciado.")
while True:
    valor_humo = pin_humo.read()
    valor_sonido = pin_sonido.read()
    print(f"Humo: {valor_humo}, Sonido: {valor_sonido}, GPS: {gps_lat:.4f}, {gps_lon:.4f}")

    if valor_humo > UMBRAL_HUMO:
        enviar_alerta("HUMO", valor_humo)
        time.sleep(30)
    
    if valor_sonido > UMBRAL_SONIDO:
        enviar_alerta("SONIDO FUERTE", valor_sonido)
        time.sleep(30)
    
    time.sleep(2)