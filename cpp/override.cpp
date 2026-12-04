#include <iostream>
#include <string>
using namespace std;

class Robot {
private:
    string name;

public:
    Robot(string name) : name(name) {
    }

    virtual int checkMinutes() const {
        return 2;
    }

    void report() const {
        cout << name << " 점검: " << checkMinutes() << "분" << endl;
    }
};

class LiftRobot : public Robot {
public:
    LiftRobot(string name) : Robot(name) {
    }

    int checkMinutes() const {
        return 4;
    }
};

int main() {
    Robot alice("alice");
    LiftRobot bob("bob");

    alice.report();
    bob.report();
    return 0;
}