#include <iostream>
using namespace std;

int main() {
    int battery = 0;
    cin >> battery;
    if (battery >= 50) {
        cout << "정상" << endl;
    }else if (battery >= 20){
        cout << "주의" << endl;
    }
    else{
        cout << "충전 필요" << endl;
    }
    return 0;
}