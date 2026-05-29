import time
import board
import adafruit_dht
from RPLCD.i2c import CharLCD

dht = adafruit_dht.DHT22(board.D18)

lcd = CharLCD(
    i2c_expander='PCF8574',
    address=0x27,
    port=1,
    cols=16,
    rows=2
)

while True:
    try:
        temperature = dht.temperature
        humidity = dht.humidity

        lcd.clear()

        lcd.cursor_pos = (0, 0)
        lcd.write_string("Temp: %.1f C" % temperature)

        lcd.cursor_pos = (1, 0)
        lcd.write_string("Humi: %.1f %%" % humidity)

        print("Temp: %.1f C, Humi: %.1f %%" % (temperature, humidity))

    except RuntimeError:
        print("Read Error")

    time.sleep(2)