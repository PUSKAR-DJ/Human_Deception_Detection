#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include "MAX30105.h"
#include "heartRate.h"  // Provides checkForBeat()

MAX30105 particleSensor;

// --- WiFi and Server Configuration ---
const char* ssid = "<ssid>";                                       // Your WiFi SSID
const char* password = "<password>";                            // Your WiFi Password
const char* serverName = "http://<ipconfigIP>:5000/api/pulse";  // New dedicated BPM endpoint
// -------------------------------------

// --- BPM Calculation Globals ---
const byte RATE_SIZE = 4;  // Averaging window size
byte rates[RATE_SIZE];     // Array of heart rates
byte rateSpot = 0;
long lastBeat = 0;  // Time at which the last beat occurred

float beatsPerMinute;
int beatAvg;  // The final, stable BPM to send
// -------------------------------

void setup() {
  Serial.begin(115200);

  // --- WiFi Connection ---
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ WiFi Connected!");
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
  // -------------------------

  // --- Sensor Initialization (Includes Heat Fix) ---
  if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
    Serial.println("❌ MAX30105 not found. Check wiring/power.");
    while (1)
      ;
  }
  Serial.println("Place finger on sensor with steady pressure.");
  /*
  // Configure sensor with settings optimal for low heat and accurate detection
  particleSensor.setup();
  // 🔥 HEAT FIX: 0x10 provides a usable signal while minimizing heat.
  particleSensor.setPulseAmplitudeRed(0x10); 
  particleSensor.setPulseAmplitudeIR(0x10);
  particleSensor.setPulseAmplitudeGreen(0);
  
  // Set sample rate to 100 Hz for better battery/heat management
  particleSensor.setSampleRate(100); 
*/
  particleSensor.setup();                     //Configure sensor with default settings
  particleSensor.setPulseAmplitudeRed(0x0A);  //Turn Red LED to low to indicate sensor is running
  particleSensor.setPulseAmplitudeGreen(0);   //Turn off Green LED
}

void loop() {
  long irValue = particleSensor.getIR();

  if (checkForBeat(irValue) == true) {
    // 1. Calculate Instantaneous BPM
    long delta = millis() - lastBeat;
    lastBeat = millis();
    beatsPerMinute = 60 / (delta / 1000.0);

    if (beatsPerMinute < 255 && beatsPerMinute > 20) {
      // 2. Average BPM over RATE_SIZE
      rates[rateSpot++] = (byte)beatsPerMinute;
      rateSpot %= RATE_SIZE;

      beatAvg = 0;
      for (byte x = 0; x < RATE_SIZE; x++)
        beatAvg += rates[x];
      beatAvg /= RATE_SIZE;

      // 3. Send Averaged BPM to Server
      if (WiFi.status() == WL_CONNECTED) {
        HTTPClient http;
        http.begin(serverName);
        http.addHeader("Content-Type", "application/json");

        String json;

        // if finger not detected → send bpm = 0
        if (irValue < 50000) {
          json = "{\"bpm\": 0}";
          Serial.println("⚠️ No finger detected → Sending BPM = 0");
        } else {
          json = "{\"bpm\": " + String(beatAvg) + "}";
          Serial.printf("✅ Finger detected → Sending AVG BPM: %d\n", beatAvg);
        }

        int code = http.POST(json);

        if (code > 0)
          Serial.printf("HTTP Response Code: %d\n", code);
        else
          Serial.printf("⚠️ HTTP Error: %d\n", code);

        http.end();
      }
    }
  }

  // Debug Output
  Serial.print("IR=");
  Serial.print(irValue);
  Serial.print(", Avg BPM=");
  Serial.print(beatAvg);
  if (irValue < 50000)
    Serial.print(" ⚠️ No finger/Low Signal");
  Serial.println();
}
