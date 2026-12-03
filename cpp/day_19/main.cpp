#include <iostream>
#include <vector>
#include "robot.h"

using namespace std;

void printTeamResult(const vector<Robot>& team) {
    for (const Robot& r : team) {
        cout << r.getName()
             << ": 배터리 " << r.getBattery()
             << ", 배달 " << r.getDeliveries() << "회"
             << " (" << r.status() << ")\n";
    }
}

int main() {
    vector<Robot> team;
    team.emplace_back("alpha", 80);
    team.emplace_back("bravo", 45);
    team.emplace_back("charlie", 60);

    printTeamResult(team);

    return 0;
}