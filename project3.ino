const int POT_PIN = A0;
const int BTN_PIN = 2;
const int BUZZER_PIN = 4;

unsigned long lastSend = 0;
int prevBtnState = HIGH;

void setup() {
	Serial.begin(9600);
	pinMode(BTN_PIN, INPUT_PULLUP);
	pinMode(BUZZER_PIN, OUTPUT);
}

void playLoseTone() {
	int notes[] = {520, 390, 260};
	for (int i = 0; i < 3; i++) {
		tone(BUZZER_PIN, notes[i], 140);
		delay(165);
	}
	noTone(BUZZER_PIN);
}

void loop() {
	while (Serial.available() > 0) {
		char cmd = Serial.read();
		if (cmd == 'L') {
			playLoseTone();
		}
	}

	int btnState = digitalRead(BTN_PIN);
	if (btnState == LOW && prevBtnState == HIGH) {
		tone(BUZZER_PIN, 800, 45);
	}
	prevBtnState = btnState;

	if (millis() - lastSend >= 20) {
		lastSend = millis();
		int potVal = analogRead(POT_PIN);
		int btnPressed = (btnState == LOW) ? 1 : 0;
		Serial.print(potVal);
		Serial.print(",");
		Serial.println(btnPressed);
	}
}