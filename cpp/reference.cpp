#include <iostream>
#include <vector>
using namespace std;

void spray(int& water);
void add_robot(vector<int>& v, int value);

int main(){
    int water = 90;
    spray(water);
    cout << "남은 물: " << water << endl;

    vector<int> battery;
    battery.push_back(80);
    battery.push_back(75);

    cout << "추가 전: " << battery.size() << "대" << endl;
    add_robot(battery, 90);
    cout << "추가 뒤: " << battery.size() << "대" << endl;

    return 0;
}

void spray(int& water){
    water -= 30;
}


void add_robot(vector<int>& v, int value) {
    v.push_back(value);
}