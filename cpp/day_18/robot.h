#pragma once
#include <string>
using namespace std;

struct Robot {
    string name;
    int battery;
};

void print_status(const Robot& r);