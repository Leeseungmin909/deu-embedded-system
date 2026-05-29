import sys
import board
import adafruit_dht

from PySide2.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PySide2.QtCore import QTimer


dht = adafruit_dht.DHT22(board.D18)


class DHTWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("DHT22 온습도 측정")
        self.resize(300, 100)

        self.temp_label = QLabel("온도: 측정 중...")
        self.humi_label = QLabel("습도: 측정 중...")

        layout = QVBoxLayout()
        layout.addWidget(self.temp_label)
        layout.addWidget(self.humi_label)

        self.setLayout(layout)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_sensor)
        self.timer.start(2000)

    def update_sensor(self):
        try:
            temperature = dht.temperature
            humidity = dht.humidity

            if temperature is not None and humidity is not None:
                self.temp_label.setText("온도: {0:0.1f} °C".format(temperature))
                self.humi_label.setText("습도: {0:0.1f} %".format(humidity))

        except RuntimeError as error:
            print(error.args[0])

        except Exception as error:
            print(error)

    def closeEvent(self, event):
        self.timer.stop()
        dht.exit()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = DHTWindow()
    window.show()

    sys.exit(app.exec_())