#include <iostream>
#include <string>
using namespace std;

struct Robot{
    string name;
    int battery;
};

int main() {
    Robot r;
    cout << "이름과 배터리 입력: ";
    cin >> r.name >> r.battery;
    r.battery -= 30;
    if(r.battery < 0){
        r.battery = 0;
    }
    cout << r.name << "의 남은 배터리: " << r.battery << endl;

    return 0;
}
