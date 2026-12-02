#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Robot {
    string name;
    int battery;
};

void print_status(const Robot& r) {
    cout << r.name << ": ";
    if (r.battery >= 50) {
        cout << "정상" << endl;
    } else if (r.battery >= 20) {
        cout << "주의" << endl;
    } else {
        cout << "충전 필요" << endl;
    }
}

double average(const vector<Robot>& robots){
    int sum = 0;
    for(int i = 0; i < robots.size(); i++){
        sum += robots[i].battery;
    }
    return double(sum)/robots.size();
}

void charge(Robot& r){
    r.battery = 100;
}

int main() {
    cout << "=== 로봇 상태 관리 ===" << endl;

    vector<Robot> robots;
    int count = 0;

    cout << "로봇 수 입력: ";
    cin >> count;
    if (count < 1) {
        cout << "로봇 수는 1대 이상이어야 한다." << endl;
        return 0;
    }

    for (int i = 0; i < count; i++) {
        Robot r;
        cout << i + 1 << "번 이름과 배터리 입력: ";
        cin >> r.name >> r.battery;
        robots.push_back(r);
    }

    for (int i = 0; i < robots.size(); i++) {
        print_status(robots[i]);
    }
    cout << "평균 배터리: " << average(robots) << endl;

    int low = 0;
    for (int i = 0; i < robots.size(); i++){
        if(robots[i].battery < robots[low].battery){
            low = i;
        }
    }
    cout << "가장 낮은 로봇: " << robots[low].name << " " << robots[low].battery << endl;

    charge(robots[low]);
    cout << "충전 후: " << robots[low].name << " " << robots[low].battery << endl;
    return 0;
}