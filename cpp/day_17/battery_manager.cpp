#include <iostream>
#include <string>
#include <vector>
using namespace std;

void print_status(int battery) {
    if (battery >= 50) {
        cout << "정상" << endl;
    } else if (battery >= 20) {
        cout << "주의" << endl;
    } else {
        cout << "충전 필요" << endl;
    }
}

double average(vector<int>battery){
    int total = 0;
    for(int i =0; i < battery.size(); i++){
        total += battery[i];
    }
    return double(total)/battery.size();
}

int main() {
    cout << "=== 로봇 배터리 관리 ===" << endl;

    vector<string> name;
    vector<int> battery;
    int count = 0;

    cout << "로봇 수 입력: ";
    cin >> count;
    if (count < 1) {
        cout << "로봇 수는 1대 이상이어야 한다." << endl;
        return 0;
    }

    for (int i = 0; i < count; i++) {
        string n;
        int b = 0;
        cout << i + 1 << "번 이름과 배터리: ";
        cin >> n >> b;
        name.push_back(n);
        battery.push_back(b);
    }

    for (int i = 0; i < name.size(); i++) {
        cout << name[i] << ": ";
        print_status(battery[i]);
    }
    cout << "평균 배터리: " << average(battery) << endl;
    int low = 0;
    for(int i = 1; i < battery.size(); i++){
        if(battery[low] > battery[i]){
            low = i;
        }
    }
    cout << "가장 낮은 로봇: " << name[low] << endl;
    return 0;
}