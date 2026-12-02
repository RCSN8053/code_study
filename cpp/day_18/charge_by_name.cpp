#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Robot {
    string name;
    int battery;
};

void charge(Robot& r, int amount) {
    r.battery += amount;
    if (r.battery > 100) {
        r.battery = 100;
    }
}

int find_robot(const vector<Robot>& team, const string& name) {
    for (int i = 0; i < team.size(); i++) {
        if (team[i].name == name) {
            return i;
        }
    }
    return -1;
}

int main() {
    vector<Robot> team;
    team.push_back({"alpha", 80});
    team.push_back({"bravo", 15});
    team.push_back({"charlie", 40});

    string target;
    int amount = 0;
    cout << "충전할 로봇 입력: ";
    cin >> target;
    cout << "충전량 입력: ";
    cin >> amount;
    if(find_robot(team, target) >= 0){
        charge(team[find_robot(team, target)],amount);
    }else{
        cout << "로봇을 찾지 못함: " << target << endl;   
    }    

    for (int i = 0; i < team.size(); i++) {
        cout << team[i].name << ": " << team[i].battery << endl;
    }
    return 0;
}