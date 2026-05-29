from gpiozero import Button
import time

button = Button(24)

count = 0
while True:
    if button.is_pressed == False:
        count = count + 1
        print(count)
    time.sleep(0.1)