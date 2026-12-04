#include "robot.h"

bool Robot::outOfRangebattery(int value) const {
    return value > 100 || value < 0;
}

Robot::Robot(const std::string& robot_name, int start_battery)
    : name(robot_name),
      battery(outOfRangebattery(start_battery) ? 0 : start_battery),
      deliveries(0) {}

bool Robot::deliver(int cost) {
    if (cost < 1 || cost > battery) {
        return false;
    }
    battery -= cost;
    ++deliveries;
    return true;
}

std::string Robot::status() const {
    if (battery >= 50) {
        return "정상";
    }
    if (battery >= 20) {
        return "주의";
    }
    return "충전 필요";
}

std::string Robot::getName() const {
    return name;
}

int Robot::getBattery() const {
    return battery;
}

int Robot::getDeliveries() const {
    return deliveries;
}

bool Robot::hasMoreBatteryThan(const Robot& other) const {
    return battery > other.battery;
}
bool Robot::chargeIfNeeded() {
    if (battery < 20) {
        battery = 60;
        return true;
    }
    return false;
}

