#include <PubSubClient.h>
#include <WiFi.h>
#include <WiFiClient.h>
#include <string.h>
#include <DHT.h>

unsigned long requestID = 1;
unsigned long next_heartbeat = 0;
unsigned long sample_time = 10000;

#define DHT_SENSOR 4
#define DHT_TYPE DHT22
DHT dht(DHT_SENSOR, DHT_TYPE);

// Wemos Lolin S3 내장 LED
const int led_pin = 87;

// 라즈베리파이 MQTT 브로커 IP
#define MQTT_SERVER "10.250.134.102"

WiFiClient wifiClient;

void callback(char* topic, byte* payload, unsigned int length);

PubSubClient mqttClient(MQTT_SERVER, 1883, callback, wifiClient);

const char loopPacket1[] PROGMEM = "{ \"temperature\":";
const char loopPacket2[] PROGMEM = ", \"humidity\":";
const char loopPacket3[] PROGMEM = " }";

const char* ssid = "Leeseungmin";
const char* password = "13131313";

char packetBuffer[64];

void mqttConnect() {
  Serial.println(F("Connecting to MQTT Broker..."));

  if (mqttClient.connect("esp32client")) {
    Serial.println(F("Connected to MQTT"));

    // LED 제어 명령을 받을 토픽 구독
    mqttClient.subscribe("led");
    Serial.println(F("Subscribed to led topic"));
  } 
  else {
    Serial.println(F("Failed connecting to MQTT"));
  }
}

void ensureConnected() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.print("Connecting to ");
    Serial.println(ssid);

    WiFi.begin(ssid, password);

    while (WiFi.status() != WL_CONNECTED) {
      delay(500);
      Serial.print(".");
    }

    Serial.println();
    Serial.println("WiFi connected");
    Serial.print("ESP32 IP: ");
    Serial.println(WiFi.localIP());
  }

  if (!mqttClient.connected()) {
    mqttConnect();
  }
}

// MQTT 메시지 수신 콜백 함수
void callback(char* topic, byte* payload, unsigned int length) {
  char message_buff[length + 1];

  Serial.print(F("topic: "));
  Serial.println(topic);

  for (int i = 0; i < length; i++) {
    message_buff[i] = payload[i];
  }
  message_buff[length] = '\0';

  String value = String(message_buff);

  Serial.print(F("payload: "));
  Serial.println(value);

  if (value == "ON") {
    digitalWrite(led_pin, HIGH);
    Serial.println("LED ON");
  }
  else if (value == "OFF") {
    digitalWrite(led_pin, LOW);
    Serial.println("LED OFF");
  }
}

void setup() {
  Serial.begin(115200);
  Serial.println("\nStarting...");

  Serial.println("Initializing DHT sensor.");
  dht.begin();

  pinMode(led_pin, OUTPUT);
  digitalWrite(led_pin, LOW);

  next_heartbeat = millis() + sample_time;
}

void loop() {
  ensureConnected();
  mqttClient.loop();

  unsigned long now = millis();

  if (now < next_heartbeat) {
    return;
  }

  next_heartbeat = millis() + sample_time;

  readSensor();

  // 온습도 데이터를 events 토픽으로 발행
  mqttClient.publish("events", packetBuffer);

  requestID = requestID + 1;
}

// DHT22 센서 읽기
void readSensor() {
  float humidity;
  float temperature;
  char buffer[24];

  humidity = dht.readHumidity();
  temperature = dht.readTemperature();

  strcpy(packetBuffer, loopPacket1);

  if (!isnan(temperature)) {
    strcat(packetBuffer, dtostrf((double)temperature, 4, 2, buffer));
  } 
  else {
    strcat(packetBuffer, dtostrf(0.0, 4, 2, buffer));
  }

  strcat(packetBuffer, loopPacket2);

  if (!isnan(humidity)) {
    strcat(packetBuffer, dtostrf((double)humidity, 4, 2, buffer));
  } 
  else {
    strcat(packetBuffer, dtostrf(0.0, 4, 2, buffer));
  }

  strcat(packetBuffer, loopPacket3);

  int n = strlen(packetBuffer);

  Serial.print("writing ");
  Serial.print(n);
  Serial.println(" octets");

  Serial.println(packetBuffer);
}