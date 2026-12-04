#include <iostream>
#include <string>
using namespace std;

class Robot {
private:
    string name;

public:
    void setName(string name) {
        this->name = name;
    }

    void report() const {
        cout << name << ": 등록됨" << endl;
    }
};

class InspectRobot : public Robot {
public:
    void inspect() const {
        cout << "선반 점검 완료" << endl;
    }
};

int main() {
    InspectRobot alice;

    alice.setName("alice");
    alice.report();
    alice.inspect();
    return 0;
}