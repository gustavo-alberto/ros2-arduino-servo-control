#include <Servo.h> // Include standard servo library

Servo myServo;
const int servoPin = 9;

void setup() {
  Serial.begin(115200); // High baud rate for responsive communication
  myServo.attach(servoPin);
  myServo.write(90); // Start at a safe middle position
}

void loop() {
  if (Serial.available() > 0) {
    // Read the string until a newline character is received
    String inputString = Serial.readStringUntil('\n');
    int angle = inputString.toInt();

    // Constrain the angle to safe servo boundaries
    if (angle >= 0 && angle <= 180) {
      myServo.write(angle);
    }
  }
}

