#pragma once
#include <string>

class Robot {
private:
    std::string name;
    int battery;
    int deliveries;

    bool outOfRangebattery(int value) const;

public:
    Robot(const std::string& robot_name, int start_battery);

    bool deliver(int cost);
    bool hasMoreBatteryThan(const Robot& other) const;

    std::string status() const;
    std::string getName() const;
    int getBattery() const;
    int getDeliveries() const;
    bool chargeIfNeeded();
    void handleCharging(Robot& robot, int battery_before_charge);
};