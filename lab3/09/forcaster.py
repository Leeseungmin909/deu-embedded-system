#!/usr/bin/python

from pushbullet import PushBullet
from pushbullet import Listener
import RPi.GPIO as GPIO
import time

api_key = "o.Ug9nDzAAqWfs7WkKH1GUm8Pf44gPRab2"

HTTP_PROXY_HOST = None
HTTP_PROXY_PORT = None

redPin = 18
yellowPin = 23
greenPin = 24


def init_leds():
    GPIO.setwarnings(False)
    GPIO.cleanup()
    GPIO.setmode(GPIO.BCM)

    GPIO.setup(redPin, GPIO.OUT)
    GPIO.setup(yellowPin, GPIO.OUT)
    GPIO.setup(greenPin, GPIO.OUT)

    GPIO.output(redPin, GPIO.LOW)
    GPIO.output(yellowPin, GPIO.LOW)
    GPIO.output(greenPin, GPIO.LOW)


def leds_off():
    GPIO.output(redPin, False)
    GPIO.output(yellowPin, False)
    GPIO.output(greenPin, False)


def on_push(data):
    print("Push received:", data)

    try:
        pushes = pb.get_pushes()
        latest = pushes[0]
    except Exception as e:
        print("get_pushes error:", e)
        return

    title = latest.get("title") or ""
    body = latest.get("body") or ""

    print("title:", title)
    print("body:", body)

    text = (title + " " + body).lower()

    leds_off()

    if "sunny" in text or "clear" in text:
        GPIO.output(greenPin, GPIO.HIGH)

    elif "cloud" in text:
        GPIO.output(yellowPin, GPIO.HIGH)

    elif "rain" in text or "shower" in text or "snow" in text:
        GPIO.output(redPin, GPIO.HIGH)

    else:
        print("No weather keyword found")


if __name__ == "__main__":
    pb = PushBullet(api_key)

    s = Listener(
        account=pb,
        on_push=on_push,
        http_proxy_host=HTTP_PROXY_HOST,
        http_proxy_port=HTTP_PROXY_PORT
    )

    init_leds()

    try:
        s.run_forever()

    except KeyboardInterrupt:
        s.close()
        leds_off()
