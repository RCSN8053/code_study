#include <iostream>
#include <vector>
#include "robot.h"

using namespace std;

int selectRobotIndex(const vector<Robot>& team) {
    int best_idx = 0;
    for (int i = 1; i < static_cast<int>(team.size()); ++i) {
        if (team[i].getBattery() > team[best_idx].getBattery()) {
            best_idx = i;
        }
    }
    return best_idx;
}

void handleCharging(Robot& robot, int battery_before_charge) {
    if (robot.chargeIfNeeded()) {
        cout << "  충전소: " << robot.getName() << " (" << battery_before_charge << " -> " << robot.getBattery() << ")" << endl;
    }
}

void processOrder(int order_num, Robot& robot, int cost) {
    int before_battery = robot.getBattery();
    if (!robot.deliver(cost)) {
        cout << "주문 " << order_num << ": 배달 불가\n";
        return;
    }

    int after_delivery = robot.getBattery();
    cout << "주문 " << order_num << ": "
         << robot.getName() << " 출발 ("
         << before_battery << " -> " << after_delivery << ")\n";

    handleCharging(robot, after_delivery);
}

int totalDeliveries(const vector<Robot>& team) {
    int sum = 0;
    for (const Robot& r : team) {
        sum += r.getDeliveries();
    }
    return sum;
}

void printResult(const vector<Robot>& team) {
    cout << "--- 결과 ---\n";
    for (const Robot& r : team) {
        cout << r.getName()
             << ": 배터리 " << r.getBattery()
             << ", 배달 " << r.getDeliveries() << "회"
             << " (" << r.status() << ")\n";
    }
    cout << "배달 성공 합계: " << totalDeliveries(team) << "회\n";
}
int main() {
    int order_count;
    if (!(cin >> order_count)) {
        return 0;
    }

    vector<int> costs(order_count);
    for (int i = 0; i < order_count; ++i) {
        if (!(cin >> costs[i])) {
            return 0;
        }
    }

    vector<Robot> team;
    team.emplace_back("alpha", 80);
    team.emplace_back("bravo", 45);
    team.emplace_back("charlie", 60);

    for (int i = 0; i < order_count; ++i) {
        int idx = selectRobotIndex(team);
        processOrder(i + 1, team[idx], costs[i]);
    }

    printResult(team);

    return 0;
}