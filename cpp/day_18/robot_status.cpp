#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Robot {
    string name;
    int battery;
};

void print_status(const Robot& r) {
    if (r.battery >= 50) {
        cout << r.name << ": 정상" << endl;
    } else if (r.battery >= 20) {
        cout << r.name << ": 주의" << endl;
    } else {
        cout << r.name << ": 충전 필요" << endl;
    }
}

int main() {
    vector<Robot> robots;
    int count = 0;

    cout << "로봇 수 입력: ";
    cin >> count;

    for (int i = 0; i < count; i++) {
        Robot r;
        cout << i + 1 << "번 이름과 배터리 입력: ";
        cin >> r.name >> r.battery;
        robots.push_back(r);
    }

    for (int i = 0; i < robots.size(); i++) {
        print_status(robots[i]);
    }
    return 0;
}