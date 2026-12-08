#include <Servo.h>

const int pin_r = 6;
const int pin_g = 5;
const int pin_b = 3;
const int PIR_PIN = 4;
const int pin_serv = 9;
const int pin_but = 2;

Servo door;

void setColor(int r, int g, int b){
  analogWrite(pin_r, r);
  analogWrite(pin_g, g);
  analogWrite(pin_b, b);
}

int state = 'CLOSED';
int waitCount = 0;
int mottion = 0;
int button = 0;
bool button_ = false;

void setup() {
  pinMode(pin_r, OUTPUT);
  pinMode(pin_g, OUTPUT);
  pinMode(pin_b, OUTPUT);

  pinMode(PIR_PIN, INPUT);
  pinMode(pin_but, INPUT_PULLUP);
  door.attach(pin_serv);
  Serial.begin(9600);

}

void loop() {
  mottion = digitalRead(PIR_PIN);
  button = digitalRead(pin_but);

  if(button == LOW){
    if(button_ == false){
      button_ = !button_;
    }else if(button_ == true){
      button_ = !button_;
      state = 'WAIT';
    }
  }
  
  if(button_ == true){
    state = 'OPEN';
    waitCount = 0;
    Serial.println("PIR 1 / ANGLE 30 / OPEN");
    door.write(30);
    setColor(0,0,128);
  }else{
    if (mottion == HIGH){
      state = 'OPEN';
      Serial.println("PIR 1 / ANGLE 30 / OPEN");
      door.write(30);
      setColor(0,128,0);
    }else{
      if(state == 'OPEN'){
        state = 'WAIT';
      }
      if(state == 'WAIT'){
        waitCount++;
        Serial.println("PIR 0 / ANGLE 30 / WAIT");
        setColor(128,128,0);
        if(waitCount == 150){
          state = 'CLOSED';
          waitCount = 0;
        }
      }else{
        Serial.println("PIR 0 / ANGLE 150 / CLOSED");
        door.write(150);
        setColor(128,0,0);
      }
    }
  }
  delay(20);

}
