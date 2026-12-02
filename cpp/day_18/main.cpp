#include <iostream>
#include "robot.h"
using namespace std;

int main() {
    Robot r;
    cout << "이름과 배터리 입력: ";
    cin >> r.name >> r.battery;
    print_status(r);
    return 0;
}