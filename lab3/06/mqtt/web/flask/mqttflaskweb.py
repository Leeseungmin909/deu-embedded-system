# -*- coding: utf-8 -*-

from gevent import monkey
monkey.patch_all()

import gevent
from gevent.pywsgi import WSGIServer
from gevent.queue import Queue

from flask import Flask, request, Response, render_template
import paho.mqtt.client as mqtt
import threading
import time
import json

# MQTT 브로커 주소: Mosquitto가 같은 라즈베리파이에서 실행 중이므로 localhost 사용
mqtt_host = "127.0.0.1"
mqtt_port = 1883

# Flask 웹 서버 주소/포트
web_host = "0.0.0.0"
web_port = 8008

subscriptions = []

app = Flask(__name__)


class MqttConnector(threading.Thread):
    def __init__(self, host, port):
        threading.Thread.__init__(self)

        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

        self.host = host
        self.port = port
        self.running = True

        self.client.connect(self.host, self.port, 10)

    def run(self):
        try:
            while self.running:
                self.client.loop_forever()
        except (KeyboardInterrupt, SystemExit):
            print("\nKilling Thread...")
            self.running = False
        except StopIteration:
            self.client = None

    def on_connect(self, client, userdata, flags, rc):
        print("Connected with result code " + str(rc))

        # ESP32가 발행하는 온습도 데이터 토픽 구독
        client.subscribe("events")
        print("Subscribed to events topic")

    def on_message(self, client, userdata, msg):
        print(msg.topic + " " + msg.payload.decode("utf-8"))

        def notify():
            try:
                payload_text = msg.payload.decode("utf-8")
                pl = json.loads(payload_text)
                pl["published_at"] = time.time() * 1000

                for sub in subscriptions[:]:
                    sub.put(json.dumps(pl))

            except Exception as e:
                print("MQTT message parse error:", e)

        gevent.spawn(notify)

    def publish(self, topic, msg):
        self.client.publish(topic, msg)


class ServerSentEvent(object):
    def __init__(self, data):
        self.data = data
        self.event = None
        self.id = None

    def encode(self):
        if not self.data:
            return ""

        lines = []
        lines.append("data: %s" % self.data)

        if self.event:
            lines.append("event: %s" % self.event)

        if self.id:
            lines.append("id: %s" % self.id)

        return "%s\n\n" % "\n".join(lines)


@app.route("/led", methods=["POST"])
def controlled():
    # 웹에서 받은 ON/OFF 값을 MQTT led 토픽으로 발행
    l = request.get_data().decode("utf-8")

    print("LED control:", l)
    mqc.publish("led", l)

    return "OK"


@app.route("/events")
def getevents():
    def gen():
        q = Queue()
        subscriptions.append(q)

        try:
            while True:
                result = q.get()
                ev = ServerSentEvent(str(result))
                yield ev.encode()

        except GeneratorExit:
            subscriptions.remove(q)

    return Response(gen(), mimetype="text/event-stream")


@app.route("/ssechart")
def ssechart():
    return render_template("ssechart.html", host=web_host, port=web_port)


@app.route("/")
def index():
    return render_template("index.html", root=".")


if __name__ == "__main__":
    mqc = MqttConnector(mqtt_host, mqtt_port)
    mqc.daemon = True
    mqc.start()

    print("MQTT Flask Web Server Start")
    print("Web URL: http://10.250.134.102:%d" % web_port)

    http_server = WSGIServer((web_host, web_port), app)
    http_server.serve_forever()