import sys
import time
import pygatt

DEVICE_MAC = "20:6E:F1:B8:4E:71"

RX_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"

adapter = pygatt.GATTToolBackend()

try:
    adapter.start()
    print("Connecting to", DEVICE_MAC)

    device = adapter.connect(DEVICE_MAC)
    print("Connected!")

    while True:
        cmd = input("LED 제어 입력 (0=ON, 1=OFF): ")

        if cmd not in ["0", "1"]:
            print("0 또는 1만 입력하세요.")
            continue

        device.char_write(RX_UUID, cmd.encode())
        print("Sent:", cmd)
        time.sleep(0.5)

finally:
    adapter.stop()
    print("Disconnected")