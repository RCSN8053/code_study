#include <iostream>
using namespace std;

int main() {
    int total = 0;
    int low = 0;
    for (int robot = 1; robot <= 3; robot++) {
        int battery = 0;
        cin >> battery;
        total += battery;
        if (battery < 20) {
            low++;
        }
    }
    double average = 0.0;
    average = (double)total / 3;
    cout << "평균 배터리: " << average << endl;
    cout << "충전 필요 로봇: " << low << "대" << endl;
    return 0;
}