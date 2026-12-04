#include <iostream>
using namespace std;

class Robot {
private:
    int battery;

public:
    int getBattery() {
        return battery;
    }

    bool setBattery(int newBattery) {
        if (newBattery < 0 || newBattery > 100) {
            return false;
        }
        battery = newBattery;
        return true;
    }
};

int main() {
    Robot r;
    r.setBattery(80);

    int requested;
    cin >> requested;

    if (r.setBattery(requested)) {
        cout << "승인" << endl;
    } else {
        cout << "거절" << endl;
    }

    cout << "배터리: " << r.getBattery() << endl;
    return 0;
}