#include <iostream>
using namespace std;

void charge(int& battery);

int main() {
    int battery = 0;
    cout << "배터리 입력: ";
    cin >> battery;
    charge(battery);
    cout << "충전 후: " << battery << endl;
    return 0;
}

void charge(int& battery){
    battery += 30;
    if(battery > 100){
        battery = 100;
    }
}