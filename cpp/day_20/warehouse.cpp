#include <iostream>
#include <string>
#include <vector>
using namespace std;

class WarehouseRobot {
private:
    string name;

public:
    WarehouseRobot(string name) : name(name) { }

    virtual ~WarehouseRobot() { }

    string getName() const {
        return name;
    }

    virtual void report() const {
        cout << name << ": 보고할 작업 없음" << endl;
    }
};

class ShelfScanRobot : public WarehouseRobot {
private:
    int rows;

public:
    ShelfScanRobot(string name, int rows) : WarehouseRobot(name), rows(rows) { }

    void report() const override {
        cout << getName() << ": 선반 " << rows << "줄 확인" << endl;
    }
};

class FloorSweepRobot : public WarehouseRobot {
private:
    int zones;

public:
    FloorSweepRobot(string name, int zones) : WarehouseRobot(name), zones(zones) { }

    void report() const override {
        // 이름과 청소한 구역 수를 출력한다.
        cout << getName() << ": 바닥 "<< zones << "구역 청소" << endl;
    }
};

int main() {

    ShelfScanRobot alice("alice", 2);
    FloorSweepRobot bob("bob", 3);
    vector<WarehouseRobot*> team = {&alice, &bob};

    auto markReported = [](string name){
        cout << name << " 마감 확인" << endl;
    };

    cout << "마감 보고: " << team.size() << "대" << endl;
    for (WarehouseRobot* robot : team) {
        robot -> report();
        markReported(robot->getName());
    }
    return 0;
}