#include <iostream>
#include "robot.h"
using namespace std;

void print_status(const Robot& r) {
    if (r.battery >= 50) {
        cout << r.name << ": 정상" << endl;
    } else if (r.battery >= 20) {
        cout << r.name << ": 주의" << endl;
    } else {
        cout << r.name << ": 충전 필요" << endl;
    }
}