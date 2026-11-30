#include <iostream>
#include <string>
using namespace std;

int main() {
    string name = "robot-1";
    int battery = 80;
    double speed = 1.5;
    bool moving = false;

    cout << "이름: " << name << endl;
    cout << "배터리: " << battery << endl;
    cout << "속도: " << speed << "m/s" << endl;
    cout << "이동 중: " << moving << endl;
    return 0;
}