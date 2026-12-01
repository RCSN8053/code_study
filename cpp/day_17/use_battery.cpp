#include <iostream>
using namespace std;

int use(int battery) {
    return battery - 5;
}

int main() {
    int battery = 100;
    for(int i= 0; i < 3; i++){
        battery = use(battery);
    }
    cout << "남은 배터리: " << battery << endl;
    return 0;
}