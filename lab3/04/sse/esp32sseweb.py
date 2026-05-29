from flask import Flask, render_template, Response
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import json
import time

# ESP32 보드의 IP 주소
deviceIp = "10.250.134.245"
portnum = "80"

base_url = "http://" + deviceIp + ":" + portnum
led_url = base_url + "/led"
events_url = base_url + "/events"

app = Flask(__name__, template_folder=".")


@app.route('/led', methods=['POST'])
def controlled():
    try:
        u = urlopen(led_url)
        data = u.read()
        return data
    except HTTPError as e:
        print("HTTP error: %d" % e.code)
        return "HTTP error", 500
    except URLError as e:
        print("Network error: %s" % e.reason)
        return "Network error", 500


def getevents():
    try:
        u = urlopen(events_url)
        msg = json.loads(u.read().decode("utf-8"))
    except HTTPError as e:
        print("HTTP error: %d" % e.code)
        return ""
    except URLError as e:
        print("Network error: %s" % e.reason)
        return ""

    data = ""

    for key, value in msg.items():
        data += "event: {0}\n".format(key)
        data += "data: {0}\n\n".format(json.dumps({"data": value}))

    return data


@app.route('/events')
def stream():
    def eventStream():
        while True:
            time.sleep(5)
            yield getevents()

    return Response(eventStream(), mimetype="text/event-stream")


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/ssechart')
def ssechart():
    return render_template("ssechart.html")


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080, threaded=True)