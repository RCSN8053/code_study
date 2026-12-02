#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Robot {
    string name;
    int battery;
};

int main() {
    vector<Robot> robots;
    int count = 0;

    cout << "로봇 수 입력: ";
    cin >> count;

    for (int i = 0; i < count; i++) {
        Robot r;
        cout << "이름과 배터리 입력: ";
        cin >> r.name >> r.battery;
        robots.push_back(r);
    }

    cout << "=== 점검 대상 ===" << endl;
    for (int i = 0; i < count; i++) {
        if(robots[i].battery < 50){
            cout << robots[i].name << " " << robots[i].battery << endl;
        }
    }
    return 0;
}