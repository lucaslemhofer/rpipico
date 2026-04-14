#Codigo prveniente de la datasheet de Raspberry Pi Pico W
#https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008257-DS-1-connecting-to-the-internet-with-pico-w.pdf?disposition=inline

import network
import ubinascii
 
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
ID_DEVICE = ubinascii.hexlify(network.WLAN().config('mac'),':').decode()
