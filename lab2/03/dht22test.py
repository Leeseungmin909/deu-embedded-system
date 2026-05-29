import time
import board
import adafruit_dht

# Initial the dht device, with data pin connected to:
dht = adafruit_dht.DHT22(board.D18)

while True:
    try:
        temperature = dht.temperature
        humidity = dht.humidity

        print(
            'Temp={0:0.1f}*C Humidity={1:0.1f}%'.format(
                temperature,
                humidity
            )
        )

    except RuntimeError as error:
        print(error.args[0])
        time.sleep(2.0)
        continue

    except Exception as error:
        dht.exit()
        raise error

    time.sleep(2.0)