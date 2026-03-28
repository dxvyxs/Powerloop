#include <WiFi.h>
#include <WebServer.h>

const char* ssid = "--";
const char* password = "--";

const int relayPin = 4;  // D4

WebServer server(80);

void handleRelay() {
  if (server.hasArg("state")) {
    String state = server.arg("state");

    if (state == "ON") {
      digitalWrite(relayPin, HIGH);   // LOW = ON
      server.send(200, "text/plain", "Relay ON");
    } 
    else if (state == "OFF") {
      digitalWrite(relayPin, LOW);  // HIGH = OFF
      server.send(200, "text/plain", "Relay OFF");
    } 
    else {
      server.send(400, "text/plain", "Invalid state");
    }
  } else {
    server.send(400, "text/plain", "Missing state");
  }
}

void setup() {
  Serial.begin(115200);

  pinMode(relayPin, OUTPUT);
  digitalWrite(relayPin, HIGH);  // Start OFF

  WiFi.begin(ssid, password);
  Serial.print("Connecting");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nConnected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  server.on("/relay", handleRelay);
  server.begin();
}

void loop() {
  server.handleClient();
}