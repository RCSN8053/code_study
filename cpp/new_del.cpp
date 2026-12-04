#include <iostream>
#include <string>
using namespace std;

class Robot {
public:
    string name;
    int checks;

    Robot(string name) : name(name), checks(0) {
    }

    void inspect() {
        checks += 1;
        cout << name << " 점검 " << checks << "회" << endl;
    }
};

int main() {
    Robot* p = new Robot("alice");

    (*p).inspect();
    p->inspect();

    cout << "이름: " << p->name << endl;

    delete p;

    int zoneCount = 3;
    int* checks = new int[zoneCount];

    for (int i = 0; i < zoneCount; i++) {
        checks[i] = i + 1;
    }

    int total = 0;
    for (int i = 0; i < zoneCount; i++) {
        total += checks[i];
    }

    cout << "carol 구역 " << zoneCount << "곳 점검 합계: " << total << "건" << endl;

    delete[] checks;
    return 0;
}