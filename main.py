# (C) Copyright Peter Hinch 2017-2019.
# Released under the MIT licence.

# This demo publishes to topic "result" and also subscribes to that topic.
# This demonstrates bidirectional TLS communication.
# You can also run the following on a PC to verify:
# mosquitto_sub -h test.mosquitto.org -t result
# To get mosquitto_sub to use a secure connection use this, offered by @gmrza:
# mosquitto_sub -h <my local mosquitto server> -t result -u <username> -P <password> -p 8883

# Public brokers https://github.com/mqtt/mqtt.github.io/wiki/public_brokers

# red LED: ON == WiFi fail
# green LED heartbeat: demonstrates scheduler is running.

#Importacion de librerias y herramientas
from mqtt_as import MQTTClient  #Importa el cliente para hablar con el idioma MQTT
from mqtt_local import config   #Carga los datos de WIFI y servidor
import uasyncio as asyncio      #Multitarea asincrona
import dht, machine             #Herramientas para el sensor y los pines fisicos
import ujson 
from mac import ID_DEVICE
#import btree

print(ID_DEVICE)

#Toma del sensor
d = dht.DHT22(machine.Pin(15))  #DHT22 conectado en el pin 15 del RB Pi

#El receptor de mensajes 
async def messages(client):
    async for topic, msg, retained in client.queue:
        print('Topic = {} -> Valor = {}'.format(topic.decode(), msg.decode()))
#Esta funcion se queda esperando a que llegue algun mensaje en al cola
#Es el encargado de la comunicacion entrante

#Gestor de conexion
async def up(client):  # Respond to connectivity being (re)established
    while True:
        await client.up.wait()  # Wait on an Event
        client.up.clear()
        print("Conectado con exito")
        await client.subscribe(f"{ID_DEVICE}/comandos", 1)  # renew subscriptions
#Solo se activa cuando client.up cambia, se encarga del renovar las suscripciones

#Lectura y envio
async def sensor(client):
    while True:
        try:
            d.measure()
            datos = {
                "temperatura": d.temperature(),
                "humedad": d.humidity(),
                "setpoint": 24.0,   # se establece 24 grados por defecto
                "periodo": 20       # se establece 20 segundos por defecto
                "modo": "auto"        
            }
            
            envio_datos = ujson.dumps(datos)
            await client.publish(ID_DEVICE, envio_datos, qos=1)

        except OSError:
            print("Error: No se pudo leer el sensor.")
        
        await asyncio.sleep(20) 
#Encargado de recolectar los datos.
#Cada 20 s envia los datos sensados por el DHT22, enviandolos al servidor

async def main(client):
    await client.connect()  #Se conecta al servidor
    await asyncio.sleep(2)  # Give broker time

    # Lanzamos todas las tareas al mismo tiempo
    asyncio.create_task(messages(client))
    asyncio.create_task(up(client))  
    print("Sistema iniciado. Monitoreando sensor")
    await sensor(client)

"""async def main(client):
    await client.connect()  #Se conecta al servidor
    n = 0
    await asyncio.sleep(2)  # Give broker time
    while True:
        try:
            d.measure()     #Toma la lectura del sensor
            try:
                temperatura=d.temperature()
                #Envia la temperatura al servidor 
                await client.publish('mac/temperatura', '{}'.format(temperatura), qos = 1)
            except OSError as e:
                print("sin sensor temperatura")
            try:
                humedad=d.humidity()
                await client.publish('mac/humedad', '{}'.format(humedad), qos = 1)
            except OSError as e:
                print("sin sensor humedad")
        except OSError as e:
            print("sin sensor")
        await asyncio.sleep(20)  # Broker is slow, duerme 20 segundos antes de volver a medir"""

#Configuracion
config['queue_len'] = 10    #Tamaño del buzon de mensajes
config['ssl'] = True

# Set up client/arranque del sistema
MQTTClient.DEBUG = True  # Optional
client = MQTTClient(config)
try:
    asyncio.run(main(client))
finally:
    client.close()
    asyncio.new_event_loop()
