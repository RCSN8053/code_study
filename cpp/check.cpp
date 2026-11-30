#include <iostream>
using namespace std;

int check_1();
int check_2();
int check_3();

int main() {
    check_3();
}

int check_1(){ 
    int distance = 0;
    cout << "거리 입력: ";
    cin >> distance;

    if (distance < 30) {
        cout << "정지 필요" << endl;
    }
    cout << "거리 확인 끝" << endl;
    return 0;
}

int check_2(){
    int battery = 0;
    int distance = 0;
    cout << "배터리와 거리 입력: ";
    cin >> battery >> distance;
    bool can_start = battery >= 20 && distance >= 30;
    if (can_start) {
        cout << "출발" << endl;
    } else {
        cout << "대기" << endl;
    }
    return 0;
}

int check_3(){
    int battery = 0;
    cout << "배터리 입력: ";
    cin >> battery;
    if (battery >= 50) {
        cout << "정상" << endl;
    } else if (battery >= 20) {
        cout << "주의" << endl;
    } else {
        cout << "충전 필요" << endl;
    }
    return 0;
}
