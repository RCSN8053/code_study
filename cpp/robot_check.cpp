#include <iostream>
using namespace std;

int main() {
    cout << "=== 로봇 점검 프로그램 ===" << endl;

    int robots = 0;
    cout << "로봇 수 입력: ";
    cin >> robots;
    if (robots < 1) {
        cout << "로봇 수는 1대 이상이어야 한다." << endl;
        return 0;
    }
    cout << "점검 대상: " << robots << "대" << endl;

    int total = 0;
    int low = 0;
    for (int robot = 1; robot <= robots; robot++) {
        int battery = 0;
        cout << "로봇 " << robot << " 배터리: ";
        cin >> battery;

        total += battery;
        if (battery < 20){
            low++;
        }

        if (battery >= 50) {
            cout << "로봇 " << robot << " 상태: 정상" << endl;
        } else if (battery >= 20) {
            cout << "로봇 " << robot << " 상태: 주의" << endl;
        } else {
            cout << "로봇 " << robot << " 상태: 충전 필요" << endl;
        }
    }

    double average = (double)total / robots;
    cout << "평균 배터리: " << average << endl;
    cout << "충전 필요 로봇: " << low << "대" << endl;
    return 0;
}