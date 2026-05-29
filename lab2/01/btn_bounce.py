from gpiozero import Button
import time

count = 0

def handler(channel):
    global count
    count = count + 1
    print(count)

button = Button(24, bounce_time=0.5)
button.when_pressed = handler

while True:
    time.sleep(1)