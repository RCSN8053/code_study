#include <iostream>
#include <string>
#include "robot.h"

using namespace std;

int main() {
    string robot_name;
    int start_battery;
    int cost;
    if (!(cin >> robot_name >> start_battery >> cost)){
        return 0;
    }
    Robot r(robot_name, start_battery);
    r.deliver(cost);
    
    cout << r.getName()
         << ": 배터리 " << r.getBattery()
         << ", 배달 " << r.getDeliveries() << "회"
         << " (" << r.status() << ")\n";

    return 0;
}