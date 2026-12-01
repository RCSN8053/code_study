#include <iostream>
using  namespace std;

string return_status(int battery);
double avg(int a, int b);
int need_charge (int battery);
int slow_down(int speed);

int main(){

    int battery = 0;
    int low = 0;
    for (int i = 1; i <= 3; i++) {
        cout << i << "번 배터리: ";
        cin >> battery;
        low  += need_charge (battery);
    }
    cout << "충전 필요: " << low << "대" << endl;

    int speed = 0;
    int count = 0;
    cout << "속도 입력: ";
    cin >> speed;
    while(speed > 0){
        speed = slow_down(speed);
        count ++;
    }
    cout << "감속 횟수: " << count << endl;
    cout << "속도: " << speed << endl;

    return 0;

}

string return_status(int battery){
    if (battery >= 50) {
        return "정상";
    } else if (battery >= 20) {
        return "주의";
    } else {
        return "충전 필요";
    }
}

double avg(int a, int b){
    return double(a+b) / 2;
}

int slow_down(int speed){
    speed -= 15;
    if (speed < 0){
        speed = 0;
    }
    return speed;
}

int need_charge (int battery){
    if(battery < 20){
        return 1;
    }
    return 0;
}