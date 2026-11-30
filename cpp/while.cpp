#include <iostream>
using namespace std;

int charge();
int watch();
int adv();

int main (){
    charge();
}

int charge(){
    int battery = 0;
    cout <<  "시작 배터리 입력 :";
    cin >> battery;
    if (battery < 100){
        cout << "충 전 중" << endl;
    }
    while (battery <= 90) {
        battery += 10;
        cout << battery << endl;
    }
    
    // while (battery < 100) {
    //     battery += 10;
    //     if (battery > 100){
    //         battery -= 10;
    //         break;
    //     }
    //     cout << battery << endl;
    // }

    cout << "충전 끝 : " << battery << endl;

    return 0;
}

int watch() {
    int checked = 0;
    while (checked < 3) {
        int distance = 0;
        cout << "거리 입력: ";
        cin >> distance;
        if (distance < 30) {
            cout << "장애물 발견" << endl;
            break;
        }
        checked++;
    }
    cout << "확인 끝" << endl;
    return 0;
}

int adv(){
    int total = 0;
    int accepted = 0;
    int indx = 0;
    while (total < 100){
        cout << "사용 시간 입력: ";
        cin >> indx;
        if ((total + indx) > 100){
            cout << "한도 초과" << endl;
            break;
        }else if ((total + indx) == total){
            break;
        }else{
            if (accepted > 5){
                break;
            }
            total += indx;
            accepted += 1;
        }

    }
    cout << "합계: " << total << "초" << endl;
    cout << "기록한 값: " << accepted << "개" << endl;
    return 0;
}