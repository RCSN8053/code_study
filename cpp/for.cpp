#include <iostream>
using namespace std;
int for_1();
int schedule();
int schedule_();


int main(){
    schedule_();

}

int for_1() {
    for (int robot = 1; robot <= 3; robot++) {
        cout << "로봇 " << robot << " 점검" << endl;
    }
    return 0;
}

int schedule() {
    for (int zone = 1; zone <= 2; zone++) {
        cout << "구역 " << zone << ":";
        for (int hour = 9; hour <= 11; hour++) {
            cout << " " << hour << "시";
        }
        cout << endl;
    }
    return 0;
}

int schedule_(){
    int zones = 0;
    int rounds = 0;
    cout << "구역 수와 확인할 시각 수 입력: ";
    cin >> zones >> rounds;

    for(int i=0; i < zones; i++){
        cout << "구역 " << i+1 << ": ";
        for(int j=0; j <rounds; j++){
            if (9+i+j != 12){
                cout << (i+9+j) << "시 ";
            }
        }
        cout << endl;
    }
}