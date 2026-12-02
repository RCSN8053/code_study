#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Robot {
    string name;
    int battery;
};

void print_robot(const Robot& r) ;
void charge(Robot& r);
void print_status(const Robot& r);
void make_team(vector<Robot>& team);

int main() {
    vector<Robot> team;

    make_team(team);

    for (int i = 0; i < team.size(); i++) {
        print_status(team[i]);
    }

    return 0;
}

void print_robot(const Robot& r) {
    cout << r.name << ": " << r.battery << endl;
}

void charge(Robot& r) {
    int charge_ = 10;
    for(int i = r.battery; i < 100; i+=charge_){
        r.battery += charge_;
        if(r.battery >= 100){
            r.battery = 100;
        }
    }
}

void print_status(const Robot& r) {
    if (r.battery >= 50) {
        cout << r.name << ": 정상" << endl;
    } else if (r.battery >= 20) {
        cout << r.name << ": 주의" << endl;
    } else {
        cout << r.name << ": 충전 필요" << endl;
    }
}

void make_team(vector<Robot>& team){
    int team_cnt = 0;
    string name;
    int battery = 0;
    cout << "로봇 수 입력: ";
    cin >> team_cnt;
    for(int i = 0; i < team_cnt; i++){
        cout << "이름과 배터리 입력: ";
        cin >> name >> battery;
        team.push_back({name, battery});
    }
}