# No necesitas 'paho', así que eliminamos esa línea.
# Ya tenemos 'umqtt.simple' que es la librería correcta para MicroPython.
from umqtt.simple import MQTTClient
import network
import time

# --- CONFIGURACIÓN ---
# Reemplaza con los datos de tu red Wi-Fi
WIFI_SSID = "García Alvarado "
WIFI_PASS = "233115555"

# Configuración del servidor MQTT
# Usamos un broker público en internet, no "localhost".
broker = "broker.hivemq.com"
port = 1883
topic = "Heltec1/prueba2"
# Cada dispositivo debe tener un ID único para conectarse
client_id = f"heltec_nodo_1_{time.time()}" # Un ejemplo para crear un ID único

# --- Conexión a Wi-Fi (Falta esta parte en tu código) ---
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
if not wlan.isconnected():
    print(f"Conectando a {WIFI_SSID}...")
    wlan.connect(WIFI_SSID, WIFI_PASS)
    while not wlan.isconnected():
        time.sleep(1)
print("Conectado a Wi-Fi:", wlan.ifconfig())


# --- Lógica MQTT ---
try:
    # Usamos MQTTClient de la librería umqtt.simple
    cliente = MQTTClient(client_id, broker, port)
    cliente.connect()
    print(f"Conectado a MQTT Broker: {broker}")
    
    mensaje = "Prueba desde mi ESP32!"
    cliente.publish(topic.encode(), mensaje.encode())
    print(f"Mensaje '{mensaje}' publicado en el tema '{topic}'")
    
    cliente.disconnect()
    
except Exception as e:
    print(f"Error de MQTT: {e}")