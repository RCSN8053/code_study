#include <iostream>
#include <string>
#include <vector>
using namespace std;

void print_status(int battery);

int main() {
    vector<string> name;
    vector<int> battery;
    int count = 0;

    cout << "로봇 수 입력: ";
    cin >> count;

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
    return 0;
}


void print_status(int battery){
    if(battery >= 50){
        cout << "정상" << endl;
    }else if (battery >= 20){
        cout << "주의" << endl;
    }else{
        cout << "충전 필요" << endl;
    }
}