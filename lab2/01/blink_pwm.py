from gpiozero import PWMLED
from time import sleep

led = PWMLED(18)

while True:
    for i in range(0, 101):
        led.value = i / 100
        sleep(0.05)

    for i in range(100, -1, -1):
        led.value = i / 100
        sleep(0.05)